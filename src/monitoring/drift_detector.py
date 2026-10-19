"""
Modul Pemantauan Kuantitatif Data Drift & Concept Drift
Merujuk pada Sub-bab 2.6.4 (Model Drift dan Continuous Retraining) & 3.3.4 (Fase Otomasi).

Menerapkan:
1. Uji Covariate Shift (Data Drift):
   - Uji Dua Sampel Kolmogorov-Smirnov (KS-Test) untuk variabel kontinu (drift jika p < 0.05).
   - Population Stability Index (PSI) (drift signifikan jika PSI >= 0.25).
2. Uji Real Concept Drift:
   - Evaluasi penurunan metrik Recall / F1-Score terhadap umpan balik aktual lapangan (ground truth).
"""

import math
import logging
from typing import Dict, Any, List, Tuple, Sequence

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


def calculate_psi(
    expected: Sequence[float],
    actual: Sequence[float],
    num_buckets: int = 10
) -> float:
    """
    Menghitung Population Stability Index (PSI) antara data acuan (training) dan data produksi.
    PSI = sum((Actual% - Expected%) * ln(Actual% / Expected%))
    """
    exp_clean = sorted([float(x) for x in expected if x is not None and not (isinstance(x, float) and math.isnan(x))])
    act_clean = sorted([float(x) for x in actual if x is not None and not (isinstance(x, float) and math.isnan(x))])

    n_exp = len(exp_clean)
    n_act = len(act_clean)

    if n_exp == 0 or n_act == 0:
        return 0.0

    # Buat quantile bucket bounds
    bucket_bounds = []
    for i in range(1, num_buckets):
        idx = int(i * (n_exp / num_buckets))
        bucket_bounds.append(exp_clean[min(idx, n_exp - 1)])

    # Hitung counts dalam setiap bucket
    exp_counts = [0] * num_buckets
    act_counts = [0] * num_buckets

    def get_bucket(val, bounds):
        for b_idx, b_val in enumerate(bounds):
            if val <= b_val:
                return b_idx
        return len(bounds)

    for v in exp_clean:
        exp_counts[get_bucket(v, bucket_bounds)] += 1

    for v in act_clean:
        act_counts[get_bucket(v, bucket_bounds)] += 1

    eps = 1e-4
    psi_total = 0.0
    for e_cnt, a_cnt in zip(exp_counts, act_counts):
        e_pct = (e_cnt + eps) / (n_exp + eps * num_buckets)
        a_pct = (a_cnt + eps) / (n_act + eps * num_buckets)
        psi_total += (a_pct - e_pct) * math.log(a_pct / e_pct)

    return float(psi_total)


def run_ks_test(
    reference_data: Sequence[float],
    production_data: Sequence[float]
) -> Tuple[float, float, bool]:
    """
    Menjalankan Uji Dua Sampel Kolmogorov-Smirnov (KS-Test).
    """
    ref_clean = sorted([float(x) for x in reference_data if x is not None and not (isinstance(x, float) and math.isnan(x))])
    prod_clean = sorted([float(x) for x in production_data if x is not None and not (isinstance(x, float) and math.isnan(x))])

    n1 = len(ref_clean)
    n2 = len(prod_clean)

    if n1 == 0 or n2 == 0:
        return 0.0, 1.0, False

    try:
        from scipy.stats import ks_2samp
        res = ks_2samp(ref_clean, prod_clean)
        return float(res.statistic), float(res.pvalue), bool(res.pvalue < 0.05)
    except Exception:
        # Fallback penghitungan statistik D Kolmogorov-Smirnov
        all_vals = sorted(list(set(ref_clean + prod_clean)))
        max_diff = 0.0
        idx1 = 0
        idx2 = 0

        for val in all_vals:
            while idx1 < n1 and ref_clean[idx1] <= val:
                idx1 += 1
            while idx2 < n2 and prod_clean[idx2] <= val:
                idx2 += 1
            cdf1 = idx1 / n1
            cdf2 = idx2 / n2
            diff = abs(cdf1 - cdf2)
            if diff > max_diff:
                max_diff = diff

        # Aproksimasi asimptotik p-value Kolmogorov-Smirnov
        en = math.sqrt((n1 * n2) / (n1 + n2))
        lambda_val = (en + 0.12 + 0.11 / en) * max_diff
        # Formula Kolmogorov p-value
        p_val = max(0.0, min(1.0, 2.0 * math.exp(-2.0 * (lambda_val ** 2))))
        is_drift = bool(p_val < 0.05)
        return round(float(max_diff), 6), round(float(p_val), 6), is_drift


class DriftDetector:
    """
    Pemeriksa Drift Kuantitatif Sistem MLOps NTL.
    """

    CONTINUOUS_FEATURES = ["susut_penyulang", "tfr", "pr"]

    def __init__(self, baseline_df: Any):
        self.baseline_df = baseline_df

    def check_data_drift(self, current_df: Any) -> Dict[str, Any]:
        drift_results = {}
        overall_drift_detected = False

        for feature in self.CONTINUOUS_FEATURES:
            ref_vals = list(self.baseline_df[feature]) if hasattr(self.baseline_df, "__getitem__") else []
            curr_vals = list(current_df[feature]) if hasattr(current_df, "__getitem__") else []

            ks_stat, p_val, ks_drift = run_ks_test(ref_vals, curr_vals)
            psi_val = calculate_psi(ref_vals, curr_vals)
            psi_drift = bool(psi_val >= 0.25)

            feature_drift = ks_drift or psi_drift
            if feature_drift:
                overall_drift_detected = True

            drift_results[feature] = {
                "ks_statistic": round(ks_stat, 6),
                "p_value": round(p_val, 6),
                "psi_value": round(psi_val, 6),
                "ks_drift_flag": ks_drift,
                "psi_drift_flag": psi_drift,
                "is_drift": feature_drift
            }

        return {
            "overall_data_drift": overall_drift_detected,
            "feature_details": drift_results
        }

    def check_concept_drift(
        self,
        y_true_feedback: Sequence[int],
        y_pred_model: Sequence[int],
        baseline_f1: float = 0.75,
        baseline_recall: float = 0.75,
        tolerance_drop: float = 0.10
    ) -> Dict[str, Any]:
        """
        Mengevaluasi Real Concept Drift melalui penurunan metrik F1-Score DAN Recall.

        Sesuai Proposal §3.3.4 Poin 5:
        "Jika metrik F1-Score ATAU Recall jatuh di bawah batas toleransi (≥10%),
        sistem akan mencatat terjadinya pergeseran hubungan target-prediktor."

        Drift terdeteksi jika: (f1_drop >= 0.10) OR (recall_drop >= 0.10)

        Args:
            y_true_feedback: Label ground truth dari umpan balik petugas P2TL lapangan.
            y_pred_model: Label prediksi model yang sedang berjalan di produksi.
            baseline_f1: Nilai F1-Score acuan saat model pertama kali di-deploy.
            baseline_recall: Nilai Recall acuan saat model pertama kali di-deploy.
            tolerance_drop: Ambang batas penurunan yang memicu drift alert (default=0.10 / 10%).

        Returns:
            Dict berisi status drift, metrik terkini, dan rekomendasi aksi.
        """
        y_true = list(y_true_feedback)
        y_pred = list(y_pred_model)

        tp = sum(1 for yt, yp in zip(y_true, y_pred) if yt == 1 and yp == 1)
        fp = sum(1 for yt, yp in zip(y_true, y_pred) if yt == 0 and yp == 1)
        fn = sum(1 for yt, yp in zip(y_true, y_pred) if yt == 1 and yp == 0)

        precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0

        # Hitung penurunan F1 dan Recall secara terpisah
        f1_drop = baseline_f1 - f1
        recall_drop = baseline_recall - recall

        # Evaluasi drift per metrik
        is_f1_drift = bool(f1_drop >= tolerance_drop)
        is_recall_drift = bool(recall_drop >= tolerance_drop)

        # Concept Drift terdeteksi jika SALAH SATU metrik melampaui toleransi
        is_concept_drift = is_f1_drift or is_recall_drift

        # Tentukan alasan drift untuk logging diagnostik
        drift_reasons = []
        if is_f1_drift:
            drift_reasons.append(f"F1-Score turun {f1_drop:.4f} (baseline={baseline_f1:.4f} → current={f1:.4f})")
        if is_recall_drift:
            drift_reasons.append(f"Recall turun {recall_drop:.4f} (baseline={baseline_recall:.4f} → current={recall:.4f})")

        return {
            "current_f1": round(float(f1), 4),
            "current_recall": round(float(recall), 4),
            "current_precision": round(float(precision), 4),
            "baseline_f1": round(float(baseline_f1), 4),
            "baseline_recall": round(float(baseline_recall), 4),
            "f1_drop": round(float(f1_drop), 4),
            "recall_drop": round(float(recall_drop), 4),
            "is_f1_drift": is_f1_drift,
            "is_recall_drift": is_recall_drift,
            "is_concept_drift": is_concept_drift,
            "drift_reasons": drift_reasons,
            "action_required": "TRIGGER_RETRAINING" if is_concept_drift else "SYSTEM_HEALTHY"
        }
