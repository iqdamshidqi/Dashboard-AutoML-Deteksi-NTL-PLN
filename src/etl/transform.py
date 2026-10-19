"""
Modul Transformasi & Rekayasa Fitur NTL (Fase ETL)
"""
from __future__ import annotations
import os
import pickle
import logging
from typing import Dict, List, Optional, Tuple, Any
try:
    import numpy as np
except ImportError:
    np = None

try:
    import pandas as pd
except ImportError:
    pd = None

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


class NTLDataPreprocessor:
    """
    Pipeline Preprocessing & Feature Engineering Data NTL P2TL PLN.
    """
    
    ORDINAL_DAYA_MAPPING = {
        "TR": 1,
        "TR-3L": 2,
        "TR-3TL": 3,
        "TM": 4,
        "TT": 5
    }
    
    CONTINUOUS_FEATURES = ["susut_penyulang", "tfr", "pr"]
    
    NOMINAL_FEATURES = [
        "tarif",
        "jenis_layanan",
        "dlpd",
        "status_unbalance_gardu",
        "status_beban_gardu",
        "kondisi_wilayah"
    ]
    
    TARGET_COLUMN = "hasil"
    
    def __init__(self):
        self.median_values: Dict[str, float] = {}
        self.mode_values: Dict[str, str] = {}
        self.iqr_bounds: Dict[str, Tuple[float, float]] = {}
        self.scaler_mean: Dict[str, float] = {}
        self.scaler_std: Dict[str, float] = {}
        self.one_hot_categories: Dict[str, List[str]] = {}
        self.feature_columns_: List[str] = []
        self.is_fitted: bool = False

    def fit(self, df: pd.DataFrame) -> "NTLDataPreprocessor":
        """
        Mempelajari statistik distribusi dari data pelatihan (training set).
        """
        logger.info("Memulai fitting pipeline preprocessing...")
        
        # 1. Hitung Imputasi Mode (Kategorikal) & Median (Numerik)
        for col in self.NOMINAL_FEATURES + ["daya"]:
            if col in df.columns:
                mode_series = df[col].dropna().mode()
                self.mode_values[col] = mode_series.iloc[0] if not mode_series.empty else "UNKNOWN"

        for col in self.CONTINUOUS_FEATURES:
            if col in df.columns:
                self.median_values[col] = float(df[col].dropna().median())

        # 2. Hitung Batas Outlier IQR (Q1, Q3, IQR)
        for col in self.CONTINUOUS_FEATURES:
            if col in df.columns:
                series = df[col].fillna(self.median_values[col])
                q1 = float(series.quantile(0.25))
                q3 = float(series.quantile(0.75))
                iqr = q3 - q1
                lower_bound = q1 - 1.5 * iqr
                upper_bound = q3 + 1.5 * iqr
                self.iqr_bounds[col] = (lower_bound, upper_bound)

        # 3. Simpan Kategori Unik untuk One-Hot Encoding
        for col in self.NOMINAL_FEATURES:
            if col in df.columns:
                cats = sorted(df[col].dropna().unique().tolist())
                self.one_hot_categories[col] = cats

        # 4. Hitung Mean & Std Deviasi untuk Z-Score Scaling
        temp_df = df.copy()
        for col in self.CONTINUOUS_FEATURES:
            if col in temp_df.columns:
                val = temp_df[col].fillna(self.median_values[col])
                low, high = self.iqr_bounds[col]
                capped = np.clip(val, low, high)
                self.scaler_mean[col] = float(np.mean(capped))
                std = float(np.std(capped))
                self.scaler_std[col] = std if std > 1e-6 else 1.0

        # Bangun daftar nama fitur final
        dummy_sample = self._transform_features_only(df.head(10))
        self.feature_columns_ = list(dummy_sample.columns)
        self.is_fitted = True
        logger.info(f"Fitting selesai. Total fitur hasil transformasi: {len(self.feature_columns_)}")
        return self

    def _transform_features_only(self, df: pd.DataFrame) -> pd.DataFrame:
        """Internal helper untuk mentransformasikan fitur tanpa target."""
        data = df.copy()

        # 1. Imputasi Missing Values
        for col in self.NOMINAL_FEATURES + ["daya"]:
            if col in data.columns:
                data[col] = data[col].fillna(self.mode_values.get(col, "UNKNOWN"))
            else:
                data[col] = self.mode_values.get(col, "UNKNOWN")

        for col in self.CONTINUOUS_FEATURES:
            if col in data.columns:
                data[col] = pd.to_numeric(data[col], errors="coerce").fillna(self.median_values.get(col, 0.0))
            else:
                data[col] = self.median_values.get(col, 0.0)

        # 2. Penanganan Outlier (IQR Capping / Winsorization)
        for col in self.CONTINUOUS_FEATURES:
            low, high = self.iqr_bounds.get(col, (-np.inf, np.inf))
            data[col] = np.clip(data[col], low, high)

        # 3. Z-Score Standardization
        for col in self.CONTINUOUS_FEATURES:
            mean = self.scaler_mean.get(col, 0.0)
            std = self.scaler_std.get(col, 1.0)
            data[col] = (data[col] - mean) / std

        # 4. Ordinal Encoding pada DAYA
        data["daya_ordinal"] = data["daya"].map(self.ORDINAL_DAYA_MAPPING).fillna(1).astype(int)

        # 5. One-Hot Encoding pada Fitur Nominal
        encoded_dfs = [data[self.CONTINUOUS_FEATURES + ["daya_ordinal"]]]
        for col in self.NOMINAL_FEATURES:
            expected_cats = self.one_hot_categories.get(col, [])
            for cat in expected_cats:
                col_name = f"{col}_{str(cat).replace(' ', '_').replace('/', '_').lower()}"
                encoded_dfs.append(pd.DataFrame({col_name: (data[col] == cat).astype(int)}, index=data.index))

        result_df = pd.concat(encoded_dfs, axis=1)
        return result_df

    def transform(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, Optional[pd.Series]]:
        """
        Mentransformasikan dataset baru sesuai statistik yang telah dipelajari.
        
        Returns:
            Tuple (X_transformed, y_transformed atau None)
        """
        if not self.is_fitted:
            raise RuntimeError("NTLDataPreprocessor belum difit. Jalankan fit() terlebih dahulu.")

        X = self._transform_features_only(df)
        
        # Pastikan kolom sesuai dengan self.feature_columns_
        for col in self.feature_columns_:
            if col not in X.columns:
                X[col] = 0
        X = X[self.feature_columns_]

        y = None
        if self.TARGET_COLUMN in df.columns:
            # Label Encoding Target: Normal -> 0, Temuan -> 1
            y = df[self.TARGET_COLUMN].astype(str).str.strip().str.lower().map({
                "temuan": 1,
                "1": 1,
                "normal": 0,
                "0": 0
            }).fillna(0).astype(int)

        return X, y

    def fit_transform(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, Optional[pd.Series]]:
        return self.fit(df).transform(df)

    def save(self, filepath: str) -> None:
        """Menyimpan artefak preprocessor ke disk."""
        os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
        with open(filepath, "wb") as f:
            pickle.dump(self, f)
        logger.info(f"Preprocessor tersimpan di: {filepath}")

    @classmethod
    def load(cls, filepath: str) -> "NTLDataPreprocessor":
        """Memuat artefak preprocessor dari disk."""
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"File preprocessor tidak ditemukan: {filepath}")
        with open(filepath, "rb") as f:
            preprocessor = pickle.load(f)
        logger.info(f"Preprocessor berhasil dimuat dari: {filepath}")
        return preprocessor
