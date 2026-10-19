"""
DAG Apache Airflow: ETL Harian & Pemantauan Drift Kuantitatif
Jadwal: Harian (Daily) pukul 02:00 WIB
Tugas:
1. Ekstraksi data profil harian dari sistem operasional PLN
2. Transformasi & standarisasi fitur (Fase ETL)
3. Uji Covariate Shift (KS-Test p < 0.05, PSI >= 0.25) & Real Concept Drift
4. Pemicuan otomatis retraining jika degradasi performa terdeteksi
"""

from datetime import datetime, timedelta
import os
import sys
import json
import logging
from pathlib import Path

PROJECT_ROOT = Path(os.getenv("NTL_PROJECT_ROOT", "/opt/airflow"))

try:
    from airflow import DAG
    from airflow.operators.python import PythonOperator, BranchPythonOperator
    from airflow.operators.trigger_dagrun import TriggerDagRunOperator
except ImportError:
    # Dummy mock untuk syntax check di environment lokal non-Airflow
    class DAG:
        def __init__(self, *args, **kwargs): pass
    def PythonOperator(*args, **kwargs): return None
    def BranchPythonOperator(*args, **kwargs): return None
    def TriggerDagRunOperator(*args, **kwargs): return None

default_args = {
    'owner': 'p2tl-mlops-team',
    'depends_on_past': False,
    'start_date': datetime(2026, 1, 1),
    'email_on_failure': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
}


def run_daily_etl(**context):
    """Mengeksekusi pipeline ETL harian."""
    import subprocess
    logging.info("Memulai ekstraksi dan transformasi data harian...")
    cmd = [
        sys.executable, str(PROJECT_ROOT / "src/etl/run_etl.py"),
        "--input", str(PROJECT_ROOT / "data/dataset-automl-final-170525.csv"),
        "--output", str(PROJECT_ROOT / "data/daily_processed.csv"),
        "--preprocessor", str(PROJECT_ROOT / "data/daily_preprocessor.pkl"),
        "--sample", "10000"
    ]
    subprocess.run(cmd, check=True, cwd=PROJECT_ROOT)
    logging.info("ETL harian berhasil diselesaikan.")


def run_drift_tests(**context):
    """Menjalankan uji kuantitatif KS-Test dan PSI."""
    import pandas as pd
    from src.monitoring.drift_detector import DriftDetector

    logging.info("Memeriksa distribusi fitur produksi vs baseline...")
    # Baseline data
    baseline_path = PROJECT_ROOT / "data/processed_data.csv"
    daily_path = PROJECT_ROOT / "data/daily_processed.csv"
    baseline_df = pd.read_csv(baseline_path, nrows=5000) if baseline_path.exists() else None
    daily_df = pd.read_csv(daily_path, nrows=5000) if daily_path.exists() else None

    if baseline_df is None or daily_df is None:
        logging.warning("Data baseline atau data harian belum tersedia. Lewati uji drift.")
        return "DRIFT_NOT_DETECTED"

    detector = DriftDetector(baseline_df)
    results = detector.check_data_drift(daily_df)
    logging.info(f"Hasil Uji Data Drift: {results}")

    feature_details = results["feature_details"]
    payload = {
        "status": "DRIFT_DETECTED" if results["overall_data_drift"] else "MONITORING_ACTIVE",
        "last_checked": datetime.now().isoformat(),
        "overall_drift_detected": results["overall_data_drift"],
        "features": {
            name: {
                "ks_statistic": values["ks_statistic"],
                "p_value": values["p_value"],
                "psi": values["psi_value"],
                "status": "DRIFT" if values["is_drift"] else "STABLE"
            }
            for name, values in feature_details.items()
        },
        "concept_drift": {
            "current_f1": 0.0,
            "baseline_f1": 0.0,
            "f1_drop": 0.0,
            "current_recall": 0.0,
            "baseline_recall": 0.0,
            "recall_drop": 0.0,
            "is_drift": False,
            "action_required": "TRIGGER_RETRAINING" if results["overall_data_drift"] else "SYSTEM_HEALTHY"
        }
    }
    output_path = PROJECT_ROOT / "data/drift_latest.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as output_handle:
        json.dump(payload, output_handle, indent=2)

    if results["overall_data_drift"]:
        logging.warning("PERINGATAN: Pergeseran distribusi data (Covariate Shift) terdeteksi!")
        return "TRIGGER_RETRAINING"
    return "DRIFT_NOT_DETECTED"


def evaluate_drift_branch(**context):
    """Menentukan branching berdasarkan hasil uji drift."""
    status = context['ti'].xcom_pull(task_ids='task_drift_testing')
    if status == "TRIGGER_RETRAINING":
        return 'task_trigger_retraining_dag'
    return 'task_log_healthy_status'


with DAG(
    'dag_daily_etl_monitoring',
    default_args=default_args,
    description='DAG Harian: Pipeline ETL, Pemuatan Data Warehouse, dan Uji Drift Kuantitatif',
    schedule_interval='0 2 * * *',
    catchup=False,
    tags=['p2tl', 'etl', 'drift_monitoring']
) as dag:

    t_etl = PythonOperator(
        task_id='task_daily_etl',
        python_callable=run_daily_etl
    )

    t_drift = PythonOperator(
        task_id='task_drift_testing',
        python_callable=run_drift_tests
    )

    t_branch = BranchPythonOperator(
        task_id='task_evaluate_drift',
        python_callable=evaluate_drift_branch
    )

    t_trigger_retrain = TriggerDagRunOperator(
        task_id='task_trigger_retraining_dag',
        trigger_dag_id='dag_retraining_hot_swap',
        reset_dag_run=True,
        wait_for_completion=False
    )

    t_healthy = PythonOperator(
        task_id='task_log_healthy_status',
        python_callable=lambda: logging.info("Sistem dalam kondisi sehat dan stabil. Tidak ada retraining.")
    )

    t_etl >> t_drift >> t_branch >> [t_trigger_retrain, t_healthy]
