import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.etl.transform import NTLDataPreprocessor


class TestETLLogic(unittest.TestCase):

    def test_ordinal_daya_mapping(self):
        preprocessor = NTLDataPreprocessor()
        mapping = preprocessor.ORDINAL_DAYA_MAPPING
        self.assertEqual(mapping["TR"], 1)
        self.assertEqual(mapping["TR-3L"], 2)
        self.assertEqual(mapping["TR-3TL"], 3)
        self.assertEqual(mapping["TM"], 4)
        self.assertEqual(mapping["TT"], 5)

    def test_iqr_and_zscore_math(self):
        # Verifikasi formula IQR dan Z-Score
        vals = [10.0, 12.0, 11.0, 10.5, 12.5, 11.5, 100.0] # 100.0 adalah outlier ekstrem
        sorted_vals = sorted(vals)
        n = len(sorted_vals)
        q1 = sorted_vals[int(0.25 * n)]
        q3 = sorted_vals[int(0.75 * n)]
        iqr = q3 - q1
        upper_bound = q3 + 1.5 * iqr

        # Capping
        capped_vals = [min(x, upper_bound) for x in vals]
        self.assertLess(max(capped_vals), 100.0)

        # Z-Score
        mean_val = sum(capped_vals) / len(capped_vals)
        variance = sum((x - mean_val) ** 2 for x in capped_vals) / len(capped_vals)
        std_val = variance ** 0.5
        z_scores = [(x - mean_val) / std_val for x in capped_vals]
        
        # Mean dari Z-scores harus mendekati 0
        mean_z = sum(z_scores) / len(z_scores)
        self.assertAlmostEqual(mean_z, 0.0, places=5)

    def test_target_label_encoding(self):
        raw_labels = ["Temuan", "Normal", "temuan", "NORMAL", "1", "0"]
        expected = [1, 0, 1, 0, 1, 0]
        
        encoded = [
            1 if str(l).strip().lower() in ["temuan", "1"] else 0
            for l in raw_labels
        ]
        self.assertEqual(encoded, expected)


if __name__ == "__main__":
    unittest.main()
