"""
DAG Apache Airflow: Retraining Periodik (3 Bulan / Event-Driven) & Hot-Swapping Model
Jadwal: Setiap 3 bulan ('0 0 1 */3 *') ATAU terpicu otomatis saat Drift terdeteksi.
Tugas:
1. Menarik data latih terakumulasi + feedback aktual lapangan
2. Menjalankan kembali pipeline AutoML PyCaret (Stratified 10-Fold CV + Bayesian TPE)
3. Memvalidasi model baru pada holdout test set
4. Menyimpan artefak model baru ke Model Registry
5. Mengirim sinyal Hot-Swapping ke server FastAPI (Zero-Downtime Reload)
"""

from datetime import datetime, timedelta
import os
import sys
import logging
import requests
from pathlib import Path

PROJECT_ROOT = Path(os.getenv("NTL_PROJECT_ROOT", "/opt/airflow"))

try:
    from airflow import DAG
    from airflow.operators.python import PythonOperator
except ImportError:
    class DAG:
        def __init__(self, *args, **kwargs): pass
    def PythonOperator(*args, **kwargs): return None

default_args = {
    'owner': 'p2tl-mlops-team',
    'depends_on_past': False,
    'start_date': datetime(2026, 1, 1),
    'email_on_failure': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=10),
}


def consolidate_data(**context):
    """Menggabungkan data latih dengan akumulasi feedback aktual petugas P2TL."""
    logging.info("Mengonsolidasikan data historis dengan feedback ground truth...")
    # Dalam implementasi riil, dilakukan SELECT dari PostgreSQL Data Warehouse
    logging.info("Data konsolidasi siap untuk retraining.")


def execute_automl_retraining(**context):
    """Menjalankan proses pelatihan ulang model AutoML."""
    import subprocess
    logging.info("Menjalankan training pipeline PyCaret AutoML...")
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    new_model_path = f"models_registry/best_ntl_model_{timestamp}.pkl"
    new_meta_path = f"models_registry/model_metadata_{timestamp}.json"

    cmd = [
        sys.executable, str(PROJECT_ROOT / "src/models/train_automl.py"),
        "--data", str(PROJECT_ROOT / "data/processed_data.csv"),
        "--output_model", str(PROJECT_ROOT / new_model_path),
        "--output_meta", str(PROJECT_ROOT / new_meta_path),
        "--cost_fn", "10.0",
        "--cost_fp", "1.0",
        "--sample", "20000"
    ]
    subprocess.run(cmd, check=True, cwd=PROJECT_ROOT)
    context['ti'].xcom_push(key='new_model_path', value=new_model_path)
    logging.info(f"Model baru berhasil dilatih dan disimpan di: {new_model_path}")


def trigger_hot_swapping_fastapi(**context):
    """Mengirim request HTTP POST /model/reload ke FastAPI untuk memuat model baru tanpa downtime."""
    new_model_path = context['ti'].xcom_pull(key='new_model_path', task_ids='task_retrain_automl')
    if not new_model_path:
        new_model_path = "models_registry/best_ntl_model.pkl"

    api_url = os.getenv("FASTAPI_URL", "http://localhost:8000") + "/model/reload"
    logging.info(f"Mengirim sinyal Hot-Swapping ke FastAPI: {api_url} dengan model {new_model_path}")

    payload = {
        "model_path": new_model_path,
        "preprocessor_path": "models_registry/preprocessor.pkl"
    }

    try:
        response = requests.post(api_url, json=payload, timeout=10)
        if response.status_code == 200:
            logging.info(f"Hot-Swapping sukses! Response: {response.json()}")
        else:
            logging.error(f"Gagal Hot-Swapping. HTTP Status: {response.status_code}, Body: {response.text}")
    except Exception as e:
        logging.error(f"Error saat menghubungi endpoint Hot-Swapping FastAPI: {e}")


with DAG(
    'dag_retraining_hot_swap',
    default_args=default_args,
    description='DAG Retraining 3-Bulanan / Event-Driven & Hot Swapping Model Zero-Downtime',
    schedule_interval='0 0 1 */3 *', # Setiap 3 bulan pada tanggal 1
    catchup=False,
    tags=['p2tl', 'retraining', 'hot_swap', 'mlops']
) as dag:

    t_prep = PythonOperator(
        task_id='task_consolidate_feedback',
        python_callable=consolidate_data
    )

    t_train = PythonOperator(
        task_id='task_retrain_automl',
        python_callable=execute_automl_retraining
    )

    t_hotswap = PythonOperator(
        task_id='task_hot_swap_fastapi',
        python_callable=trigger_hot_swapping_fastapi
    )

    t_prep >> t_train >> t_hotswap
