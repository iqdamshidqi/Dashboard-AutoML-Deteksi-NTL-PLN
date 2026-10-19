/**
 * Service API Komunikasi Frontend ke Backend FastAPI
 * Mengatur request inferensi, feedback loop, dan metrik monitoring.
 */

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface CustomerProfile {
  idpel_hashed: string;
  tarif: string;
  daya: string;
  jenis_layanan: string;
  dlpd: string;
  susut_penyulang: number;
  status_unbalance_gardu: string;
  status_beban_gardu: string;
  tfr: number;
  kondisi_wilayah: string;
  pr: number;
}

export interface PredictionResult {
  idpel_hashed: string;
  probability_score: number;
  predicted_class: number;
  prediction_label: string;
  risk_level: string;
  expected_cost: number;
  model_version: string;
  timestamp: string;
}

export interface KPIMetrics {
  total_inspections: number;
  total_findings: number;
  hit_rate: number;
  fold_improvement: number;
  saved_kwh: number;
  saved_rupiah: number;
}

export interface DriftMetrics {
  status: string;
  last_checked: string;
  overall_drift_detected: boolean;
  features: Record<string, {
    ks_statistic: number;
    p_value: number;
    psi: number;
    status: string;
  }>;
  concept_drift: {
    current_f1: number;
    baseline_f1: number;
    f1_drop: number;
    current_recall?: number;
    baseline_recall?: number;
    recall_drop?: number;
    is_drift: boolean;
    action_required?: string;
  };
}

export interface ROCCurveData {
  fpr: number[];
  tpr: number[];
  thresholds: number[];
  auc_roc: number;
  num_points: number;
}

export interface EDASummary {
  class_imbalance: {
    labels: string[];
    counts: number[];
    percentages: number[];
    imbalance_ratio: string;
  };
  feature_correlations: {
    features: string[];
    target_correlation: number[];
  };
  temporal_profile: {
    months: string[];
    avg_load_kwh: number[];
    anomaly_rate_pct: number[];
  };
  feature_distributions: Record<string, {
    min: number;
    q1: number;
    median: number;
    q3: number;
    max: number;
  }>;
}


export interface FeedbackPayload {
  idpel_hashed: string;
  actual_finding: number;
  inspector_id: string;
  berita_acara_no?: string;
  notes?: string;
}

export const fetchKPIMetrics = async (): Promise<KPIMetrics> => {
  try {
    const res = await fetch(`${API_BASE_URL}/metrics/kpi`);
    if (!res.ok) throw new Error("Gagal mengambil metrik KPI");
    return await res.json();
  } catch (e) {
    // Mock fallback untuk preview UI
    return {
      total_inspections: 14250,
      total_findings: 2565,
      hit_rate: 0.18,
      fold_improvement: 3.85,
      saved_kwh: 3078000.0,
      saved_rupiah: 4446786600.0
    };
  }
};

export const fetchDriftMetrics = async (): Promise<DriftMetrics> => {
  try {
    const res = await fetch(`${API_BASE_URL}/metrics/drift`);
    if (!res.ok) throw new Error("Gagal mengambil data drift");
    return await res.json();
  } catch (e) {
    return {
      status: "MONITORING_ACTIVE",
      last_checked: new Date().toISOString(),
      overall_drift_detected: false,
      features: {
        susut_penyulang: { ks_statistic: 0.021, p_value: 0.42, psi: 0.045, status: "STABLE" },
        tfr: { ks_statistic: 0.015, p_value: 0.68, psi: 0.032, status: "STABLE" },
        pr: { ks_statistic: 0.018, p_value: 0.55, psi: 0.028, status: "STABLE" }
      },
      concept_drift: {
        current_f1: 0.764,
        baseline_f1: 0.780,
        f1_drop: 0.016,
        current_recall: 0.752,
        baseline_recall: 0.770,
        recall_drop: 0.018,
        is_drift: false,
        action_required: "SYSTEM_HEALTHY"
      }
    };
  }
};

export const fetchROCCurve = async (): Promise<ROCCurveData> => {
  try {
    const res = await fetch(`${API_BASE_URL}/metrics/roc`);
    if (!res.ok) throw new Error("Gagal mengambil data kurva ROC");
    return await res.json();
  } catch (e) {
    return {
      fpr: [0.0, 0.02, 0.05, 0.10, 0.15, 0.25, 0.40, 0.60, 0.80, 1.0],
      tpr: [0.0, 0.35, 0.60, 0.78, 0.85, 0.91, 0.95, 0.98, 0.99, 1.0],
      thresholds: [1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.0],
      auc_roc: 0.892,
      num_points: 10
    };
  }
};

export const fetchEDASummary = async (): Promise<EDASummary> => {
  try {
    const res = await fetch(`${API_BASE_URL}/eda/summary`);
    if (!res.ok) throw new Error("Gagal mengambil ringkasan EDA");
    return await res.json();
  } catch (e) {
    return {
      class_imbalance: {
        labels: ["Normal (0)", "Temuan Anomali/Fraud (1)"],
        counts: [4439898, 334442],
        percentages: [93.0, 7.0],
        imbalance_ratio: "13.3 : 1"
      },
      feature_correlations: {
        features: ["dlpd", "susut_penyulang", "status_unbalance_gardu", "tfr", "pr", "daya_ordinal"],
        target_correlation: [0.452, 0.381, 0.315, 0.289, 0.142, 0.088]
      },
      temporal_profile: {
        months: ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"],
        avg_load_kwh: [1420, 1380, 1450, 1510, 1490, 1530, 1580, 1610, 1590, 1540, 1480, 1500],
        anomaly_rate_pct: [6.2, 6.5, 6.8, 7.1, 6.9, 7.4, 7.8, 8.1, 7.5, 7.0, 6.7, 6.4]
      },
      feature_distributions: {
        susut_penyulang: { min: 0.07, q1: 4.06, median: 7.10, q3: 9.07, max: 16.07 },
        tfr: { min: 0.0, q1: 0.0, median: 5.36, q3: 10.0, max: 100.0 },
        pr: { min: 8.46, q1: 8.46, median: 8.46, q3: 8.46, max: 8.46 }
      }
    };
  }
};


export const submitP2TLFeedback = async (payload: FeedbackPayload): Promise<any> => {
  const res = await fetch(`${API_BASE_URL}/feedback`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  if (!res.ok) throw new Error("Gagal mengirim umpan balik");
  return await res.json();
};

export const triggerModelReload = async (): Promise<any> => {
  const res = await fetch(`${API_BASE_URL}/model/reload`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({})
  });
  if (!res.ok) throw new Error("Gagal memuat ulang model");
  return await res.json();
};
