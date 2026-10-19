"""
Modul Evaluasi Kinerja Model Deteksi NTL
Mengintegrasikan metrik statistik standar (AUC-ROC, F1, Recall, Precision, Accuracy)
dan metrik bisnis operasional industri kelistrikan (Hit Rate, Fold Improvement, Cost Savings).

Fitur tambahan:
- Ekspor titik-titik kurva ROC (FPR, TPR, thresholds) ke format dict/JSON
  untuk rendering grafik kurva ROC interaktif di dashboard Next.js.

Merujuk pada Sub-bab 2.3.2 (Metrik Evaluasi Khusus Kasus Deteksi NTL).
"""

import json
import os
import logging
from typing import Dict, Any, Optional, Sequence, List, Tuple

try:
    import numpy as np
except ImportError:
    np = None

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def calculate_metrics(
    y_true: Sequence[int],
    y_probs: Sequence[float],
    threshold: float = 0.5,
    avg_kwh_loss_per_fraud: float = 1200.0,
    tariff_per_kwh: float = 1444.70
) -> Dict[str, Any]:
    """
    Menghitung metrik performa komprehensif.
    """
    y_true_list = list(y_true)
    y_probs_list = list(y_probs)
    y_pred_list = [1 if p >= threshold else 0 for p in y_probs_list]

    tp = sum(1 for yt, yp in zip(y_true_list, y_pred_list) if yt == 1 and yp == 1)
    tn = sum(1 for yt, yp in zip(y_true_list, y_pred_list) if yt == 0 and yp == 0)
    fp = sum(1 for yt, yp in zip(y_true_list, y_pred_list) if yt == 0 and yp == 1)
    fn = sum(1 for yt, yp in zip(y_true_list, y_pred_list) if yt == 1 and yp == 0)

    total = len(y_true_list)
    accuracy = (tp + tn) / total if total > 0 else 0.0
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    specificity = tn / (tn + fp) if (tn + fp) > 0 else 0.0
    f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0

    # Kalkulasi AUC-ROC (metode Rank / Wilcoxon-Mann-Whitney)
    auc_roc = 0.5
    try:
        from sklearn.metrics import roc_auc_score
        auc_roc = float(roc_auc_score(y_true_list, y_probs_list))
    except Exception:
        pos = [p for yt, p in zip(y_true_list, y_probs_list) if yt == 1]
        neg = [p for yt, p in zip(y_true_list, y_probs_list) if yt == 0]
        if pos and neg:
            count = 0.0
            for p in pos:
                count += sum(1.0 for n in neg if p > n) + sum(0.5 for n in neg if p == n)
            auc_roc = float(count / (len(pos) * len(neg)))

    base_prevalence = sum(y_true_list) / total if total > 0 else 0.0
    hit_rate = precision
    fold_improvement = (hit_rate / base_prevalence) if base_prevalence > 0 else 1.0

    saved_kwh = float(tp * avg_kwh_loss_per_fraud)
    saved_rupiah = float(saved_kwh * tariff_per_kwh)

    return {
        "threshold": float(threshold),
        "tp": tp,
        "tn": tn,
        "fp": fp,
        "fn": fn,
        "accuracy": round(accuracy, 4),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "specificity": round(specificity, 4),
        "f1_score": round(f1, 4),
        "auc_roc": round(auc_roc, 4),
        "base_prevalence": round(base_prevalence, 4),
        "hit_rate": round(hit_rate, 4),
        "fold_improvement": round(fold_improvement, 2),
        "saved_kwh": round(saved_kwh, 2),
        "saved_rupiah": round(saved_rupiah, 2)
    }


def export_roc_curve_data(
    y_true: Sequence[int],
    y_probs: Sequence[float],
    num_points: int = 200,
    output_json_path: Optional[str] = None
) -> Dict[str, Any]:
    """
    Mengekstrak titik-titik kurva ROC (FPR, TPR, thresholds) dan nilai AUC-ROC
    untuk rendering grafik kurva ROC interaktif di dashboard Next.js.

    Titik-titik kurva disampling menjadi num_points agar payload JSON tetap
    ringan untuk transmisi HTTP ke frontend.

    Args:
        y_true: Array label ground truth (0/1).
        y_probs: Array probabilitas prediksi kelas positif (pencurian).
        num_points: Jumlah titik kurva yang diekspor (default=200).
        output_json_path: Jika diisi, simpan data kurva ROC ke file JSON.

    Returns:
        Dict berisi:
        - fpr: List[float] — False Positive Rate per titik threshold
        - tpr: List[float] — True Positive Rate per titik threshold
        - thresholds: List[float] — Nilai threshold per titik
        - auc_roc: float — Nilai Area Under ROC Curve
    """
    y_true_list = list(y_true)
    y_probs_list = list(y_probs)

    fpr_list: List[float] = []
    tpr_list: List[float] = []
    threshold_list: List[float] = []

    try:
        # Gunakan sklearn jika tersedia (lebih efisien dan akurat)
        from sklearn.metrics import roc_curve, auc
        fpr_arr, tpr_arr, thresh_arr = roc_curve(y_true_list, y_probs_list)
        auc_roc = float(auc(fpr_arr, tpr_arr))

        # Downsample titik kurva agar payload ringan
        total_points = len(fpr_arr)
        if total_points > num_points:
            step = max(1, total_points // num_points)
            indices = list(range(0, total_points, step))
            # Pastikan titik terakhir selalu disertakan
            if indices[-1] != total_points - 1:
                indices.append(total_points - 1)
        else:
            indices = list(range(total_points))

        fpr_list = [round(float(fpr_arr[i]), 6) for i in indices]
        tpr_list = [round(float(tpr_arr[i]), 6) for i in indices]
        threshold_list = [round(float(thresh_arr[i]), 6) if i < len(thresh_arr) else 1.0
                          for i in indices]

    except ImportError:
        # Fallback: hitung manual jika sklearn tidak tersedia
        logger.info("sklearn tidak tersedia. Menghitung kurva ROC secara manual...")

        # Urutkan berdasarkan probabilitas (descending) untuk sweeping threshold
        sorted_pairs = sorted(
            zip(y_probs_list, y_true_list),
            key=lambda x: -x[0]
        )

        total_pos = sum(1 for yt in y_true_list if yt == 1)
        total_neg = sum(1 for yt in y_true_list if yt == 0)

        if total_pos == 0 or total_neg == 0:
            return {
                "fpr": [0.0, 1.0],
                "tpr": [0.0, 1.0],
                "thresholds": [1.0, 0.0],
                "auc_roc": 0.5
            }

        # Sweep melalui threshold yang unik
        tp_count = 0
        fp_count = 0
        raw_fpr = [0.0]
        raw_tpr = [0.0]
        raw_thresh = [1.0]

        for prob, label in sorted_pairs:
            if label == 1:
                tp_count += 1
            else:
                fp_count += 1
            raw_fpr.append(fp_count / total_neg)
            raw_tpr.append(tp_count / total_pos)
            raw_thresh.append(prob)

        # Hitung AUC menggunakan metode trapezoid
        auc_roc = 0.0
        for i in range(1, len(raw_fpr)):
            auc_roc += (raw_fpr[i] - raw_fpr[i - 1]) * (raw_tpr[i] + raw_tpr[i - 1]) / 2.0

        # Downsample
        total_points = len(raw_fpr)
        if total_points > num_points:
            step = max(1, total_points // num_points)
            indices = list(range(0, total_points, step))
            if indices[-1] != total_points - 1:
                indices.append(total_points - 1)
        else:
            indices = list(range(total_points))

        fpr_list = [round(raw_fpr[i], 6) for i in indices]
        tpr_list = [round(raw_tpr[i], 6) for i in indices]
        threshold_list = [round(raw_thresh[i], 6) for i in indices]

    result = {
        "fpr": fpr_list,
        "tpr": tpr_list,
        "thresholds": threshold_list,
        "auc_roc": round(float(auc_roc), 4),
        "num_points": len(fpr_list)
    }

    # Simpan ke file JSON jika path diberikan
    if output_json_path:
        os.makedirs(os.path.dirname(output_json_path) or ".", exist_ok=True)
        with open(output_json_path, "w") as f:
            json.dump(result, f, indent=2)
        logger.info(f"Data kurva ROC berhasil disimpan ke: {output_json_path}")

    return result
