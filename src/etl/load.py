"""
Modul Pemuatan Data (Fase ETL)
Menyimpan dataset yang telah diproses dan direkayasa ke dalam Data Warehouse analitik (PostgreSQL)
atau ke dalam format teroptimasi (Parquet/CSV) untuk siklus pelatihan model.
"""

import os
import logging
from typing import Optional
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def save_to_storage(df: pd.DataFrame, output_path: str) -> str:
    """
    Menyimpan DataFrame ke file lokal (Parquet atau CSV).
    """
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    if output_path.endswith(".parquet"):
        df.to_parquet(output_path, index=False)
    else:
        df.to_csv(output_path, index=False)
    logger.info(f"Dataset berhasil disimpan ke: {output_path} ({len(df)} baris)")
    return output_path


def load_to_postgres(
    df: pd.DataFrame,
    table_name: str,
    connection_uri: str,
    if_exists: str = "append",
    chunksize: int = 5000
) -> None:
    """
    Memuat data bersih secara bulk ke database PostgreSQL Data Warehouse.
    """
    try:
        from sqlalchemy import create_engine
        engine = create_engine(connection_uri)
        logger.info(f"Memulai bulk loading ke tabel PostgreSQL '{table_name}'...")
        df.to_sql(table_name, engine, if_exists=if_exists, index=False, chunksize=chunksize, method="multi")
        logger.info(f"Bulk loading selesai. {len(df)} baris tersimpan ke {table_name}.")
    except ImportError:
        logger.warning("SQLAlchemy belum terpasang. Simpan data dalam format file lokal.")
    except Exception as e:
        logger.error(f"Gagal memuat data ke PostgreSQL: {e}")
        raise e
