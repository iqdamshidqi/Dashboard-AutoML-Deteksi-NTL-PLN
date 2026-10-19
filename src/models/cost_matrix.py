"""
Modul Asymmetric Cost Matrix & Cost-Sensitive Learning NTL
Merujuk pada Sub-bab 2.4.3 (Cost-Sensitive AutoML) dan 2.2.2 (Dampak Finansial NTL).

Formula Finansial:
- C_FN (False Negative): Kegagalan mendeteksi kecurangan (Kerugian energi kWh hilang terus menerus).
- C_FP (False Positive): Biaya operasional mendatangi pelanggan normal (transportasi, waktu regu P2TL).
- C_TP = 0 (Kecurangan terdeteksi, pendapatan diselamatkan / tagihan susulan dikenakan).
- C_TN = 0 (Pelanggan normal tidak diinspeksi).

Rasio Biaya Asimetris: C_FN >> C_FP.
"""

from typing import Dict, Tuple, List, Optional, Sequence, Union

try:
    import numpy as np
except ImportError:
    np = None


class AsymmetricCostMatrix:
    """
    Kelas penilai kerugian operasional dan optimasi ambang batas keputusan (threshold).
    Mendukung array NumPy maupun tipe Sequence Python native.
    """

    def __init__(
        self,
        cost_fn: float = 10.0,   # Bobot kerugian False Negative (misal: rasio 10x terhadap FP)
        cost_fp: float = 1.0,    # Bobot biaya False Positive (inspeksi sia-sia)
        cost_tp: float = 0.0,
        cost_tn: float = 0.0
    ):
        self.cost_fn = cost_fn
        self.cost_fp = cost_fp
        self.cost_tp = cost_tp
        self.cost_tn = cost_tn
        self.optimal_threshold: float = 0.5

    def calculate_total_cost(self, y_true: Sequence[int], y_pred: Sequence[int]) -> float:
        """
        Menghitung total kerugian finansial operasional PLN:
        Total Cost = (FN * C_FN) + (FP * C_FP) + (TP * C_TP) + (TN * C_TN)
        """
        tp = sum(1 for yt, yp in zip(y_true, y_pred) if yt == 1 and yp == 1)
        tn = sum(1 for yt, yp in zip(y_true, y_pred) if yt == 0 and yp == 0)
        fp = sum(1 for yt, yp in zip(y_true, y_pred) if yt == 0 and yp == 1)
        fn = sum(1 for yt, yp in zip(y_true, y_pred) if yt == 1 and yp == 0)

        total_cost = (
            fn * self.cost_fn +
            fp * self.cost_fp +
            tp * self.cost_tp +
            tn * self.cost_tn
        )
        return float(total_cost)

    def optimize_threshold(
        self,
        y_true: Sequence[int],
        y_probs: Sequence[float],
        threshold_range: Tuple[float, float, int] = (0.05, 0.95, 100)
    ) -> Tuple[float, float]:
        """
        Mencari batas keputusan probabilitas (threshold tau) yang meminimalkan total kerugian finansial.
        """
        start, end, steps = threshold_range
        step_size = (end - start) / (steps - 1) if steps > 1 else 0.1
        candidate_thresholds = [start + i * step_size for i in range(steps)]
        
        min_cost = float("inf")
        best_tau = 0.5

        for tau in candidate_thresholds:
            y_pred = [1 if p >= tau else 0 for p in y_probs]
            cost = self.calculate_total_cost(y_true, y_pred)
            if cost < min_cost:
                min_cost = cost
                best_tau = float(tau)

        self.optimal_threshold = best_tau
        return best_tau, min_cost

    def get_cost_summary(
        self,
        y_true: Sequence[int],
        y_probs: Sequence[float],
        threshold: Optional[float] = None
    ) -> Dict[str, float]:
        tau = threshold if threshold is not None else self.optimal_threshold
        y_pred = [1 if p >= tau else 0 for p in y_probs]

        tp = sum(1 for yt, yp in zip(y_true, y_pred) if yt == 1 and yp == 1)
        tn = sum(1 for yt, yp in zip(y_true, y_pred) if yt == 0 and yp == 0)
        fp = sum(1 for yt, yp in zip(y_true, y_pred) if yt == 0 and yp == 1)
        fn = sum(1 for yt, yp in zip(y_true, y_pred) if yt == 1 and yp == 0)

        total_cost = (fn * self.cost_fn) + (fp * self.cost_fp)
        hit_rate = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        base_prevalence = sum(y_true) / len(y_true) if len(y_true) > 0 else 0.0
        fold_improvement = (hit_rate / base_prevalence) if base_prevalence > 0 else 1.0

        return {
            "threshold": tau,
            "total_cost": total_cost,
            "tp": tp,
            "tn": tn,
            "fp": fp,
            "fn": fn,
            "hit_rate": hit_rate,
            "fold_improvement": fold_improvement
        }
