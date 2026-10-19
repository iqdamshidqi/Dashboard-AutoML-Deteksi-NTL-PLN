"""
Modul Inferensi Model Deteksi NTL
Memuat model terdaftar dan melakukan inferensi berbasis batas keputusan (optimal threshold).
"""

import os
import pickle
import logging
from typing import Dict, Any, Union, List
import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


class NTLPredictor:
    """
    Kelas pembungkus inferensi model NTL.
    """

    def __init__(self, model_path: str = "models_registry/best_ntl_model.pkl"):
        self.model_path = model_path
        self.model = None
        self.optimal_threshold: float = 0.5
        self.feature_names: List[str] = []
        self.cost_matrix: Dict[str, float] = {}
        self.model_version: str = "unknown"
        self.load_model(model_path)

    def load_model(self, model_path: str) -> None:
        """Memuat artefak model ke memori."""
        if not os.path.exists(model_path):
            logger.warning(f"File model belum ditemukan di: {model_path}")
            return
        with open(model_path, "rb") as f:
            artifact = pickle.load(f)
            self.model = artifact["model"]
            self.optimal_threshold = float(artifact.get("optimal_threshold", 0.5))
            self.feature_names = artifact.get("feature_names", [])
            self.cost_matrix = artifact.get("cost_matrix", {"c_fn": 10.0, "c_fp": 1.0})
            self.model_version = artifact.get("model_version", "unknown")
        logger.info(f"Model berhasil dimuat dari: {model_path} (Threshold={self.optimal_threshold:.4f})")

    def predict(self, X: pd.DataFrame) -> Dict[str, Any]:
        """
        Menghitung probabilitas risiko dan label kelas.
        """
        if self.model is None:
            raise RuntimeError("Model belum dimuat ke memori.")

        # Pastikan keselarasan fitur
        for col in self.feature_names:
            if col not in X.columns:
                X[col] = 0
        X_aligned = X[self.feature_names]

        # Estimasi Probabilitas
        probs = self.model.predict_proba(X_aligned)[:, 1]
        preds = (probs >= self.optimal_threshold).astype(int)

        # Estimasi expected cost
        c_fn = self.cost_matrix.get("c_fn", 10.0)
        c_fp = self.cost_matrix.get("c_fp", 1.0)
        # Expected cost if predicted 0 vs 1
        expected_cost = np.where(preds == 0, probs * c_fn, (1.0 - probs) * c_fp)

        return {
            "probabilities": probs.tolist(),
            "predicted_classes": preds.tolist(),
            "optimal_threshold": self.optimal_threshold,
            "expected_costs": expected_cost.tolist()
        }
