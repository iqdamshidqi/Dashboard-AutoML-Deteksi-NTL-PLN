"""
Service Kafka Consumer (Worker Bulk Insert ke Database Analitik)
Menyerap rekaman dari 'ntl-prediction-events' dan 'p2tl-feedback-events'
secara asinkron, lalu melakukan eksekusi penulisan massal (Bulk Insert) ke PostgreSQL
untuk memisahkan beban baca-tulis dasbor dan mencegah database connection locks.
"""

import os
import sys
import json
import time
import logging
from typing import List, Dict, Any

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from src.config import DATA_DIR

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
POSTGRES_URI = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/ntl_mlops_dw")
TOPIC_PREDICTIONS = os.getenv("KAFKA_TOPIC_PREDICTIONS", "ntl-prediction-events")
TOPIC_FEEDBACK = os.getenv("KAFKA_TOPIC_FEEDBACK", "p2tl-feedback-events")

BATCH_SIZE = int(os.getenv("BATCH_SIZE", "100"))
BATCH_TIMEOUT_SEC = float(os.getenv("BATCH_TIMEOUT_SEC", "2.0"))


class NTLKafkaConsumerService:
    """
    Worker penyerapan event streaming dan persistensi database analitik.
    """

    def __init__(self):
        self.prediction_batch: List[Dict[str, Any]] = []
        self.feedback_batch: List[Dict[str, Any]] = []
        self.last_flush_time = time.time()
        self.db_conn = None
        self._init_db_connection()

    def _init_db_connection(self):
        try:
            import psycopg2
            self.db_conn = psycopg2.connect(POSTGRES_URI)
            self.db_conn.autocommit = True
            logger.info("Koneksi worker ke PostgreSQL Data Warehouse berhasil.")
        except Exception as e:
            logger.warning(f"Database PostgreSQL belum terhubung ({e}). Mode disk persistensi lokal aktif.")
            self.db_conn = None

    def bulk_insert_predictions(self, records: List[Dict[str, Any]]):
        """Melakukan bulk insert ke tabel analytics_predictions."""
        if not records:
            return

        if self.db_conn:
            try:
                import psycopg2.extras
                cursor = self.db_conn.cursor()
                query = """
                INSERT INTO analytics_predictions (
                    idpel_hashed, probability_score, predicted_class, cost_expected, model_version, prediction_timestamp
                ) VALUES %s
                """
                tuples = [
                    (
                        r["idpel_hashed"],
                        r["probability_score"],
                        r["predicted_class"],
                        r.get("expected_cost", 0.0),
                        r.get("model_version", "unknown"),
                        r.get("timestamp")
                    )
                    for r in records
                ]
                psycopg2.extras.execute_values(cursor, query, tuples)
                logger.info(f"Bulk insert {len(records)} log prediksi ke PostgreSQL berhasil.")
                return
            except Exception as e:
                logger.error(f"Error bulk insert prediksi ke database: {e}")
                self._init_db_connection()

        # Fallback lokal
        self._save_to_local(str(DATA_DIR / "analytics_predictions_dump.jsonl"), records)

    def bulk_insert_feedback(self, records: List[Dict[str, Any]]):
        """Melakukan bulk insert ke tabel field_feedback_ground_truth."""
        if not records:
            return

        if self.db_conn:
            try:
                import psycopg2.extras
                cursor = self.db_conn.cursor()
                query = """
                INSERT INTO field_feedback_ground_truth (
                    idpel_hashed, prediction_id, actual_finding, inspector_id, berita_acara_no, notes, verified_at
                ) VALUES %s
                """
                tuples = [
                    (
                        r["idpel_hashed"],
                        r.get("prediction_id"),
                        r["actual_finding"],
                        r.get("inspector_id", "UNKNOWN"),
                        r.get("berita_acara_no"),
                        r.get("notes"),
                        r.get("recorded_at")
                    )
                    for r in records
                ]
                psycopg2.extras.execute_values(cursor, query, tuples)
                logger.info(f"Bulk insert {len(records)} feedback lapangan ke PostgreSQL berhasil.")
                return
            except Exception as e:
                logger.error(f"Error bulk insert feedback ke database: {e}")
                self._init_db_connection()

        # Fallback lokal
        self._save_to_local(str(DATA_DIR / "feedback_ground_truth_dump.jsonl"), records)

    def _save_to_local(self, filepath: str, records: List[Dict[str, Any]]):
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "a") as f:
            for r in records:
                f.write(json.dumps(r) + "\n")
        logger.info(f"Disimpan secara lokal: {len(records)} baris ke {filepath}")

    def flush_batches(self):
        """Mengosongkan antrean batch ke database."""
        if self.prediction_batch:
            self.bulk_insert_predictions(self.prediction_batch)
            self.prediction_batch = []
        if self.feedback_batch:
            self.bulk_insert_feedback(self.feedback_batch)
            self.feedback_batch = []
        self.last_flush_time = time.time()

    def run(self):
        """Loop utama konsumsi antrean Kafka."""
        logger.info("Memulai Kafka Consumer Service...")
        try:
            from confluent_kafka import Consumer, KafkaError
            conf = {
                'bootstrap.servers': KAFKA_BOOTSTRAP_SERVERS,
                'group.id': 'ntl-bulk-insert-workers',
                'auto.offset.reset': 'earliest',
                'enable.auto.commit': True
            }
            consumer = Consumer(conf)
            consumer.subscribe([TOPIC_PREDICTIONS, TOPIC_FEEDBACK])
            logger.info(f"Berlangganan topik: {[TOPIC_PREDICTIONS, TOPIC_FEEDBACK]}")

            while True:
                msg = consumer.poll(timeout=1.0)
                if msg is None:
                    # Cek apakah sudah melebihi batas waktu timeout batch
                    if time.time() - self.last_flush_time >= BATCH_TIMEOUT_SEC:
                        self.flush_batches()
                    continue

                if msg.error():
                    if msg.error().code() != KafkaError._PARTITION_EOF:
                        logger.error(f"Kafka error: {msg.error()}")
                    continue

                topic = msg.topic()
                try:
                    payload = json.loads(msg.value().decode('utf-8'))
                    if topic == TOPIC_PREDICTIONS:
                        self.prediction_batch.append(payload)
                    elif topic == TOPIC_FEEDBACK:
                        self.feedback_batch.append(payload)
                except Exception as e:
                    logger.error(f"Gagal parse JSON event: {e}")

                # Cek batas ukuran batch
                if (
                    len(self.prediction_batch) >= BATCH_SIZE
                    or len(self.feedback_batch) >= BATCH_SIZE
                    or (time.time() - self.last_flush_time >= BATCH_TIMEOUT_SEC)
                ):
                    self.flush_batches()

        except KeyboardInterrupt:
            logger.info("Menghentikan Kafka Consumer...")
            self.flush_batches()
        except Exception as e:
            logger.error(f"Kafka Consumer dihentikan karena error: {e}")
            self.flush_batches()


if __name__ == "__main__":
    service = NTLKafkaConsumerService()
    service.run()
