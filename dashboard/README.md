# Dashboard

Folder ini berisi file yang digunakan untuk menjalankan aplikasi dashboard berbasis Streamlit.
1. **streamlit.py** : File utama untuk membangun dan menjalankan dashboard interaktif.
2. **requirements.txt** : Daftar library Python yang dibutuhkan untuk menjalankan aplikasi.
3. **dataset_onde_ketawa_clean.xlsx** : Dataset bersih hasil *data wrangling* yang digunakan sebagai sumber data utama pada dashboard.
   
**Link Dashboard:** https://dashboard-dapoercia.streamlit.app/

## Menjalankan Dashboard Secara Lokal

Pastikan Python sudah terpasang, lalu jalankan perintah berikut dari direktori utama repository:

```bash
cd dashboard
python -m venv .venv
```

Aktifkan virtual environment:

```powershell
# Windows PowerShell
.venv\Scripts\Activate.ps1
```

```bash
# macOS/Linux
source .venv/bin/activate
```

Instal dependensi dan jalankan aplikasi:

```bash
pip install -r requirements.txt
streamlit run streamlit.py
```

Streamlit akan membuka dashboard di browser, pada `http://localhost:8501`. Jalankan aplikasi dari direktori `dashboard` agar file `dataset_onde_ketawa_clean.xlsx` dapat ditemukan sebagai sumber data lokal. Untuk menghentikan aplikasi, tekan `Ctrl+C` di terminal.
