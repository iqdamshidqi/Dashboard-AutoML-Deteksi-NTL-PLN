"""
Orkestrator Training & Optimasi Model NTL (AutoML PyCaret Engine)
Arsitektur Decoupling: PySpark (Big Data ETL & Sampling) → PyCaret (AutoML CASH)

Menerapkan:
1. Stratified Sampling terkontrol via PySpark sampleBy() untuk dataset Big Data
2. Stratified Train-Test Split (80:20) pada data sampel
3. Asymmetric Cost Matrix Integration (C_FN >> C_FP)
4. CASH (Combined Algorithm Selection and Hyperparameter Optimization) via PyCaret
   - Opsi A: 14 Algoritma Klasifikasi Penuh (default)
   - Opsi B: 8 Algoritma Tree-Based sesuai Batasan Masalah §1.3
5. Bayesian Hyperparameter Tuning via TPE (Optuna)
6. Stratified 5-Fold Cross-Validation (preprocess=False, ETL sudah final)
7. Evaluasi Metrik Bisnis P2TL (Hit Rate & Fold Improvement)
8. Registrasi Model ke format serialisasi .pkl & metadata JSON
9. Distributed Batch Scoring via PySpark mapInPandas / pandas_udf

Referensi Proposal:
- §3.3.2 Fase Training & Optimasi Model (AutoML)
- §2.3.2 PyCaret sebagai Framework AutoML
- §2.3.3 Cost-Sensitive AutoML
- §2.3.4 Hyperparameter Tuning (Bayesian TPE)
- §2.3.5 Cross Validation (Stratified K-Fold)
"""

import os
import sys
import json
import pickle
import logging
import argparse
from datetime import datetime
from typing import Optional, List, Dict, Any, Tuple

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from src.models.cost_matrix import AsymmetricCostMatrix
from src.models.evaluate_metrics import calculate_metrics, export_roc_curve_data
from src.config import resolve_path

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


# ──────────────────────────────────────────────────────────────────────────────
# Daftar 8 Algoritma Tree-Based Classification sesuai Tabel 2.5 Proposal
# ──────────────────────────────────────────────────────────────────────────────
TREE_BASED_MODELS: List[str] = [
    "lightgbm",   # Light Gradient Boosting Machine
    "xgboost",    # Extreme Gradient Boosting
    "catboost",   # CatBoost Classifier
    "gbc",        # Gradient Boosting Classifier
    "rf",         # Random Forest Classifier
    "et",         # Extra Trees Classifier
    "ada",        # AdaBoost Classifier
    "dt",         # Decision Tree Classifier
]


# ══════════════════════════════════════════════════════════════════════════════
# TAHAP 0: STRATIFIED SAMPLING VIA PYSPARK (Big Data → Pandas DataFrame Bersih)
# ══════════════════════════════════════════════════════════════════════════════

def spark_stratified_sample(
    input_path: str,
    target_col: str = "target",
    sample_size: int = 50000,
    spark_master: str = "local[*]",
    seed: int = 42
) -> pd.DataFrame:
    """
    Melakukan stratified sampling pada dataset Big Data menggunakan PySpark sampleBy().

    Strategi:
    1. Membaca dataset besar di PySpark (tanpa memuat ke Pandas driver memory).
    2. Membersihkan null dan melakukan casting tipe data eksplisit (hindari DecimalType).
    3. Menghitung fraksi sampling proporsional per kelas target agar proporsi class
       imbalance tetap terjaga.
    4. Mengekspor subset terkontrol ke Pandas DataFrame bersih.

    Args:
        input_path: Path ke file dataset (CSV/Parquet).
        target_col: Nama kolom target klasifikasi.
        sample_size: Jumlah baris target yang ingin diambil sebagai sampel.
        spark_master: Spark master URL (default: local[*]).
        seed: Random seed untuk reprodusibilitas.

    Returns:
        pd.DataFrame bersih hasil stratified sampling, siap diproses PyCaret.
    """
    from pyspark.sql import SparkSession
    from pyspark.sql import functions as F
    from pyspark.sql.types import DoubleType, IntegerType, StringType

    logger.info(f"Menginisialisasi PySpark Session (master={spark_master})...")
    spark = SparkSession.builder \
        .appName("NTL-AutoML-StratifiedSampling") \
        .master(spark_master) \
        .config("spark.driver.memory", "4g") \
        .config("spark.sql.shuffle.partitions", "8") \
        .getOrCreate()

    # ─── Baca dataset ───
    logger.info(f"Membaca dataset Big Data dari: {input_path}")
    if input_path.endswith(".parquet"):
        sdf = spark.read.parquet(input_path)
    else:
        sdf = spark.read.csv(input_path, header=True, inferSchema=True)

    total_rows = sdf.count()
    logger.info(f"Total baris dataset asli: {total_rows:,}")

    # ─── Casting tipe data eksplisit (hindari DecimalType & tipe ambigu) ───
    numeric_cols = ["susut_penyulang", "tfr", "pr"]
    string_cols = ["tarif", "daya", "jenis_layanan", "dlpd",
                   "status_unbalance_gardu", "status_beban_gardu", "kondisi_wilayah"]

    for col_name in numeric_cols:
        if col_name in sdf.columns:
            sdf = sdf.withColumn(col_name, F.col(col_name).cast(DoubleType()))

    for col_name in string_cols:
        if col_name in sdf.columns:
            sdf = sdf.withColumn(col_name, F.col(col_name).cast(StringType()))

    # Pastikan kolom target bertipe integer
    if target_col in sdf.columns:
        sdf = sdf.withColumn(target_col, F.col(target_col).cast(IntegerType()))

    # ─── Drop baris dengan target null ───
    sdf = sdf.filter(F.col(target_col).isNotNull())

    # ─── Hitung distribusi kelas dan fraksi sampling proporsional ───
    class_counts = sdf.groupBy(target_col).count().collect()
    class_distribution = {row[target_col]: row["count"] for row in class_counts}
    logger.info(f"Distribusi kelas asli: {class_distribution}")

    # Hitung fraksi sampling agar total mendekati sample_size
    # sambil menjaga rasio class imbalance
    fractions = {}
    for cls, cnt in class_distribution.items():
        frac = min(1.0, (sample_size * (cnt / sum(class_distribution.values()))) / cnt)
        fractions[cls] = frac

    logger.info(f"Fraksi stratified sampling per kelas: {fractions}")

    # ─── Eksekusi stratified sampling via sampleBy() ───
    sampled_sdf = sdf.sampleBy(target_col, fractions=fractions, seed=seed)
    sampled_count = sampled_sdf.count()
    logger.info(f"Jumlah baris setelah stratified sampling: {sampled_count:,}")

    # ─── Konversi ke Pandas (data sampel sudah terkontrol ukurannya) ───
    logger.info("Mengkonversi data sampel PySpark → Pandas DataFrame...")
    pdf = sampled_sdf.toPandas()

    # Validasi distribusi kelas pada sampel
    if target_col in pdf.columns:
        sample_dist = pdf[target_col].value_counts().to_dict()
        logger.info(f"Distribusi kelas sampel (Pandas): {sample_dist}")

    spark.stop()
    logger.info("PySpark session berhasil dihentikan.")
    return pdf


# ══════════════════════════════════════════════════════════════════════════════
# TAHAP 1-8: PIPELINE TRAINING AUTOML (PYCARET ENGINE — TANPA FALLBACK)
# ══════════════════════════════════════════════════════════════════════════════

def train_pipeline(
    data_path: str,
    output_model_path: str = "models_registry/best_ntl_model.pkl",
    output_meta_path: str = "models_registry/model_metadata.json",
    cost_fn: float = 10.0,
    cost_fp: float = 1.0,
    sample_size: Optional[int] = None,
    tree_only: bool = False,
    use_spark_sampling: bool = False,
    spark_master: str = "local[*]"
) -> Dict[str, Any]:
    """
    Pipeline pelatihan model NTL menggunakan PyCaret AutoML engine.

    Eliminasi total fallback ke single algorithm — PyCaret compare_models()
    WAJIB berjalan untuk memenuhi prosedur proposal §3.3.2.

    Args:
        data_path: Path ke dataset hasil transformasi ETL (CSV/Parquet).
        output_model_path: Path penyimpanan artefak model .pkl.
        output_meta_path: Path penyimpanan metadata model .json.
        cost_fn: Bobot penalti False Negative (default=10.0).
        cost_fp: Bobot penalti False Positive (default=1.0).
        sample_size: Batasan jumlah sampel (opsional).
        tree_only: Jika True, hanya gunakan 8 algoritma tree-based (§1.3).
                   Jika False, gunakan seluruh 14 algoritma PyCaret (default).
        use_spark_sampling: Jika True, gunakan PySpark sampleBy() untuk sampling.
        spark_master: Spark master URL untuk mode PySpark.

    Returns:
        Dict metadata model yang berisi versi, metrik, dan path artefak.
    """
    data_path = str(resolve_path(data_path))
    output_model_path = str(resolve_path(output_model_path))
    output_meta_path = str(resolve_path(output_meta_path))

    logger.info("==========================================================")
    logger.info("      MEMULAI FASE 2: TRAINING & OPTIMASI MODEL (AUTOML)  ")
    logger.info("==========================================================")

    # ──────────────────────────────────────────────────────────────────────
    # STEP 1: Load Data (PySpark Stratified Sampling atau Pandas Langsung)
    # ──────────────────────────────────────────────────────────────────────
    if use_spark_sampling:
        logger.info("Mode: PySpark Stratified Sampling (Big Data → Pandas)")
        target_col_spark = "target" if "target" in pd.read_csv(data_path, nrows=1).columns else "hasil"
        df = spark_stratified_sample(
            input_path=data_path,
            target_col=target_col_spark,
            sample_size=sample_size or 50000,
            spark_master=spark_master
        )
    else:
        logger.info("Mode: Pandas Direct Loading")
        if data_path.endswith(".parquet"):
            df = pd.read_parquet(data_path)
        else:
            df = pd.read_csv(data_path, nrows=sample_size)

    # Drop idpel_hashed jika ada (bukan fitur prediktif)
    if "idpel_hashed" in df.columns:
        df = df.drop(columns=["idpel_hashed"])

    target_col = "target" if "target" in df.columns else "hasil"
    X = df.drop(columns=[target_col])
    y = df[target_col].astype(int)

    logger.info(f"Total Sampel: {len(df):,}, Fitur: {X.shape[1]}")
    logger.info(f"Rasio Target: Kelas 0 = {sum(y == 0):,}, Kelas 1 = {sum(y == 1):,} "
                f"({sum(y == 1)/len(y)*100:.2f}%)")

    # ──────────────────────────────────────────────────────────────────────
    # STEP 2: Stratified Train-Test Split (80% Train, 20% Holdout Test)
    # ──────────────────────────────────────────────────────────────────────
    from sklearn.model_selection import train_test_split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )
    logger.info(f"Ukuran Data Latih: {X_train.shape}, Data Uji: {X_test.shape}")

    # ──────────────────────────────────────────────────────────────────────
    # STEP 3: Formulasi Asymmetric Cost Matrix (C_FN >> C_FP)
    # ──────────────────────────────────────────────────────────────────────
    cost_matrix = AsymmetricCostMatrix(cost_fn=cost_fn, cost_fp=cost_fp)
    logger.info(f"Inisialisasi Cost Matrix: C_FN={cost_fn}, C_FP={cost_fp}, "
                f"Rasio={cost_fn/cost_fp:.0f}:1")

    # ──────────────────────────────────────────────────────────────────────
    # STEP 4: PyCaret AutoML — CASH (Compare, Tune, Finalize)
    #         TANPA FALLBACK ke single algorithm
    # ──────────────────────────────────────────────────────────────────────
    from pycaret.classification import (
        setup, compare_models, tune_model, finalize_model, save_model,
        get_config
    )

    # 4a. Inisialisasi PyCaret Environment
    #     preprocess=False karena semua preprocessing (encoding, scaling, imputation)
    #     sudah diselesaikan di Fase ETL (§3.3.1)
    logger.info("Menginisialisasi PyCaret Classification Setup...")
    train_data = pd.concat([X_train.reset_index(drop=True),
                            y_train.reset_index(drop=True)], axis=1)

    clf_setup = setup(
        data=train_data,
        target=target_col,
        preprocess=False,
        fold=5,
        session_id=42,
        verbose=False,
        html=False,
        log_experiment=False
    )
    logger.info("PyCaret Setup berhasil diinisialisasi (preprocess=False, fold=5).")

    # 4b. CASH — Combined Algorithm Selection via compare_models()
    if tree_only:
        # Opsi B (§1.3 Batasan Masalah): 8 algoritma Tree-Based Classification
        include_models = TREE_BASED_MODELS
        logger.info(f"Mode: Tree-Based Only — Komparasi {len(include_models)} algoritma "
                    f"tree-based ensemble (Tabel 2.5 Proposal).")
        logger.info(f"Algoritma: {include_models}")
        best_model_pycaret = compare_models(
            include=include_models,
            sort="AUC",
            n_select=1
        )
    else:
        # Opsi A (Default): Seluruh 14 algoritma klasifikasi PyCaret
        logger.info("Mode: Full AutoML — Komparasi seluruh 14 algoritma klasifikasi PyCaret.")
        best_model_pycaret = compare_models(
            sort="AUC",
            n_select=1
        )

    model_name = type(best_model_pycaret).__name__
    logger.info(f"Algoritma terbaik dari compare_models(): {model_name}")

    # 4c. Bayesian Hyperparameter Tuning via Tree-structured Parzen Estimator (TPE)
    logger.info("Menjalankan penalaan hyperparameter Bayesian (TPE via Optuna)...")
    tuned_model = tune_model(
        best_model_pycaret,
        search_library="optuna",
        search_algorithm="tpe",
        optimize="AUC",
        verbose=False
    )
    tuned_model_name = type(tuned_model).__name__
    logger.info(f"Penalaan hyperparameter selesai. Model: {tuned_model_name}")

    # 4d. Finalisasi — Latih ulang pada keseluruhan data train (train + validation fold)
    logger.info("Memfinalisasi model (refit pada keseluruhan dataset pelatihan)...")
    best_model = finalize_model(tuned_model)
    final_model_name = type(best_model).__name__
    logger.info(f"PyCaret AutoML CASH selesai. Model final: {final_model_name}")

    # ──────────────────────────────────────────────────────────────────────
    # STEP 5: Prediksi Probabilitas pada Holdout Test Set (20%)
    # ──────────────────────────────────────────────────────────────────────
    y_test_probs = best_model.predict_proba(X_test)[:, 1]

    # ──────────────────────────────────────────────────────────────────────
    # STEP 6: Optimasi Decision Threshold Berdasarkan Cost Matrix Asimetris
    # ──────────────────────────────────────────────────────────────────────
    opt_threshold, min_cost = cost_matrix.optimize_threshold(
        y_test.values, y_test_probs
    )
    logger.info(f"Optimal Decision Threshold (Min Cost): τ*={opt_threshold:.4f} "
                f"(Total Expected Cost: {min_cost:.2f})")

    # ──────────────────────────────────────────────────────────────────────
    # STEP 7: Evaluasi Performa Komprehensif (Statistik + Bisnis P2TL)
    # ──────────────────────────────────────────────────────────────────────
    metrics_default = calculate_metrics(y_test.values, y_test_probs, threshold=0.5)
    metrics_optimized = calculate_metrics(y_test.values, y_test_probs, threshold=opt_threshold)

    logger.info(
        f"Metrik (Threshold Default 0.5): "
        f"AUC={metrics_default['auc_roc']}, "
        f"F1={metrics_default['f1_score']}, "
        f"Recall={metrics_default['recall']}, "
        f"Hit Rate={metrics_default['hit_rate']}"
    )
    logger.info(
        f"Metrik (Cost-Optimized τ*={opt_threshold:.2f}): "
        f"AUC={metrics_optimized['auc_roc']}, "
        f"F1={metrics_optimized['f1_score']}, "
        f"Recall={metrics_optimized['recall']}, "
        f"Hit Rate={metrics_optimized['hit_rate']}, "
        f"Fold Improvement={metrics_optimized['fold_improvement']}x"
    )

    # ──────────────────────────────────────────────────────────────────────
    # STEP 8: Simpan Artefak Model (.pkl) — Kompatibel dengan predict.py & API
    # ──────────────────────────────────────────────────────────────────────
    os.makedirs(os.path.dirname(output_model_path) or ".", exist_ok=True)

    model_version = f"ntl_v{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    artifact = {
        "model": best_model,
        "model_version": model_version,
        "optimal_threshold": opt_threshold,
        "feature_names": list(X.columns),
        "cost_matrix": {
            "c_fn": cost_fn,
            "c_fp": cost_fp
        }
    }

    with open(output_model_path, "wb") as f:
        pickle.dump(artifact, f)
    logger.info(f"Model artefak (.pkl) berhasil disimpan ke: {output_model_path}")

    # Simpan juga via PyCaret save_model (format PyCaret native)
    pycaret_model_path = output_model_path.replace(".pkl", "_pycaret")
    try:
        save_model(best_model, pycaret_model_path)
        logger.info(f"Model PyCaret native berhasil disimpan ke: {pycaret_model_path}")
    except Exception as e:
        logger.warning(f"PyCaret save_model gagal (non-critical): {e}")

    # ──────────────────────────────────────────────────────────────────────
    # STEP 9: Simpan Metadata Registri Model (.json)
    # ──────────────────────────────────────────────────────────────────────
    algo_mode = "tree_based_8" if tree_only else "full_automl_14"
    metadata = {
        "model_version": model_version,
        "algorithm": final_model_name,
        "algorithm_mode": algo_mode,
        "created_at": datetime.now().isoformat(),
        "optimal_threshold": opt_threshold,
        "metrics_cost_optimized": metrics_optimized,
        "metrics_default": metrics_default,
        "features_count": len(X.columns),
        "feature_names": list(X.columns),
        "training_samples": len(X_train),
        "test_samples": len(X_test),
        "cost_matrix": {"c_fn": cost_fn, "c_fp": cost_fp},
        "file_path": output_model_path
    }
    os.makedirs(os.path.dirname(output_meta_path) or ".", exist_ok=True)
    roc_path = os.path.join(os.path.dirname(output_model_path), "roc_curve_data.json")
    export_roc_curve_data(y_test.values, y_test_probs, output_json_path=roc_path)
    with open(output_meta_path, "w") as f:
        json.dump(metadata, f, indent=4, default=str)
    logger.info(f"Metadata model berhasil dicatat ke: {output_meta_path}")

    logger.info("==========================================================")
    logger.info("       FASE 2: TRAINING MODEL SELESAI DENGAN SUKSES       ")
    logger.info("==========================================================")
    return metadata


# ══════════════════════════════════════════════════════════════════════════════
# TAHAP 9: DISTRIBUTED BATCH SCORING VIA PYSPARK mapInPandas
# ══════════════════════════════════════════════════════════════════════════════

def distributed_batch_scoring(
    input_path: str,
    model_pkl_path: str = "models_registry/best_ntl_model.pkl",
    output_path: str = "data/batch_scoring_results.parquet",
    spark_master: str = "local[*]",
    batch_size: int = 10000
) -> str:
    """
    Melakukan scoring/inferensi terdistribusi pada jutaan baris data penuh
    menggunakan PySpark mapInPandas, TANPA menarik seluruh data ke driver memory.

    Strategi:
    - Model .pkl diserialisasi sebagai broadcast variable ke seluruh executor.
    - Setiap partisi PySpark diproses secara independen dalam micro-batch Pandas.
    - Hasil scoring (probability, predicted_class, risk_level) ditulis langsung
      ke Parquet terdistribusi.

    Args:
        input_path: Path ke dataset penuh (CSV/Parquet).
        model_pkl_path: Path ke file artefak model .pkl.
        output_path: Path output file Parquet hasil scoring.
        spark_master: Spark master URL.
        batch_size: Ukuran partisi per micro-batch.

    Returns:
        Path ke file output Parquet hasil batch scoring.

    Panduan Penggunaan:
        >>> distributed_batch_scoring(
        ...     input_path="data/processed_data.csv",
        ...     model_pkl_path="models_registry/best_ntl_model.pkl",
        ...     output_path="data/batch_scored_full.parquet",
        ...     spark_master="local[*]"
        ... )
    """
    from pyspark.sql import SparkSession
    from pyspark.sql import functions as F
    from pyspark.sql.types import (
        StructType, StructField, StringType, DoubleType, IntegerType
    )

    logger.info("==========================================================")
    logger.info("    DISTRIBUTED BATCH SCORING VIA PYSPARK mapInPandas     ")
    logger.info("==========================================================")

    # ─── Baca model artifact ───
    with open(model_pkl_path, "rb") as f:
        artifact = pickle.load(f)
    model = artifact["model"]
    optimal_threshold = artifact["optimal_threshold"]
    feature_names = artifact["feature_names"]
    cost_matrix_params = artifact.get("cost_matrix", {"c_fn": 10.0, "c_fp": 1.0})

    logger.info(f"Model dimuat: {type(model).__name__}, "
                f"threshold={optimal_threshold:.4f}, fitur={len(feature_names)}")

    # ─── Serialisasi model ke bytes untuk broadcast ───
    model_bytes = pickle.dumps(artifact)

    # ─── Inisialisasi PySpark ───
    spark = SparkSession.builder \
        .appName("NTL-BatchScoring") \
        .master(spark_master) \
        .config("spark.driver.memory", "4g") \
        .getOrCreate()

    # Broadcast model ke seluruh executor
    broadcast_model = spark.sparkContext.broadcast(model_bytes)

    # ─── Baca dataset penuh ───
    if input_path.endswith(".parquet"):
        sdf = spark.read.parquet(input_path)
    else:
        sdf = spark.read.csv(input_path, header=True, inferSchema=True)

    total_rows = sdf.count()
    logger.info(f"Total baris untuk batch scoring: {total_rows:,}")

    # Repartisi untuk paralelisme optimal
    num_partitions = max(1, total_rows // batch_size)
    sdf = sdf.repartition(num_partitions)

    # ─── Definisikan schema output ───
    # Pertahankan semua kolom asli + tambahkan kolom scoring
    output_schema = StructType(
        [StructField(c, sdf.schema[c].dataType, True) for c in sdf.columns] +
        [
            StructField("probability_score", DoubleType(), True),
            StructField("predicted_class", IntegerType(), True),
            StructField("risk_level", StringType(), True),
            StructField("expected_cost", DoubleType(), True),
        ]
    )

    # ─── Fungsi scoring per partisi (mapInPandas) ───
    def score_partition(iterator):
        """
        Fungsi yang dieksekusi pada setiap executor PySpark.
        Memuat model dari broadcast variable, melakukan inferensi pada micro-batch Pandas.
        """
        import pickle as _pickle

        # Deserialize model dari broadcast
        _artifact = _pickle.loads(broadcast_model.value)
        _model = _artifact["model"]
        _threshold = _artifact["optimal_threshold"]
        _features = _artifact["feature_names"]
        _c_fn = _artifact.get("cost_matrix", {}).get("c_fn", 10.0)
        _c_fp = _artifact.get("cost_matrix", {}).get("c_fp", 1.0)

        for pdf in iterator:
            if pdf.empty:
                continue

            # Selaraskan fitur
            X_batch = pdf.copy()
            for col in _features:
                if col not in X_batch.columns:
                    X_batch[col] = 0

            try:
                X_aligned = X_batch[_features].apply(
                    pd.to_numeric, errors="coerce"
                ).fillna(0)

                probs = _model.predict_proba(X_aligned)[:, 1]
                preds = (probs >= _threshold).astype(int)

                # Klasifikasi risiko
                risk_levels = np.where(
                    probs >= 0.75, "Kritis",
                    np.where(probs >= 0.50, "Tinggi",
                             np.where(probs >= 0.25, "Sedang", "Rendah"))
                )

                # Expected cost
                expected_costs = np.where(
                    preds == 0, probs * _c_fn, (1.0 - probs) * _c_fp
                )

                pdf["probability_score"] = probs
                pdf["predicted_class"] = preds
                pdf["risk_level"] = risk_levels
                pdf["expected_cost"] = expected_costs

            except Exception as e:
                # Fallback: jika error, isi dengan default
                pdf["probability_score"] = 0.0
                pdf["predicted_class"] = 0
                pdf["risk_level"] = "Unknown"
                pdf["expected_cost"] = 0.0

            yield pdf

    # ─── Eksekusi mapInPandas ───
    logger.info("Menjalankan scoring terdistribusi via mapInPandas...")
    scored_sdf = sdf.mapInPandas(score_partition, schema=output_schema)

    # ─── Tulis hasil ke Parquet ───
    scored_sdf.write.mode("overwrite").parquet(output_path)
    logger.info(f"Batch scoring selesai. Hasil tersimpan di: {output_path}")

    spark.stop()
    logger.info("PySpark session berhasil dihentikan.")
    return output_path


# ══════════════════════════════════════════════════════════════════════════════
# CLI ENTRY POINT
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Jalankan Pelatihan AutoML NTL (PySpark + PyCaret Engine)"
    )

    # ─── Argumen utama ───
    parser.add_argument(
        "--data", type=str, default="data/processed_data.csv",
        help="Path dataset hasil transformasi ETL"
    )
    parser.add_argument(
        "--output_model", type=str, default="models_registry/best_ntl_model.pkl",
        help="Path file model .pkl output"
    )
    parser.add_argument(
        "--output_meta", type=str, default="models_registry/model_metadata.json",
        help="Path metadata .json output"
    )

    # ─── Parameter Cost Matrix ───
    parser.add_argument(
        "--cost_fn", type=float, default=10.0,
        help="Bobot penalti False Negative (default=10.0)"
    )
    parser.add_argument(
        "--cost_fp", type=float, default=1.0,
        help="Bobot penalti False Positive (default=1.0)"
    )

    # ─── Kontrol Sampling ───
    parser.add_argument(
        "--sample", type=int, default=None,
        help="Batasan jumlah sampel untuk eksperimentasi"
    )

    # ─── Mode AutoML ───
    parser.add_argument(
        "--tree_only", action="store_true",
        help="Hanya gunakan 8 algoritma Tree-Based (§1.3 Batasan Masalah)"
    )

    # ─── Mode PySpark ───
    parser.add_argument(
        "--use_spark", action="store_true",
        help="Gunakan PySpark sampleBy() untuk stratified sampling Big Data"
    )
    parser.add_argument(
        "--spark_master", type=str, default="local[*]",
        help="Spark master URL (default: local[*])"
    )

    # ─── Batch Scoring ───
    parser.add_argument(
        "--batch_score", action="store_true",
        help="Jalankan distributed batch scoring setelah training"
    )
    parser.add_argument(
        "--batch_input", type=str, default=None,
        help="Path dataset penuh untuk batch scoring (jika berbeda dari --data)"
    )
    parser.add_argument(
        "--batch_output", type=str, default="data/batch_scoring_results.parquet",
        help="Path output Parquet hasil batch scoring"
    )

    args = parser.parse_args()

    # ─── Eksekusi Training Pipeline ───
    metadata = train_pipeline(
        data_path=args.data,
        output_model_path=args.output_model,
        output_meta_path=args.output_meta,
        cost_fn=args.cost_fn,
        cost_fp=args.cost_fp,
        sample_size=args.sample,
        tree_only=args.tree_only,
        use_spark_sampling=args.use_spark,
        spark_master=args.spark_master
    )

    # ─── Eksekusi Batch Scoring (opsional) ───
    if args.batch_score:
        batch_input = args.batch_input or args.data
        distributed_batch_scoring(
            input_path=batch_input,
            model_pkl_path=args.output_model,
            output_path=args.batch_output,
            spark_master=args.spark_master
        )
