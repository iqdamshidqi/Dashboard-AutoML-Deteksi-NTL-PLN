"""
Modul Kafka Event Producer (FastAPI Layer)
Menerbitkan event inferensi ke 'ntl-prediction-events' dan umpan balik ke 'p2tl-feedback-events'.
Mendukung fail-safe lokal jika broker Kafka sedang offline.
"""

import os
import json
import logging
from typing import Dict, Any, Optional

from src.config import DATA_DIR

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
TOPIC_PREDICTIONS = os.getenv("KAFKA_TOPIC_PREDICTIONS", "ntl-prediction-events")
TOPIC_FEEDBACK = os.getenv("KAFKA_TOPIC_FEEDBACK", "p2tl-feedback-events")


class NTLKafkaProducer:
    """
    Producer event terstandarisasi untuk pipeline streaming MLOps.
    """

    def __init__(self, bootstrap_servers: str = KAFKA_BOOTSTRAP_SERVERS):
        self.bootstrap_servers = bootstrap_servers
        self.producer = None
        self._init_producer()

    def _init_producer(self):
        try:
            from confluent_kafka import Producer
            conf = {
                'bootstrap.servers': self.bootstrap_servers,
                'client.id': 'fastapi-ntl-producer',
                'queue.buffering.max.messages': 100000,
                'queue.buffering.max.ms': 500,
                'acks': 'all'
            }
            self.producer = Producer(conf)
            logger.info(f"Koneksi Kafka Producer aktif ke: {self.bootstrap_servers}")
        except Exception as e:
            logger.warning(f"Kafka Broker belum aktif ({e}). Mengaktifkan mode local buffer fallback.")
            self.producer = None

    def publish_prediction_event(self, event_data: Dict[str, Any]) -> bool:
        """Menerbitkan log prediksi pelanggan."""
        payload = json.dumps(event_data).encode('utf-8')
        if self.producer:
            try:
                self.producer.produce(TOPIC_PREDICTIONS, key=event_data.get("idpel_hashed", ""), value=payload)
                self.producer.poll(0)
                return True
            except Exception as e:
                logger.error(f"Gagal publish ke Kafka ({TOPIC_PREDICTIONS}): {e}")
        
        # Fallback local append log
        self._local_buffer_write("predictions_buffer.jsonl", event_data)
        return False

    def publish_feedback_event(self, event_data: Dict[str, Any]) -> bool:
        """Menerbitkan event umpan balik hasil inspeksi aktual."""
        payload = json.dumps(event_data).encode('utf-8')
        if self.producer:
            try:
                self.producer.produce(TOPIC_FEEDBACK, key=event_data.get("idpel_hashed", ""), value=payload)
                self.producer.flush(1)
                return True
            except Exception as e:
                logger.error(f"Gagal publish ke Kafka ({TOPIC_FEEDBACK}): {e}")

        # Fallback local append log
        self._local_buffer_write("feedback_buffer.jsonl", event_data)
        return False

    def _local_buffer_write(self, filename: str, data: Dict[str, Any]):
        buffer_dir = str(DATA_DIR / "buffers")
        os.makedirs(buffer_dir, exist_ok=True)
        with open(os.path.join(buffer_dir, filename), "a") as f:
            f.write(json.dumps(data) + "\n")

    def close(self) -> None:
        """Flush pending Kafka messages during API shutdown."""
        if self.producer:
            try:
                self.producer.flush(5)
            except Exception as exc:
                logger.warning(f"Gagal flush Kafka producer saat shutdown: {exc}")
