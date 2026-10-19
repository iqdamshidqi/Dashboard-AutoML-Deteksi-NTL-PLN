# Platform Deteksi Non-Technical Losses (NTL) Berbasis MLOps
### PT PLN (Persero) Unit Induk Distribusi Jawa Barat

Sistem terintegrasi untuk mendeteksi anomali pencurian tenaga listrik (*Non-Technical Losses* / NTL) dan mengoptimasi penugasan tim Penertiban Pemakaian Tenaga Listrik (P2TL) berbasis arsitektur **MLOps Mandiri (Closed-Loop Autonomous Architecture)**.

---

## 🏛️ Arsitektur Sistem & Alur 4 Fase

```
[ Dataset PLN UID Jabar ]
           │
           ▼
┌────────────────────────────────────────────────────────┐
│ Fase 1: ETL Pipeline (Extract, Transform, Load)        │
│  - Label Encoding Target (0 = Normal, 1 = Temuan)     │
│  - Ordinal Encoding (DAYA) & One-Hot Encoding          │
│  - Median & Mode Missing Value Imputation              │
│  - Interquartile Range (IQR) Capping / Winsorization   │
│  - Z-Score Standardization (Mean=0, Std=1)             │
└──────────────────────────┬─────────────────────────────┘
                           │
                           ▼
┌────────────────────────────────────────────────────────┐
│ Fase 2: Training & Optimasi AutoML (PyCaret)           │
│  - Stratified 80:20 Train-Test Split                   │
│  - Asymmetric Cost Matrix (C_FN >> C_FP)               │
│  - Bayesian TPE Hyperparameter Tuning (Optuna)         │
│  - Stratified 10-Fold Cross-Validation                 │
│  - Evaluasi Hit Rate & Fold Improvement PLN            │
│  - Serialisasi Artefak Model (.pkl)                    │
└──────────────────────────┬─────────────────────────────┘
                           │
                           ▼
┌────────────────────────────────────────────────────────┐
│ Fase 3: Deployment & Serving (FastAPI & Kafka)         │
│  - In-Memory ASGI Real-Time Inference (Sub-detik)      │
│  - Validasi Kontrak Data Pydantic                      │
│  - Streaming Asinkron Event ke Apache Kafka            │
│  - Worker Bulk Insert ke PostgreSQL Data Warehouse     │
│  - Web Dashboard Interaktif (Next.js / TypeScript)     │
│  - Form Feedback Loop Hasil Inspeksi Lapangan          │
└──────────────────────────▲─────────────────────────────┘
                           │
                           ▼
┌────────────────────────────────────────────────────────┐
│ Fase 4: Orkestrasi & Otomasi MLOps (Apache Airflow)    │
│  - DAG Harian: ETL Harian & Uji Drift (KS-Test & PSI)  │
│  - DAG Retraining: 3-Bulanan / Pemicuan Otomatis Drift │
│  - Mekanisme Hot-Swapping Model (Zero-Downtime Reload) │
└────────────────────────────────────────────────────────┘
```

---

## 📂 Struktur Direktori Repositori

```text
.
├── dataset-automl-final-170525.csv    # Dataset historis operasional PLN (4,7 juta baris)
├── requirements.txt                   # Dependensi pustaka Python
├── docker-compose.yml                 # Orkestrasi multi-kontainer Docker
├── Dockerfile.api                     # Kontainerisasi server FastAPI
├── Dockerfile.consumer                # Kontainerisasi worker Kafka bulk-insert
├── Dockerfile.dashboard               # Kontainerisasi antarmuka Next.js
│
├── scripts/
│   └── database/
│       └── init_schema.sql            # Skema DDL PostgreSQL (dimensi, fakta, log, registry)
│
├── src/
│   ├── etl/
│   │   ├── extract.py                 # Ekstraktor CSV/Database dengan mode chunking
│   │   ├── transform.py               # Preprocessor NTL (imputasi, IQR, scaling, encoding)
│   │   ├── load.py                    # Loader ke PostgreSQL & penyimpanan file lokal
│   │   └── run_etl.py                 # Runner mandiri Fase ETL
│   ├── models/
│   │   ├── cost_matrix.py             # Formulasi asimetris finansial & optimasi threshold
│   │   ├── evaluate_metrics.py        # Metrik teknis & operasional (Hit Rate, Fold Imp.)
│   │   ├── train_automl.py            # Pipeline AutoML (CASH, TPE Bayesian, Stratified CV)
│   │   └── predict.py                 # Engine inferensi model .pkl
│   ├── monitoring/
│   │   └── drift_detector.py          # Uji Kolmogorov-Smirnov, PSI, dan Real Concept Drift
│   ├── api/
│   │   ├── main.py                    # Server FastAPI (Inference, Feedback, Hot-Swapping)
│   │   ├── schemas.py                 # Kontrak data Pydantic
│   │   └── kafka_producer.py          # Producer streaming event Kafka
│   └── streaming/
│       └── consumer.py                # Worker penyerapan Kafka & bulk-insert PostgreSQL
│
├── airflow/
│   └── dags/
│       ├── dag_daily_etl_monitoring.py # DAG Harian: ETL & Uji Drift kuantitatif
│       └── dag_retraining_hot_swap.py  # DAG Retraining 3-bulan & Hot-Swapping FastAPI
│
├── dashboard/                         # Aplikasi Web Dasbor Next.js / TypeScript
│   ├── package.json
│   ├── tsconfig.json
│   ├── tailwind.config.js
│   └── src/
│       ├── services/api.ts            # Client HTTP API ke FastAPI
│       ├── components/
│       │   ├── KPICards.tsx           # Kartu indikator kinerja operasional P2TL
│       │   ├── TargetOperationTable.tsx# Tabel prioritas TO Top-k berisiko tertinggi
│       │   ├── GeospatialMap.tsx      # Peta GIS klaster anomali & gardu unbalance Jabar
│       │   ├── DriftMonitoringChart.tsx# Visualisasi kurva drift & tombol hot-swap
│       │   └── FeedbackLoopModal.tsx  # Modal penginputan Berita Acara (BA) lapangan
│       └── pages/index.tsx            # Halaman dasbor analitik utama
│
├── models_registry/                   # Repositori penyimpanan artefak .pkl & metadata JSON
└── tests/                             # Rangkaian pengujian unit otomatis
    ├── test_cost_matrix.py
    ├── test_drift.py
    ├── test_etl_logic.py
    └── test_api_contracts.py
```

---

## 📊 Definisi Variabel Operasional

| Variabel | Jenis | Peran | Deskripsi Operasional |
| :--- | :--- | :--- | :--- |
| **`hasil` (HASIL_PERIKSA)** | Kategorikal Biner | **Variabel Target** | Label verifikasi lapangan: `0` (Normal) dan `1` (Temuan Pelanggaran P2TL). |
| **`tarif`** | Kategorikal Nominal | Prediktor | Golongan peruntukan listrik (Rumah Tangga, Bisnis, Industri, Sosial, Pemerintah, Multiguna). |
| **`daya`** | Kategorikal Ordinal | Prediktor | Level tegangan & fasa: TR (1), TR-3L (2), TR-3TL (3), TM (4), TT (5). |
| **`jenis_layanan`** | Kategorikal Nominal | Prediktor | Mekanisme pembayaran energi: Prabayar atau Pascabayar. |
| **`dlpd`** | Kategorikal Nominal | Prediktor | Kategori anomali transaksi, meter error, jam nyala abnormal, atau manipulasi kWh. |
| **`susut_penyulang`**| Numerik Kontinu | Prediktor | Rasio kehilangan energi pada jaringan penyulang distribusi. |
| **`status_unbalance_gardu`**| Kategorikal Nominal | Prediktor | Status keseimbangan beban fasa transformator (Normal vs Unbalance). |
| **`status_beban_gardu`** | Kategorikal Nominal | Prediktor | Tingkat pembebanan gardu (Underload, Normal, Overload, Overblast). |
| **`tfr` (Fraud Rate)** | Numerik Kontinu | Prediktor | Tingkat kejadian pelanggaran historis pada level transformator distribusi. |
| **`kondisi_wilayah`** | Kategorikal Nominal | Prediktor | Topografi wilayah pelanggan (Dataran Rendah, Dataran Tinggi, Pantai). |
| **`pr` (Poverty Rate)** | Numerik Kontinu | Prediktor | Persentase kemiskinan regional untuk menangkap pengaruh sosio-ekonomi. |

---

## 🚀 Panduan Menjalankan Sistem

### Opsi 1: Menjalankan Seluruh Sistem via Docker Compose (Rekomendasi)

Cukup jalankan satu perintah berikut di root folder proyek:

```bash
docker-compose up --build
```

Layanan yang otomatis aktif:
*   **Web Dashboard UI**: [http://localhost:3000](http://localhost:3000)
*   **FastAPI REST Engine & Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)
*   **Apache Airflow Web UI**: [http://localhost:8080](http://localhost:8080) (User: `admin`, Pass: `admin`)
*   **PostgreSQL Data Warehouse**: `localhost:5432`
*   **Apache Kafka Broker**: `localhost:9092`

---

### Opsi 2: Eksekusi Mandiri Tiap Fase (Lokal)

#### 1. Jalankan Fase 1: ETL Pipeline
```bash
python3 src/etl/run_etl.py --input dataset-automl-final-170525.csv --output data/processed_data.csv --sample 50000
```

#### 2. Jalankan Fase 2: Training AutoML Cost-Sensitive
```bash
python3 src/models/train_automl.py --data data/processed_data.csv --cost_fn 10.0 --cost_fp 1.0
```

#### 3. Jalankan Pengujian Unit Otomatis (100% Pass)
```bash
python3 -m unittest discover tests
```

#### 4. Jalankan FastAPI Server
```bash
uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload
```

#### 5. Jalankan Web Dashboard
```bash
cd dashboard
npm install
npm run dev
```
Buka browser di `http://localhost:3000`.

---

## 🔄 Siklus MLOps & Mekanisme Hot-Swapping

1.  **Deteksi Drift Kuantitatif**:
    *   **Data Drift (Covariate Shift)**: Uji Dua Sampel Kolmogorov-Smirnov ($p < 0.05$) dan Population Stability Index ($\text{PSI} \ge 0.25$).
    *   **Real Concept Drift**: Penurunan metrik Recall atau F1-Score sebesar $\ge 10\%$ terhadap feedback lapangan.
2.  **Retraining Otomatis**:
    *   Airflow memicu pelatihan ulang setiap 3 bulan atau saat drift terdeteksi. Data feedback lapangan baru digabungkan secara dinamis ke pipeline AutoML PyCaret.
3.  **Hot-Swapping Model (Zero-Downtime)**:
    *   Airflow memanggil endpoint `POST /model/reload` pada server FastAPI.
    *   Objek model `.pkl` baru dimuat langsung ke RAM aplikasi tanpa perlu me-restart server atau menghentikan layanan pada dashboard pengguna.

---

## 👨‍💻 Hak Cipta & Kepemilikan
*   **Peneliti**: Iqdam Shidqi Ali
*   **Institusi**: Tugas Akhir Program Studi Teknik / Ilmu Komputer
*   **Mitra Objek Penelitian**: PT PLN (Persero) Unit Induk Distribusi Jawa Barat
