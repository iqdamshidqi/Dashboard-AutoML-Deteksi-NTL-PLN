import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.models.cost_matrix import AsymmetricCostMatrix
from src.models.evaluate_metrics import calculate_metrics


class TestCostMatrix(unittest.TestCase):

    def setUp(self):
        self.cost_matrix = AsymmetricCostMatrix(cost_fn=10.0, cost_fp=1.0)

    def test_total_cost_calculation(self):
        # 10 samples: 2 positive, 8 negative
        y_true = [1, 1, 0, 0, 0, 0, 0, 0, 0, 0]
        
        # Skenario 1: Prediksi sempurna (No FN, No FP)
        y_pred_perfect = [1, 1, 0, 0, 0, 0, 0, 0, 0, 0]
        cost_perfect = self.cost_matrix.calculate_total_cost(y_true, y_pred_perfect)
        self.assertEqual(cost_perfect, 0.0)

        # Skenario 2: 1 FN (gagal deteksi 1 pencuri) -> Cost = 1 * 10 = 10
        y_pred_1fn = [1, 0, 0, 0, 0, 0, 0, 0, 0, 0]
        cost_1fn = self.cost_matrix.calculate_total_cost(y_true, y_pred_1fn)
        self.assertEqual(cost_1fn, 10.0)

        # Skenario 3: 2 FP (datangi 2 pelanggan normal) -> Cost = 2 * 1 = 2
        y_pred_2fp = [1, 1, 1, 1, 0, 0, 0, 0, 0, 0]
        cost_2fp = self.cost_matrix.calculate_total_cost(y_true, y_pred_2fp)
        self.assertEqual(cost_2fp, 2.0)

    def test_threshold_optimization(self):
        y_true = [1, 1, 1, 0, 0, 0, 0, 0, 0, 0]
        # Probabilitas model
        y_probs = [0.9, 0.8, 0.35, 0.1, 0.2, 0.05, 0.15, 0.25, 0.02, 0.12]
        
        best_tau, min_cost = self.cost_matrix.optimize_threshold(y_true, y_probs)
        self.assertTrue(0.05 <= best_tau <= 0.95)
        self.assertLess(min_cost, 30.0)

    def test_evaluate_metrics(self):
        y_true = [1, 1, 0, 0]
        y_probs = [0.9, 0.7, 0.2, 0.1]
        
        metrics = calculate_metrics(y_true, y_probs, threshold=0.5)
        self.assertEqual(metrics["accuracy"], 1.0)
        self.assertEqual(metrics["precision"], 1.0)
        self.assertEqual(metrics["recall"], 1.0)
        self.assertEqual(metrics["f1_score"], 1.0)
        self.assertEqual(metrics["hit_rate"], 1.0)
    def test_export_roc_curve_data(self):
        from src.models.evaluate_metrics import export_roc_curve_data
        y_true = [1, 1, 0, 0]
        y_probs = [0.9, 0.7, 0.2, 0.1]
        roc_data = export_roc_curve_data(y_true, y_probs, num_points=10)
        self.assertIn("fpr", roc_data)
        self.assertIn("tpr", roc_data)
        self.assertIn("thresholds", roc_data)
        self.assertIn("auc_roc", roc_data)
        self.assertEqual(roc_data["auc_roc"], 1.0)
        self.assertGreater(len(roc_data["fpr"]), 0)


if __name__ == "__main__":
    unittest.main()

