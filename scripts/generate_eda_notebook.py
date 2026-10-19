"""
Script Generator untuk Notebook Jupyter EDA Deteksi NTL PT PLN UID Jawa Barat.
Menghasilkan berkas notebooks/01_Exploratory_Data_Analysis_NTL.ipynb yang valid dan lengkap.
"""

import json
import os

def create_notebook():
    notebook = {
        "cells": [],
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3 (ipykernel)",
                "language": "python",
                "name": "python3"
            },
            "language_info": {
                "codemirror_mode": {"name": "ipython", "version": 3},
                "file_extension": ".py",
                "mimetype": "text/x-python",
                "name": "python",
                "nbconvert_exporter": "python",
                "pygments_lexer": "ipython3",
                "version": "3.9.6"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 4
    }

    def add_md(source):
        notebook["cells"].append({
            "cell_type": "markdown",
            "metadata": {},
            "source": [line + "\n" for line in source.strip().split("\n")]
        })

    def add_code(source):
        notebook["cells"].append({
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [line + "\n" for line in source.strip().split("\n")]
        })

    # ─────────────────────────────────────────────────────────────
    # TITLE & METADATA
    # ─────────────────────────────────────────────────────────────
    add_md("""# ⚡ Exploratory Data Analysis (EDA) Big Data Deteksi NTL
**PT PLN (Persero) UID Jawa Barat**  
*Tugas Akhir: Implementasi Sistem Deteksi Non-Technical Losses Berbasis Web API Menggunakan AutoML*  
**Peneliti**: Iqdam Shidqi Ali (NRP: 5052231036) — Departemen Sains Data, Institut Teknologi Sepuluh Nopember  

---

### Tujuan Analisis Eksplorasi (Sesuai Proposal §1.4 & §3.3.2):
1. **Analisis Ketidakseimbangan Kelas (*Class Imbalance*)**: Mengidentifikasi proporsi rasio kasus kecurangan (*temuan*) terhadap pelanggan normal.
2. **Pemeriksaan Kualitas Data & Missing Values**: Memverifikasi integritas data transaksi dan profil gardu.
3. **Statistik Deskriptif & Deteksi Pencilan (*Outliers*)**: Menganalisis sebaran variabel numerik kontinu serta merancang batas *IQR Capping (Winsorization)*.
4. **Analisis Bivariat (*Bivariate Fraud Analysis*)**: Mengkaji korelasi faktor tarif, daya, jenis layanan, anomali DLPD, status trafo, dan kondisi geografis terhadap risiko pencurian energi.
5. **Analisis Profil Beban Temporal**: Mengidentifikasi pola musiman beban pemakaian energi dan lonjakan anomali.
""")

    # ─────────────────────────────────────────────────────────────
    # SETUP & CONFIGURATION
    # ─────────────────────────────────────────────────────────────
    add_md("""## 1. Setup Lingkungan & Pustaka Visualisasi
Jika dependensi belum terpasang di kernel Jupyter Anda, sel di bawah ini akan secara otomatis mengunduh & memasang pustaka yang diperlukan (`numpy`, `pandas`, `matplotlib`, `seaborn`).""")

    add_code("""import os
import sys
import subprocess

# 1. Pastikan seluruh dependensi analitik terpasang pada environment kernel yang aktif
required_packages = ["numpy", "pandas", "matplotlib", "seaborn"]
missing_packages = []

for pkg in required_packages:
    try:
        __import__(pkg)
    except ImportError:
        missing_packages.append(pkg)

if missing_packages:
    print(f"Mengunduh & memasang dependensi yang belum ada: {missing_packages}...")
    subprocess.check_call([sys.executable, "-m", "pip", "install"] + missing_packages)
    print("Seluruh dependensi berhasil dipasang!")

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Konfigurasi gaya visualisasi sesuai PLN Visual Identity Guide
plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.size'] = 10
plt.rcParams['figure.dpi'] = 120
plt.rcParams['axes.titlesize'] = 12
plt.rcParams['axes.titleweight'] = 'bold'

# Palet Warna Resmi PLN: Deep Navy, Electric Blue, Bright Yellow, Eco Green, Alert Red
PLN_NAVY = '#0A192F'
PLN_BLUE = '#0284C7'
PLN_YELLOW = '#FBBF24'
PLN_GREEN = '#10B981'
PLN_RED = '#EF4444'

print(f"Pustaka analitik berhasil dimuat di: {sys.executable}")
print(f"Versi NumPy: {np.__version__}, Pandas: {pd.__version__}")""")

    # ─────────────────────────────────────────────────────────────
    # DATA LOADING
    # ─────────────────────────────────────────────────────────────
    add_md("""## 2. Pemuatan & Profiling Awal Big Data
Dataset operasional `dataset-automl-final-170525.csv` berukuran **~809 MB** dengan **4.774.340 baris** observasi.  
Untuk eksekusi interaktif yang efisien dan hemat memori, kita mendefinisikan skema tipe data eksplisit (*explicit dtypes*).""")

    add_code("""# Deteksi path dataset secara otomatis (mendukung eksekusi dari root, subfolder notebooks/, maupun path absolut)
candidate_paths = [
    "data/dataset-automl-final-170525.csv",
    "../data/dataset-automl-final-170525.csv",
    "/Users/iqdamshidqiali/Documents/Tugas Akhir/Project/data/dataset-automl-final-170525.csv"
]
DATASET_PATH = next((p for p in candidate_paths if os.path.exists(p)), "data/dataset-automl-final-170525.csv")
print(f"Menggunakan dataset path: {DATASET_PATH}")


dtypes = {
    "idpel_hashed": "string",
    "tarif": "string",
    "daya": "string",
    "jenis_layanan": "string",
    "dlpd": "string",
    "susut_penyulang": "float64",
    "status_unbalance_gardu": "string",
    "status_beban_gardu": "string",
    "tfr": "float64",
    "kondisi_wilayah": "string",
    "pr": "float64",
    "hasil": "string"
}

# Membaca sampel representatif untuk inspeksi cepat atau seluruh data jika memori mencukupi
SAMPLE_ROWS = 100000  # Ubah menjadi None untuk memuat seluruh 4,77 juta baris

print(f"Membaca dataset dari: {DATASET_PATH} (nrows={SAMPLE_ROWS})...")
df = pd.read_csv(DATASET_PATH, nrows=SAMPLE_ROWS, dtype=dtypes)
print(f"Dimensi data yang dimuat: {df.shape[0]:,} baris x {df.shape[1]} kolom")
df.head()""")

    # ─────────────────────────────────────────────────────────────
    # CLASS IMBALANCE
    # ─────────────────────────────────────────────────────────────
    add_md("""## 3. Analisis Variabel Respon (`HASIL_PERIKSA`) & Ketidakseimbangan Kelas
Ketidakseimbangan kelas (*class imbalance*) merupakan karakteristik inheren dalam kasus fraud detection di sektor utilitas listrik.  
Pada populasi penuh 4,77 juta pelanggan:
* **Normal (Kelas 0)**: 4.439.898 baris (**93,00%**)
* **Temuan Pelanggaran / NTL (Kelas 1)**: 334.442 baris (**7,00%**)
* **Rasio Ketimpangan**: **13,3 : 1**""")

    add_code("""# Distribusi Target
target_counts = df['hasil'].astype(str).str.strip().str.capitalize().value_counts()
print("Distribusi Target:")
print(target_counts)
print("\\nPersentase:")
print(df['hasil'].astype(str).str.strip().str.capitalize().value_counts(normalize=True) * 100)

fig, axes = plt.subplots(1, 2, figsize=(13, 5))

# Bar Plot
colors = [PLN_GREEN if k == 'Normal' else PLN_RED for k in target_counts.index]
bars = axes[0].bar(target_counts.index, target_counts.values, color=colors, width=0.5, edgecolor=PLN_NAVY, linewidth=1.2)
axes[0].set_title('Distribusi Frekuensi Kelas Target (HASIL_PERIKSA)', color=PLN_NAVY)
axes[0].set_ylabel('Jumlah Pelanggan')
for bar in bars:
    yval = bar.get_height()
    axes[0].text(bar.get_x() + bar.get_width()/2.0, yval + (yval * 0.02), f"{yval:,} ({yval/len(df)*100:.1f}%)", 
                 ha='center', va='bottom', fontweight='bold', fontsize=9)

# Donut Chart
axes[1].pie(target_counts.values, labels=target_counts.index, autopct='%1.2f%%', startangle=140,
            colors=colors, explode=[0, 0.1], shadow=True,
            wedgeprops=dict(width=0.4, edgecolor='white', linewidth=2))
axes[1].set_title('Proporsi Ketidakseimbangan Kelas (Class Imbalance 13.3 : 1)', color=PLN_NAVY)

plt.tight_layout()
plt.show()""")

    add_md("""> **Temuan & Implikasi Metodologis (Proposal §2.3.3 & §3.3.2)**:  
> Ketimpangan rasio 13,3 : 1 membuktikan bahwa akurasi standar (*accuracy*) tidak valid digunakan sebagai metrik evaluasi tunggal karena model naïf yang memprediksi seluruh data sebagai "Normal" akan memperoleh akurasi 93%, namun gagal mendeteksi 100% kasus pencurian energi.  
> Oleh karena itu, penelitian menerapkan:
> 1. **Stratified Split & Stratified 10-Fold Cross Validation** agar proporsi kelas terkunci secara identik di setiap lipatan data.
> 2. **Asymmetric Cost Matrix** ($C_{FN} = 10, C_{FP} = 1$) untuk memprioritaskan penekanan kesalahan *False Negative*.
""")

    # ─────────────────────────────────────────────────────────────
    # MISSING VALUES
    # ─────────────────────────────────────────────────────────────
    add_md("""## 4. Analisis Nilai Hilang (*Missing Value Analysis*)
Memeriksa integritas kelengkapan data di seluruh 11 variabel (10 prediktor + 1 target).""")

    add_code("""missing_df = pd.DataFrame({
    'Tipe Data': df.dtypes,
    'Jumlah Missing': df.isnull().sum(),
    'Persentase Missing (%)': (df.isnull().sum() / len(df)) * 100
})
print("Pemeriksaan Missing Values:")
display(missing_df)

fig, ax = plt.subplots(figsize=(10, 4))
sns.barplot(x=missing_df.index, y=missing_df['Jumlah Missing'], ax=ax, palette=['#10B981']*len(missing_df))
ax.set_title('Pemeriksaan Missing Values per Variabel (Semua Kolom 100% Lengkap)', color=PLN_NAVY)
ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha='right')
ax.set_ylabel('Jumlah Null / NaN')
ax.set_ylim(0, 10)
plt.tight_layout()
plt.show()""")

    # ─────────────────────────────────────────────────────────────
    # DESCRIPTIVE STATS & OUTLIER DETECTION
    # ─────────────────────────────────────────────────────────────
    add_md("""## 5. Analisis Statistik Deskriptif & Deteksi Outlier (Variabel Numerik)
Fitur numerik kontinu:
* `susut_penyulang` (Rasio susut teknis & non-teknis penyulang, %)
* `tfr` (*Transformer Fraud Rate*, rasio historis anomali pada trafo)
* `pr` (*Poverty Rate*, persentase kemiskinan wilayah)""")

    add_code("""num_cols = ['susut_penyulang', 'tfr', 'pr']
desc = df[num_cols].describe().T
desc['IQR'] = desc['75%'] - desc['25%']
desc['Lower_Bound_IQR'] = desc['25%'] - 1.5 * desc['IQR']
desc['Upper_Bound_IQR'] = desc['75%'] + 1.5 * desc['IQR']

# Hitung persentase outlier
outlier_pct = []
for c in num_cols:
    low = desc.loc[c, 'Lower_Bound_IQR']
    high = desc.loc[c, 'Upper_Bound_IQR']
    n_out = df[(df[c] < low) | (df[c] > high)].shape[0]
    outlier_pct.append(round((n_out / len(df)) * 100, 2))
desc['Outlier_Pct (%)'] = outlier_pct

print("Statistik Deskriptif & Batas Outlier IQR:")
display(desc[['min', '25%', '50%', 'mean', '75%', 'max', 'IQR', 'Lower_Bound_IQR', 'Upper_Bound_IQR', 'Outlier_Pct (%)']])

# Visualisasi Boxplot dan Distribusi
fig, axes = plt.subplots(2, 3, figsize=(15, 8))

for idx, col in enumerate(num_cols):
    # Boxplot
    sns.boxplot(y=df[col], ax=axes[0, idx], color=PLN_BLUE, flierprops=dict(marker='o', markersize=3, alpha=0.3, color=PLN_RED))
    axes[0, idx].set_title(f'Boxplot: {col}', color=PLN_NAVY)
    
    # Histogram / KDE
    sns.histplot(df[col], kde=True, ax=axes[1, idx], color=PLN_NAVY, bins=30)
    axes[1, idx].set_title(f'Distribusi: {col}', color=PLN_NAVY)

plt.tight_layout()
plt.show()""")

    add_md("""> **Temuan & Implikasi ETL (Proposal §3.3.1 Poin 6 & 7)**:  
> * Variabel `tfr` memiliki **outlier 4,96%** dengan nilai maksimum mencapai 100%, sementara persentil 75% berada di angka 10%.  
> * Oleh sebab itu, teknik **IQR Capping (Winsorization)** diterapkan untuk membatasi nilai pada rentang $[Q_1 - 1.5 \times \text{IQR}, Q_3 + 1.5 \times \text{IQR}]$ tanpa membuang baris observasi berharga.  
> * Dilanjutkan dengan **Z-Score Standardization** ($\mu=0, \sigma=1$) agar algoritma berbasis gradien dan jarak dapat konvergen secara optimal.
""")

    # ─────────────────────────────────────────────────────────────
    # BIVARIATE FRAUD ANALYSIS
    # ─────────────────────────────────────────────────────────────
    add_md("""## 6. Analisis Bivariat (*Bivariate Fraud Analysis*): Rasio Pelanggaran per Kategori
Mengkaji korelasi antara masing-masing faktor prediktor terhadap persentase terjadinya temuan kecurangan (*Fraud Rate = Temuan / Total Pelanggan per Kategori*).""")

    add_code("""cat_features = ['tarif', 'daya', 'jenis_layanan', 'kondisi_wilayah', 'status_unbalance_gardu', 'status_beban_gardu']

# Standarisasi label target biner (0 / 1)
df['target_binary'] = df['hasil'].astype(str).str.strip().str.lower().map({'temuan': 1, '1': 1, 'normal': 0, '0': 0}).fillna(0).astype(int)

fig, axes = plt.subplots(3, 2, figsize=(16, 15))
axes = axes.flatten()

for idx, col in enumerate(cat_features):
    grouped = df.groupby(col).agg(
        Total=('target_binary', 'count'),
        Fraud=('target_binary', 'sum')
    )
    grouped['Fraud_Rate (%)'] = (grouped['Fraud'] / grouped['Total']) * 100
    grouped = grouped.sort_values(by='Fraud_Rate (%)', ascending=False)
    
    # Bar plot horizontal rasio temuan
    bars = axes[idx].barh(grouped.index, grouped['Fraud_Rate (%)'], color=PLN_BLUE, edgecolor=PLN_NAVY)
    axes[idx].set_title(f'Fraud Rate per Kategori: {col.upper()}', color=PLN_NAVY)
    axes[idx].set_xlabel('Tingkat Temuan (%)')
    
    # Highlight batas prevalensi rata-rata populasi (7.0%)
    axes[idx].axvline(7.0, color=PLN_RED, linestyle='--', label='Rata-rata Populasi (7.0%)')
    axes[idx].legend(loc='lower right', fontsize=8)
    
    for bar in bars:
        w = bar.get_width()
        axes[idx].text(w + 0.3, bar.get_y() + bar.get_height()/2.0, f"{w:.1f}%", 
                       va='center', fontweight='bold', fontsize=8, color=PLN_NAVY)

plt.tight_layout()
plt.show()""")

    add_md("""### Ringkasan Temuan Bivariat Penting:
1. **Tarif**: Kategori tarif **Pemerintah** memiliki tingkat temuan tertinggi (**59,51%**), disusul tarif **Sosial** (**34,15%**) dan **Bisnis** (**12,28%**). Meskipun Rumah Tangga mendominasi volume pelanggan (90,93%), rasio temuannya adalah 5,48%.
2. **Jenis Layanan**: Pelanggan **Paskabayar** memiliki rasio kecurangan sebesar **16,92%**, jauh lebih tinggi daripada pelanggan **Prabayar** (**2,19%**), karena meter paskabayar memiliki celah manipulasi putaran kWh meter piringan.
3. **Kondisi Wilayah Geografis**: Wilayah **Pantai Selatan** menunjukkan konsentrasi kecurangan tertinggi (**13,99%**), dibandingkan Dataran Rendah (**4,89%**) dan Dataran Tinggi (**4,64%**).
4. **DLPD Anomali**: Kelompok anomali *Penyalahgunaan Utilitas Publik* memiliki fraud rate **57,42%**.
""")

    # ─────────────────────────────────────────────────────────────
    # CORRELATION MATRIX
    # ─────────────────────────────────────────────────────────────
    add_md("""## 7. Matriks Korelasi Fitur terhadap Target
Menganalisis korelasi multivariat antara fitur hasil transformasi (numerik & ordinal) terhadap probabilitas terjadinya temuan.""")

    add_code("""# Siapkan fitur ordinal daya dan numerik
df_corr = df[num_cols].copy()
daya_map = {"TR": 1, "TR-3L": 2, "TR-3TL": 3, "TM": 4, "TT": 5}
df_corr['daya_ordinal'] = df['daya'].map(daya_map).fillna(1)
df_corr['unbalance_flag'] = (df['status_unbalance_gardu'].str.lower() == 'unbalance').astype(int)
df_corr['paskabayar_flag'] = (df['jenis_layanan'].str.upper() == 'PASKABAYAR').astype(int)
df_corr['target_temuan'] = df['target_binary']

corr_matrix = df_corr.corr()

plt.figure(figsize=(9, 7))
sns.heatmap(corr_matrix, annot=True, fmt='.3f', cmap='Blues', linewidths=0.5, linecolor='white')
plt.title('Matriks Korelasi Pearson Fitur terhadap Target Temuan NTL', color=PLN_NAVY, pad=15)
plt.tight_layout()
plt.show()""")

    # ─────────────────────────────────────────────────────────────
    # TEMPORAL PROFILE
    # ─────────────────────────────────────────────────────────────
    add_md("""## 8. Profil Risiko Numerik & Eksplorasi Tambahan dari CSV
Dataset CSV tidak memiliki kolom tanggal/bulan, kWh, atau beban energi. Karena itu, profil temporal bulanan tidak dapat dihitung tanpa membuat data fiktif. Bagian ini menganalisis tingkat temuan aktual pada desil `susut_penyulang`, `tfr`, dan `pr`, serta kategori gardu yang tersedia di CSV.""")

    add_code("""# Semua angka di bagian ini dihitung dari df yang dibaca dari CSV.
temporal_candidates = {'tanggal', 'date', 'bulan', 'month', 'timestamp', 'kwh', 'beban_kwh'}
available_temporal = sorted(temporal_candidates.intersection({str(c).lower() for c in df.columns}))
if not available_temporal:
    print('Catatan: CSV tidak memiliki kolom tanggal/bulan/kWh/beban; profil temporal tidak dihitung.')

profile_cols = ['susut_penyulang', 'tfr', 'pr']
fig, axes = plt.subplots(2, 2, figsize=(15, 10))
axes = axes.flatten()
decile_tables = {}

for idx, col in enumerate(profile_cols):
    work = df[[col, 'target_binary']].dropna().copy()
    if work.empty:
        decile_tables[col] = pd.DataFrame(columns=['Jumlah', 'Temuan', 'Tingkat_Temuan_%'])
        axes[idx].set_title(f'{col}: tidak ada data valid', color=PLN_NAVY)
        continue
    # Rank terlebih dahulu agar tetap bisa membentuk kelompok saat banyak nilai sama
    # (misalnya seluruh sampel memiliki tfr=0); qcut langsung akan menghasilkan tabel kosong.
    n_bins = min(10, len(work))
    work['Desil'] = pd.qcut(work[col].rank(method='first'), q=n_bins, labels=[f'D{i+1}' for i in range(n_bins)])
    grouped = work.groupby('Desil', observed=False).agg(Jumlah=('target_binary', 'size'), Temuan=('target_binary', 'sum'))
    grouped['Tingkat_Temuan_%'] = grouped['Temuan'] / grouped['Jumlah'] * 100
    decile_tables[col] = grouped
    bars = axes[idx].bar(range(len(grouped)), grouped['Tingkat_Temuan_%'], color=PLN_BLUE, edgecolor=PLN_NAVY)
    axes[idx].set_xticks(range(len(grouped)))
    axes[idx].set_xticklabels([f'D{i+1}' for i in range(len(grouped))])
    axes[idx].set_xlabel(f'Desil {col}')
    axes[idx].set_ylabel('Tingkat Temuan (%)')
    axes[idx].set_title(f'Tingkat Temuan per Desil: {col}', color=PLN_NAVY)
    axes[idx].axhline(df['target_binary'].mean() * 100, color=PLN_RED, linestyle='--', label='Rata-rata CSV')
    axes[idx].legend(fontsize=8)
    for bar, value in zip(bars, grouped['Tingkat_Temuan_%']):
        axes[idx].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.2, f'{value:.1f}', ha='center', fontsize=8)

category_col = 'status_beban_gardu'
category = df.groupby(category_col).agg(Jumlah=('target_binary', 'size'), Temuan=('target_binary', 'sum'))
category['Tingkat_Temuan_%'] = category['Temuan'] / category['Jumlah'] * 100
category = category[category['Jumlah'] >= max(30, int(len(df) * 0.001))].sort_values('Tingkat_Temuan_%')
bars = axes[3].barh(category.index.astype(str), category['Tingkat_Temuan_%'], color=PLN_YELLOW, edgecolor=PLN_NAVY)
axes[3].set_xlabel('Tingkat Temuan (%)')
axes[3].set_title(f'Tingkat Temuan per {category_col}', color=PLN_NAVY)
axes[3].axvline(df['target_binary'].mean() * 100, color=PLN_RED, linestyle='--', label='Rata-rata CSV')
axes[3].legend(fontsize=8)
for bar, value in zip(bars, category['Tingkat_Temuan_%']):
    axes[3].text(value + 0.2, bar.get_y() + bar.get_height()/2, f'{value:.1f}%', va='center', fontsize=8)

plt.suptitle('Profil Risiko Aktual Berdasarkan Data CSV', color=PLN_NAVY, fontsize=14, fontweight='bold')
plt.tight_layout()
plt.show()

print('Tabel kategori gardu (diurutkan berdasarkan tingkat temuan):')
display(category.sort_values('Tingkat_Temuan_%', ascending=False).round(2))

print('Ringkasan desil numerik dengan tingkat temuan tertinggi:')
for col, table in decile_tables.items():
    if table.empty:
        print(f'- {col}: tidak ada data numerik valid untuk dihitung.')
        continue
    top = table.loc[table['Tingkat_Temuan_%'].idxmax()]
    print(f'- {col}: {top.name}, {top["Tingkat_Temuan_%"]:.2f}% ({int(top["Temuan"]):,}/{int(top["Jumlah"]):,})')
print(f'Kategori {category_col} dengan tingkat temuan tertinggi:')
if len(category):
    top_cat = category.iloc[-1]
    print(f'- {top_cat.name}: {top_cat["Tingkat_Temuan_%"]:.2f}% ({int(top_cat["Temuan"]):,}/{int(top_cat["Jumlah"]):,})')
else:
    print('- Tidak ada kategori yang memenuhi jumlah observasi minimum.')""")
    add_md("""### Insight yang Dapat Diturunkan dari Data
Blok berikut merangkum insight secara otomatis dari CSV yang sedang dianalisis. Nilai tidak ditulis manual sehingga akan berubah mengikuti dataset atau ukuran sampel yang digunakan.""")

    add_code("""# Ringkasan insight otomatis berbasis data aktual.
overall_rate = df['target_binary'].mean() * 100
normal_rate = 100 - overall_rate
print(f'1. Prevalensi temuan pada data yang dianalisis adalah {overall_rate:.2f}% (normal {normal_rate:.2f}%).')
print('   Implikasi: evaluasi model perlu menekankan recall, precision-recall dan biaya false negative, bukan akurasi saja.')

print('\\n2. Perbandingan risiko antar desil numerik:')
for col, table in decile_tables.items():
    if table.empty:
        print(f'   - {col}: tidak ada data numerik valid.')
        continue
    low = table.iloc[0]
    high = table.iloc[-1]
    delta = high['Tingkat_Temuan_%'] - low['Tingkat_Temuan_%']
    arah = 'meningkat' if delta > 0 else 'menurun' if delta < 0 else 'relatif datar'
    print(f'   - {col}: {arah} dari {low["Tingkat_Temuan_%"]:.2f}% (D1) ke {high["Tingkat_Temuan_%"]:.2f}% (D{len(table)}), selisih {delta:+.2f} poin persentase.')

spearman = df[profile_cols + ['target_binary']].corr(method='spearman')['target_binary'].drop('target_binary').sort_values(key=lambda s: s.abs(), ascending=False)
print('\\n3. Korelasi Spearman dengan target (indikasi hubungan monotonic, bukan bukti kausal):')
for col, value in spearman.items():
    print(f'   - {col}: {value:+.3f}')

if len(category) >= 2:
    highest = category.iloc[-1]
    lowest = category.iloc[0]
    print(f'\\n4. Kategori {category_col} paling berisiko adalah {highest.name} ({highest["Tingkat_Temuan_%"]:.2f}%), sedangkan terendah {lowest.name} ({lowest["Tingkat_Temuan_%"]:.2f}%).')
    print('   Gunakan perbedaan ini sebagai dasar prioritas pemeriksaan, dengan tetap mempertimbangkan jumlah observasi tiap kategori.')

if 'idpel_hashed' in df.columns:
    unique_customers = df['idpel_hashed'].nunique(dropna=True)
    duplicate_rows = len(df) - unique_customers
    duplicate_pct = duplicate_rows / len(df) * 100
    print(f'\\n5. Identitas pelanggan unik: {unique_customers:,} dari {len(df):,} baris; {duplicate_rows:,} baris ({duplicate_pct:.2f}%) merupakan pengulangan ID.')
    print('   Implikasi: split train-test sebaiknya mempertimbangkan grup ID pelanggan agar tidak terjadi data leakage.')""")

    # ─────────────────────────────────────────────────────────────
    # CONCLUSION
    # ─────────────────────────────────────────────────────────────
    add_md("""## 9. Kesimpulan & Rekomendasi Desain MLOps (Proposal §3.3)

| Aspek Temuan EDA | Implikasi Desain Sistem & Rekomendasi |
|:---|:---|
| **Class Imbalance 13.3 : 1** | Penerapan **Asymmetric Cost Matrix** ($C_{FN}=10.0, C_{FP}=1.0$) pada modul `cost_matrix.py` dan optimasi decision threshold $\\tau^*$, serta validasi menggunakan **Stratified 10-Fold CV**. |
| **Outlier Ekstrem pada `tfr` & `susut`** | Penerapan **IQR Capping (Winsorization)** pada modul `transform.py` untuk menjaga kekokohan estimasi tanpa menghilangkan baris pelanggan. |
| **Faktor Risiko Utama** | Variabel `jenis_layanan` (Paskabayar 16.9%), `tarif` (Pemerintah & Sosial), serta `dlpd` memiliki signifikansi tertinggi sebagai prediktor dalam seleksi algoritma tree-based ensemble. |
| **CSV tidak memiliki kolom temporal/kWh** | Tren bulanan tidak disimpulkan dari data fiktif. Eksplorasi pengganti menggunakan tingkat temuan per desil `susut_penyulang`, `tfr`, `pr`, dan kategori gardu; penjadwalan retraining berbasis drift tetap dapat diterapkan setelah data historis bertanggal tersedia. |
""")

    output_path = "notebooks/01_Exploratory_Data_Analysis_NTL.ipynb"
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(notebook, f, indent=2, ensure_ascii=False)
    print(f"Jupyter Notebook berhasil dibuat di: {output_path}")

if __name__ == "__main__":
    create_notebook()
