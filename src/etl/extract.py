"""
Modul Ekstraksi Data NTL (Fase ETL)
Mendukung penarikan data dari file CSV operasional atau basis data relasional PLN UID Jabar.
Mendukung mode streaming/chunking untuk dataset bervolume tinggi (>4,7 juta baris).
"""

import os
import logging
from typing import Iterator, Optional
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def extract_from_csv(
    file_path: str,
    chunksize: Optional[int] = None,
    nrows: Optional[int] = None
):
    """
    Mengekstraksi data pelanggan dari file CSV.
    
    Args:
        file_path: Path ke file CSV operasional.
        chunksize: Ukuran chunk baris untuk iterasi hemat memori.
        nrows: Batasan jumlah baris yang dibaca (misal untuk testing/EDA).
        
    Returns:
        pd.DataFrame jika chunksize None, atau Generator/TextFileReader jika chunksize diatur.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File data tidak ditemukan di: {file_path}")

    logger.info(f"Memulai ekstraksi data dari: {file_path} (nrows={nrows}, chunksize={chunksize})")
    
    dtypes = {
        "idpel_hashed": "string",
        "tarif": "string",
        "daya": "string",
        "jenis_layanan": "string",
        "dlpd": "string",
        "susut_penyulang": "float64",
        "status_unbalance_gardu": "string",
        "status_beban_gardu": "string",
        "tfr": "float64",
        "kondisi_wilayah": "string",
        "pr": "float64",
        "hasil": "string"
    }

    if chunksize:
        return pd.read_csv(file_path, chunksize=chunksize, nrows=nrows, dtype=dtypes)
    else:
        df = pd.read_csv(file_path, nrows=nrows, dtype=dtypes)
        logger.info(f"Berhasil mengekstraksi {len(df)} baris data.")
        return df


def extract_from_db(
    connection_uri: str,
    query: str,
    chunksize: Optional[int] = None
):
    """
    Mengekstraksi data secara langsung dari PostgreSQL Data Warehouse.
    """
    logger.info("Mengekstraksi data dari database PostgreSQL...")
    return pd.read_sql(query, connection_uri, chunksize=chunksize)
