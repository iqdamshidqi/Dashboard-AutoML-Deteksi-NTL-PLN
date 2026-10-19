import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.api.schemas import CustomerFeatures, FeedbackRequest, PredictionResponse


class TestAPIContracts(unittest.TestCase):

    def test_valid_customer_features(self):
        data = {
            "idpel_hashed": "dab43eca2dcf5712136e200c6935ca1ceb8d45faf7b3ecbb82ef707989938505",
            "tarif": "RUMAH TANGGA",
            "daya": "TR",
            "jenis_layanan": "PASKABAYAR",
            "dlpd": "NORMAL",
            "susut_penyulang": 0.1759,
            "status_unbalance_gardu": "Normal",
            "status_beban_gardu": "Underload",
            "tfr": 0.0,
            "kondisi_wilayah": "DATARAN RENDAH",
            "pr": 8.46
        }
        cust = CustomerFeatures(**data)
        self.assertEqual(cust.idpel_hashed, data["idpel_hashed"])
        self.assertEqual(cust.tarif, "RUMAH TANGGA")
        self.assertEqual(cust.susut_penyulang, 0.1759)
        self.assertIn("idpel_hashed", cust.dict())

    def test_feedback_request(self):
        fb = FeedbackRequest(
            idpel_hashed="test12345",
            actual_finding=1,
            inspector_id="REGU_BDG_01",
            notes="Ditemukan bypass kWh meter"
        )
        self.assertEqual(fb.actual_finding, 1)
        self.assertEqual(fb.inspector_id, "REGU_BDG_01")
        self.assertEqual(fb.notes, "Ditemukan bypass kWh meter")

    def test_prediction_response_contract(self):
        resp = PredictionResponse(
            idpel_hashed="test12345",
            probability_score=0.88,
            predicted_class=1,
            prediction_label="Temuan P2TL",
            risk_level="Kritis",
            expected_cost=0.12,
            model_version="v1.0.0",
            timestamp="2026-09-16T15:00:00"
        )
        self.assertEqual(resp.risk_level, "Kritis")
        self.assertEqual(resp.predicted_class, 1)


if __name__ == "__main__":
    unittest.main()
