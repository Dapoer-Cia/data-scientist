# Data Science — Dapoer Cia (Onde Ketawa)

Repository ini berisi rangkaian pekerjaan tim Data Science untuk analisis operasional produksi, pemodelan prediktif, dan visualisasi dashboard interaktif UMKM **Dapoer Cia**.

## Struktur Repository

```text
├── dataset/                # Kumpulan dataset & kamus data (data dictionary)
├── data_wrangling_&_eda/   # Pembersihan data, preprocessing, & Exploratory Data Analysis (EDA)
├── model_prediksi/         # Pengembangan, perbandingan, & evaluasi model prediksi
├── dashboard/              # Aplikasi dashboard interaktif berbasis Streamlit
└── README.md               # Dokumentasi utama repository
```

### 1. [dataset](dataset/README.md)
Berisi seluruh file dataset proyek beserta kamus data (*data dictionary*) yang menjelaskan struktur *sheet* dan detail kolom pada masing-masing dataset:
- `dataset_onde_ketawa_final.xlsx` — Dataset awal (input) operasional UMKM.
- `dataset_onde_ketawa_clean.xlsx` — Dataset bersih hasil *data wrangling* untuk `dashboard/` dan `model_prediksi/`.
- `dataset_training_mlp.xlsx` — Dataset siap latih (*training*) model regresi MLP beserta kamus data detail per kolom untuk tim AI dan `model_prediksi/`.
- `kamus_standarisasi.xlsx` — Kamus pemetaan & standardisasi entitas (bahan, satuan, harga) yang digunakan pada program backend (BE) Tim AI.

### 2. [data_wrangling_&_eda](data_wrangling_&_eda/README.md)
Berisi proses *data cleaning*, *preprocessing*, dan Exploratory Data Analysis (EDA) menggunakan `Data_Wrangling_&_EDA.ipynb`.
- **Input:** `dataset_onde_ketawa_final.xlsx`
- **Output:**
  - `dataset_onde_ketawa_clean.xlsx` — Dataset bersih untuk tim Data Science (sumber data `dashboard/` dan `model_prediksi/`).
  - `dataset_training_mlp.xlsx` — Dataset hasil persiapan untuk tim AI dan `model_prediksi/`.

### 3. [model_prediksi](model_prediksi/README.md)
Berisi `Model_Prediksi.ipynb` untuk pembangunan dan evaluasi model prediksi menggunakan dataset dari `data_wrangling_&_eda/`:
- **Regresi kebutuhan bahan baku** (`dataset_training_mlp.xlsx`) menggunakan MLP Regressor dan perbandingan multi-model.
- **Model pendukung** (`dataset_onde_ketawa_clean.xlsx`) untuk klasifikasi deteksi dini risiko *batch* rugi dan *time-series forecasting* permintaan produksi bulanan.

### 4. [dashboard](dashboard/README.md)
Berisi aplikasi dashboard interaktif Streamlit (`streamlit.py`) untuk pemantauan usaha dan biaya produksi menggunakan `dataset_onde_ketawa_clean.xlsx`.

**Link Dashboard:** https://dashboard-dapoercia.streamlit.app/

## Alur Data (*Data Pipeline*)

```text
dataset_onde_ketawa_final.xlsx
        │
        ▼
Data_Wrangling_&_EDA.ipynb
        ├──► dataset_onde_ketawa_clean.xlsx ──► dashboard/ & model_prediksi/
        └──► dataset_training_mlp.xlsx      ──► Tim AI & model_prediksi/
```

## Menjalankan Dashboard Secara Lokal

Untuk panduan lengkap, lihat [dashboard/README.md](dashboard/README.md). Secara ringkas, jalankan perintah berikut dari root repository:

```bash
cd dashboard
python -m venv .venv
```

Aktifkan virtual environment:
- **Windows PowerShell:** `.venv\Scripts\Activate.ps1`
- **macOS/Linux:** `source .venv/bin/activate`

Instal dependensi dan jalankan Streamlit:

```bash
pip install -r requirements.txt
streamlit run streamlit.py
```

Aplikasi akan berjalan di `http://localhost:8501`.
