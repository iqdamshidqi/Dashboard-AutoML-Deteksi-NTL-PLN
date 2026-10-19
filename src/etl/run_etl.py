"""
Orkestrator Utama Pipeline ETL Deteksi NTL P2TL PLN UID Jabar
Menjalankan ekstraksi, pembersihan, rekayasa fitur, standarisasi Z-score,
serta penyimpanan artefak dataset analitik dan preprocessor.
"""

import os
import sys
import argparse
import logging
import pandas as pd

# Menambahkan root folder ke sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from src.etl.extract import extract_from_csv
from src.etl.transform import NTLDataPreprocessor
from src.etl.load import save_to_storage
from src.config import resolve_path

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def run_pipeline(
    input_csv: str,
    output_processed_csv: str,
    output_preprocessor_pkl: str,
    sample_size: int = None
):
    input_csv = str(resolve_path(input_csv))
    output_processed_csv = str(resolve_path(output_processed_csv))
    output_preprocessor_pkl = str(resolve_path(output_preprocessor_pkl))

    logger.info("==========================================================")
    logger.info("       MEMULAI FASE 1: EXTRACT, TRANSFORM, LOAD (ETL)     ")
    logger.info("==========================================================")

    # 1. Ekstraksi
    df_raw = extract_from_csv(input_csv, nrows=sample_size)
    logger.info(f"Dimensi data mentah: {df_raw.shape}")
    logger.info(f"Distribusi label awal:\n{df_raw['hasil'].value_counts(dropna=False)}")

    # 2. Transformasi
    preprocessor = NTLDataPreprocessor()
    X_clean, y_clean = preprocessor.fit_transform(df_raw)

    # Simpan idpel_hashed jika ada untuk referensi
    if "idpel_hashed" in df_raw.columns:
        X_clean["idpel_hashed"] = df_raw["idpel_hashed"].values

    if y_clean is not None:
        X_clean["target"] = y_clean.values
        logger.info(f"Distribusi target biner: 0={sum(y_clean == 0)}, 1={sum(y_clean == 1)} ({sum(y_clean == 1)/len(y_clean)*100:.2f}%)")

    # 3. Simpan artefak preprocessor
    preprocessor.save(output_preprocessor_pkl)

    # 4. Simpan dataset hasil transformasi ke disk
    save_to_storage(X_clean, output_processed_csv)

    logger.info("==========================================================")
    logger.info("            FASE ETL SELESAI DENGAN SUKSES                ")
    logger.info("==========================================================")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Jalankan ETL Data NTL")
    parser.add_argument("--input", type=str, default="data/dataset-automl-final-170525.csv", help="Path CSV input mentah")
    parser.add_argument("--output", type=str, default="data/processed_data.csv", help="Path CSV output hasil transformasi")
    parser.add_argument("--preprocessor", type=str, default="models_registry/preprocessor.pkl", help="Path simpan file preprocessor .pkl")
    parser.add_argument("--sample", type=int, default=None, help="Ukuran sampel baris (opsional)")
    
    args = parser.parse_args()
    run_pipeline(
        input_csv=args.input,
        output_processed_csv=args.output,
        output_preprocessor_pkl=args.preprocessor,
        sample_size=args.sample
    )
