-- ====================================================================
-- Database Initialization Script for NTL Detection MLOps Platform
-- PT PLN (Persero) UID Jawa Barat
-- ====================================================================

CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- 1. Dimensi Pelanggan (dim_pelanggan)
CREATE TABLE IF NOT EXISTS dim_pelanggan (
    idpel_hashed VARCHAR(64) PRIMARY KEY,
    tarif VARCHAR(32) NOT NULL,
    daya VARCHAR(16) NOT NULL,
    jenis_layanan VARCHAR(32) NOT NULL,
    kondisi_wilayah VARCHAR(32) NOT NULL,
    pr NUMERIC(6, 2) NOT NULL, -- Poverty Rate (%)
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 2. Fakta Kondisi Jaringan & Gardu (fact_jaringan_gardu)
CREATE TABLE IF NOT EXISTS fact_jaringan_gardu (
    id BIGSERIAL PRIMARY KEY,
    idpel_hashed VARCHAR(64) REFERENCES dim_pelanggan(idpel_hashed) ON DELETE CASCADE,
    susut_penyulang NUMERIC(8, 4) NOT NULL,
    status_unbalance_gardu VARCHAR(32) NOT NULL,
    status_beban_gardu VARCHAR(32) NOT NULL,
    tfr NUMERIC(8, 4) NOT NULL, -- Transformer Fraud Rate
    recorded_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 3. Fakta Inspeksi Lapangan P2TL Historis (fact_p2tl_inspeksi)
CREATE TABLE IF NOT EXISTS fact_p2tl_inspeksi (
    inspeksi_id BIGSERIAL PRIMARY KEY,
    idpel_hashed VARCHAR(64) REFERENCES dim_pelanggan(idpel_hashed) ON DELETE CASCADE,
    dlpd VARCHAR(128) NOT NULL,
    hasil VARCHAR(32) NOT NULL, -- 'Normal' atau 'Temuan'
    label_target SMALLINT NOT NULL, -- 0 = Normal, 1 = Temuan
    inspeksi_date DATE DEFAULT CURRENT_DATE
);

-- 4. Tabel Log Prediksi Analitik (analytics_predictions)
CREATE TABLE IF NOT EXISTS analytics_predictions (
    prediction_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    idpel_hashed VARCHAR(64) NOT NULL,
    probability_score NUMERIC(6, 4) NOT NULL,
    predicted_class SMALLINT NOT NULL, -- 0 atau 1
    cost_expected NUMERIC(14, 2) DEFAULT 0.0,
    model_version VARCHAR(64) NOT NULL,
    prediction_timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 5. Tabel Umpan Balik Aktual Lapangan (field_feedback_ground_truth)
CREATE TABLE IF NOT EXISTS field_feedback_ground_truth (
    feedback_id BIGSERIAL PRIMARY KEY,
    idpel_hashed VARCHAR(64) NOT NULL,
    prediction_id UUID,
    actual_finding SMALLINT NOT NULL, -- 0 = Normal, 1 = Temuan P2TL
    inspector_id VARCHAR(32),
    berita_acara_no VARCHAR(64),
    notes TEXT,
    verified_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 6. Tabel Registri Artefak Model (model_registry)
CREATE TABLE IF NOT EXISTS model_registry (
    model_id SERIAL PRIMARY KEY,
    model_name VARCHAR(64) NOT NULL,
    model_version VARCHAR(64) UNIQUE NOT NULL,
    algorithm VARCHAR(64) NOT NULL,
    file_path VARCHAR(255) NOT NULL,
    auc_roc NUMERIC(6, 4),
    f1_score NUMERIC(6, 4),
    recall NUMERIC(6, 4),
    precision_val NUMERIC(6, 4),
    hit_rate NUMERIC(6, 4),
    fold_improvement NUMERIC(6, 4),
    is_active BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 7. Tabel Pemantauan Uji Drift Kuantitatif (drift_monitoring_logs)
CREATE TABLE IF NOT EXISTS drift_monitoring_logs (
    log_id BIGSERIAL PRIMARY KEY,
    drift_type VARCHAR(32) NOT NULL, -- 'Covariate_Shift_KS', 'PSI', 'Concept_Drift'
    feature_name VARCHAR(64) NOT NULL,
    test_statistic NUMERIC(10, 6) NOT NULL,
    p_value NUMERIC(10, 6),
    is_drift_detected BOOLEAN NOT NULL,
    checked_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Indeks performa untuk kueri cepat
CREATE INDEX IF NOT EXISTS idx_pred_idpel ON analytics_predictions(idpel_hashed);
CREATE INDEX IF NOT EXISTS idx_pred_time ON analytics_predictions(prediction_timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_feedback_idpel ON field_feedback_ground_truth(idpel_hashed);
CREATE INDEX IF NOT EXISTS idx_jaringan_idpel ON fact_jaringan_gardu(idpel_hashed);
