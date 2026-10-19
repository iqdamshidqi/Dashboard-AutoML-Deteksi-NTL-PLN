import unittest
import random
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.monitoring.drift_detector import calculate_psi, run_ks_test, DriftDetector


class TestDriftDetector(unittest.TestCase):

    def test_psi_identical_distributions(self):
        random.seed(42)
        base = [random.gauss(10.0, 2.0) for _ in range(1500)]
        curr = [random.gauss(10.0, 2.0) for _ in range(1500)]
        psi = calculate_psi(base, curr, num_buckets=10)
        # Distribusi identik harus memiliki PSI kecil (< 0.10)
        self.assertLess(psi, 0.10)

    def test_psi_shifted_distributions(self):
        random.seed(42)
        base = [random.gauss(10.0, 1.0) for _ in range(1500)]
        # Geser rata-rata secara signifikan
        curr = [random.gauss(25.0, 4.0) for _ in range(1500)]
        psi = calculate_psi(base, curr, num_buckets=10)
        # Distribusi bergeser ekstrem harus memiliki PSI >= 0.25 (Drift Signifikan)
        self.assertGreaterEqual(psi, 0.25)

    def test_ks_test(self):
        random.seed(42)
        ref = [random.uniform(0.0, 1.0) for _ in range(1000)]
        prod_same = [random.uniform(0.0, 1.0) for _ in range(1000)]
        stat, p_val, is_drift = run_ks_test(ref, prod_same)
        self.assertFalse(is_drift)
        self.assertGreater(p_val, 0.05)

    def test_concept_drift_logic(self):
        dummy_data = {
            "susut_penyulang": [0.1, 0.2],
            "tfr": [0.05, 0.10],
            "pr": [8.0, 9.0]
        }
        detector = DriftDetector(dummy_data)

        # Skenario 1: Prediksi akurat (F1 tinggi, Recall tinggi)
        y_true = [1, 1, 1, 0, 0, 0, 0, 0]
        y_pred_good = [1, 1, 1, 0, 0, 0, 0, 0]
        res_good = detector.check_concept_drift(
            y_true, y_pred_good,
            baseline_f1=0.80, baseline_recall=0.80, tolerance_drop=0.10
        )
        self.assertFalse(res_good["is_concept_drift"])
        self.assertFalse(res_good["is_f1_drift"])
        self.assertFalse(res_good["is_recall_drift"])
        self.assertEqual(res_good["action_required"], "SYSTEM_HEALTHY")

        # Skenario 2: Prediksi jeblok total (F1 drop DAN Recall drop drastis)
        y_pred_bad = [0, 0, 0, 1, 1, 1, 0, 0]  # F1 = 0, Recall = 0
        res_bad = detector.check_concept_drift(
            y_true, y_pred_bad,
            baseline_f1=0.80, baseline_recall=0.80, tolerance_drop=0.10
        )
        self.assertTrue(res_bad["is_concept_drift"])
        self.assertTrue(res_bad["is_f1_drift"])
        self.assertTrue(res_bad["is_recall_drift"])
        self.assertEqual(res_bad["action_required"], "TRIGGER_RETRAINING")

        # Skenario 3: Recall turun drastis, tapi F1 masih di atas toleransi
        # y_true: 3 positif, 5 negatif
        # y_pred: hanya 1 positif terdeteksi (recall = 1/3 = 0.33)
        # Precision = 1/1 = 1.0, F1 = 2*(1.0*0.33)/(1.0+0.33) = 0.50
        y_true_3 = [1, 1, 1, 0, 0, 0, 0, 0]
        y_pred_recall_drop = [1, 0, 0, 0, 0, 0, 0, 0]
        res_recall = detector.check_concept_drift(
            y_true_3, y_pred_recall_drop,
            baseline_f1=0.50, baseline_recall=0.80, tolerance_drop=0.10
        )
        # F1 = 0.50, baseline_f1=0.50 → f1_drop = 0.0 (tidak drift)
        self.assertFalse(res_recall["is_f1_drift"])
        # Recall = 0.33, baseline_recall=0.80 → recall_drop = 0.47 (drift!)
        self.assertTrue(res_recall["is_recall_drift"])
        # Keseluruhan drift harus True karena Recall drift
        self.assertTrue(res_recall["is_concept_drift"])
        self.assertEqual(res_recall["action_required"], "TRIGGER_RETRAINING")
        self.assertGreaterEqual(res_recall["recall_drop"], 0.10)


if __name__ == "__main__":
    unittest.main()

