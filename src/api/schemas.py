"""
Skema Kontrak Data Pydantic (Fase Serving FastAPI)
Menjamin integritas data, validasi tipe, dan batasan nilai input inferensi serta umpan balik.
"""

from typing import List, Optional, Dict, Any
from datetime import datetime

try:
    from pydantic import BaseModel, Field
except ImportError:
    # Resilient fallback class jika dijalankan di bare-metal tanpa pydantic
    class Field:
        def __init__(self, default=..., **kwargs):
            self.default = default
            self.kwargs = kwargs

    class BaseModel:
        def __init__(self, **data):
            for k, v in data.items():
                setattr(self, k, v)
        def dict(self):
            return {k: v for k, v in self.__dict__.items() if not k.startswith("_")}


class CustomerFeatures(BaseModel):
    idpel_hashed: str = Field(..., description="ID Pelanggan tersamar (64-char hash)")
    tarif: str = Field(..., example="RUMAH TANGGA", description="Golongan tarif pelanggan")
    daya: str = Field(..., example="TR", description="Level daya: TR, TR-3L, TR-3TL, TM, TT")
    jenis_layanan: str = Field(..., example="PASKABAYAR", description="PRABAYAR atau PASKABAYAR")
    dlpd: str = Field(..., example="NORMAL", description="Kategori anomali DLPD")
    susut_penyulang: float = Field(..., ge=0.0, le=1.0, description="Persentase susut energi penyulang")
    status_unbalance_gardu: str = Field(..., example="Normal", description="Keseimbangan fasa gardu")
    status_beban_gardu: str = Field(..., example="Normal", description="Underload, Normal, Overload, Overblast")
    tfr: float = Field(..., ge=0.0, description="Transformer Fraud Rate historis")
    kondisi_wilayah: str = Field(..., example="DATARAN RENDAH", description="Geografis: DATARAN RENDAH/TINGGI/PANTAI")
    pr: float = Field(..., ge=0.0, le=100.0, description="Persentase kemiskinan wilayah (Poverty Rate)")

    class Config:
        schema_extra = {
            "example": {
                "idpel_hashed": "dab43eca2dcf5712136e200c6935ca1ceb8d45faf7b3ecbb82ef707989938505",
                "tarif": "RUMAH TANGGA",
                "daya": "TR",
                "jenis_layanan": "PASKABAYAR",
                "dlpd": "ANOMALI PEMBACAAN, INOVICE DAN TREN PEMAKAIAN ENERGI",
                "susut_penyulang": 0.1759,
                "status_unbalance_gardu": "Unbalance",
                "status_beban_gardu": "Overload",
                "tfr": 0.15,
                "kondisi_wilayah": "DATARAN RENDAH",
                "pr": 8.46
            }
        }


class PredictionResponse(BaseModel):
    idpel_hashed: str
    probability_score: float
    predicted_class: int
    prediction_label: str
    risk_level: str
    expected_cost: float
    model_version: str
    timestamp: str


class BulkPredictionRequest(BaseModel):
    customers: List[CustomerFeatures]


class BulkPredictionResponse(BaseModel):
    total_evaluated: int
    potentials_frauds: int
    top_k_prioritized: List[PredictionResponse]


class FeedbackRequest(BaseModel):
    idpel_hashed: str
    prediction_id: Optional[str] = None
    actual_finding: int = Field(..., ge=0, le=1, description="0 = Normal, 1 = Temuan P2TL")
    inspector_id: str = Field(..., example="REGU_BDG_01")
    berita_acara_no: Optional[str] = Field(None, example="BA/P2TL/2026/09/001")
    notes: Optional[str] = Field(None, example="Segel meter dirusak, jumper fasa ditemukan")


class FeedbackResponse(BaseModel):
    status: str
    message: str
    feedback_id: Optional[int] = None
    recorded_at: str


class HotSwapRequest(BaseModel):
    model_path: Optional[str] = "models_registry/best_ntl_model.pkl"
    preprocessor_path: Optional[str] = "models_registry/preprocessor.pkl"


class HotSwapResponse(BaseModel):
    status: str
    message: str
    active_version: str
    reloaded_at: str
