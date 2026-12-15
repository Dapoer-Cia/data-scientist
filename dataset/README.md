# Kamus Data (*Data Dictionary*) — Dataset Dapoer Cia

Folder ini berisi seluruh dataset yang digunakan dalam proyek Data Science UMKM **Dapoer Cia (Onde Ketawa)**, mulai dari dataset awal hingga dataset siap pakai untuk analisis, dashboard, dan pelatihan model AI.

## Ringkasan File

| Nama File | Peran | Jumlah Sheet | Digunakan Oleh |
| :--- | :--- | :---: | :--- |
| `dataset_onde_ketawa_final.xlsx` | Dataset awal (input) operasional UMKM | 6 | `data_wrangling_&_eda/` |
| `dataset_onde_ketawa_clean.xlsx` | Dataset bersih hasil *data wrangling* | 7 | `dashboard/`, `model_prediksi/` |
| `dataset_training_mlp.xlsx` | Dataset siap latih (*training*) model regresi MLP | 1 | Tim AI, `model_prediksi/` |
| `kamus_standarisasi.xlsx` | Kamus pemetaan & standardisasi entitas (bahan, satuan, harga) | 1 | Program Backend (BE) Tim AI |

---

## 1. `dataset_onde_ketawa_final.xlsx`

Dataset awal (sumber utama) yang berisi catatan operasional produksi, transaksi stok, harga bahan, resep standar, dan rekap keuangan UMKM Dapoer Cia sebelum dilakukan pembersihan data pada `Data_Wrangling_&_EDA.ipynb`.

### Daftar Sheet

1. **`Transaksi_Stok`**
   - Mencatat seluruh riwayat pergerakan stok bahan baku (pembelian dan pemakaian per batch produksi).
   - **Kolom utama:** `id_transaksi`, `tanggal`, `jenis_transaksi`, `id_batch`, `jumlah_pouch_batch`, `bahan`, `jumlah`, `jumlah_resep`, `satuan`, `kemasan`, `ukuran_kemasan`, `jumlah_kemasan`, `harga_kemasan`, `harga_per_satuan`, `total_nilai`, `stok_sebelum`, `stok_sesudah`, `tempat_beli`, `metode_bayar`, `catatan_mentah`.

2. **`Rekap_Batch`**
   - Merangkum informasi penjualan, rincian biaya bahan per jenis bahan, biaya operasional (`tenaga_kerja`, `transportasi`), pemasukan, laba bersih, dan HPP per pouch untuk setiap batch produksi.
   - **Kolom utama:** `id_batch`, `tanggal`, `jumlah_pouch`, `pouch_sendiri`, `pouch_reseller`, `harga_sendiri`, `harga_reseller`, `pemasukan`, `biaya_*` (10 bahan), `tenaga_kerja`, `transportasi`, `total_pengeluaran`, `laba_bersih`, `hpp_per_pouch`.

3. **`Laporan_Bulanan`**
   - Rekapitulasi stok awal, total pembelian (jumlah & nilai), total pemakaian (jumlah & nilai), serta sisa stok tiap bahan per bulan.
   - **Kolom:** `bulan`, `bahan`, `satuan`, `stok_awal`, `pembelian_jumlah`, `pembelian_nilai`, `pemakaian_jumlah`, `pemakaian_nilai`, `sisa_stok`, `sisa_stok_nilai`.

4. **`Harga_Bulanan`**
   - Melacak fluktuasi harga kemasan 10 bahan baku setiap bulan beserta kalkulasi biaya bahan, biaya total, harga jual (sendiri & reseller), dan estimasi laba per 10 pouch.
   - **Kolom utama:** `bulan`, kolom harga per kemasan untuk 10 bahan baku, `biaya_bahan_per_10_pouch`, `harga_jual_sendiri`, `harga_jual_reseller`, `biaya_total_per_10_pouch`, `laba_per_10_pouch_sendiri`, `laba_per_10_pouch_reseller`.

5. **`Resep_Okt2026`**
   - Acuan standar resep kebutuhan bahan baku dan komponen biaya tetap per 10 pouch per Oktober 2026.
   - **Kolom:** `bahan`, `kebutuhan_per_10_pouch`, `satuan`, `kemasan_acuan`, `harga_kemasan_okt2026`, `harga_per_satuan`, `biaya_per_10_pouch`.

6. **`Kalender_Produksi`**
   - Catatan harian aktivitas produksi (ada/tidaknya produksi, jumlah produksi, total pouch yang dihasilkan, ID batch, dan jumlah item yang dibeli).
   - **Kolom:** `tanggal`, `hari`, `jumlah_produksi`, `total_pouch`, `id_batch`, `jumlah_item_dibeli`.

---

## 2. `dataset_onde_ketawa_clean.xlsx`

Dataset bersih hasil proses *data cleaning* dan *preprocessing* dari `Data_Wrangling_&_EDA.ipynb`. File ini digunakan langsung sebagai sumber data pada aplikasi **Streamlit (`dashboard/`)** serta sebagai data pendukung untuk klasifikasi risiko *batch* rugi dan *forecasting* permintaan bulanan pada **`model_prediksi/`**.

### Daftar Sheet

1. **`Transaksi_Stok_Clean`**
   - Versi bersih dari `Transaksi_Stok` (kolom mentah seperti `id_transaksi`, `id_batch`, `tempat_beli`, `metode_bayar`, `catatan_mentah` dihapus) dan ditambah kolom turunan `bulan` serta `status_kelengkapan`.

2. **`Rekap_Batch_Clean`**
   - Versi bersih dari `Rekap_Batch` dengan tambahan kolom turunan `bulan`, `tahun`, `status_laba` (`Untung`/`Rugi`), dan `harga_jual_per_pouch`.

3. **`Laporan_Bulanan_Clean`**
   - Rekapitulasi bulanan stok dan nilai bahan baku yang telah dibersihkan.

4. **`Harga_Bulanan_Clean`**
   - Versi bersih dari `Harga_Bulanan` dengan tambahan kolom `tahun` untuk keperluan agregasi dan filter waktu.

5. **`Resep_Bahan_Clean`**
   - Daftar 10 bahan baku utama dari standar resep `Resep_Okt2026` (terpisah dari komponen biaya tetap).

6. **`Resep_Biaya_Tetap`**
   - Daftar 5 komponen biaya tetap/non-bahan per 10 pouch yang dipisahkan dari `Resep_Okt2026`.

7. **`Kalender_Produksi_Clean`**
   - Versi bersih dari `Kalender_Produksi` dengan tambahan kolom `bulan`.

---

## 3. `dataset_training_mlp.xlsx`

Dataset khusus yang telah disiapkan melalui `Data_Wrangling_&_EDA.ipynb` untuk melatih model regresi prediksi kebutuhan bahan baku oleh **Tim AI** dan pada folder **`model_prediksi/`**.

- **Nama Sheet:** `Data_Training_MLP`
- **Karakteristik:** Setiap baris merepresentasikan 1 batch produksi yang bersih dan lengkap, tanpa *missing value* (`0` nilai `null` di seluruh kolom).
- **Skema Pemodelan:**
  - **Identifier:** `id_batch` (tidak digunakan sebagai fitur latih)
  - **Fitur Input (`X`):** `jumlah_pouch (X)`
  - **Target Output (`Y`):** 10 kolom kebutuhan aktual bahan baku (`tepung_terigu_gr` hingga `packaging_pouch_pcs`)

### Kamus Data Detail (`Data_Training_MLP`)

| No | Nama Kolom | Tipe Data | Peran di Model | Satuan | Rentang Nilai (`Min – Max`) | Contoh Nilai | Deskripsi |
| :-: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `id_batch` | `string` (`object`) | Identifier | — | `188` nilai unik | `PRD-001`, `PRD-002` | Kode unik identitas batch produksi. Digunakan untuk pelacakan/referensi dan tidak dimasukkan sebagai fitur training. |
| 2 | `jumlah_pouch (X)` | `int64` | **Fitur (`X`)** | pouch | `5 – 50` | `5`, `30`, `25` | Jumlah target/hasil produksi onde ketawa dalam satuan pouch untuk batch tersebut. Menjadi variabel input utama model. |
| 3 | `tepung_terigu_gr` | `int64` | **Target (`Y`)** | gram (`gr`) | `276 – 3.250` | `301`, `1.838`, `1.512` | Jumlah pemakaian aktual bahan baku **tepung terigu** untuk batch tersebut. |
| 4 | `gula_halus_gr` | `int64` | **Target (`Y`)** | gram (`gr`) | `149 – 1.600` | `151`, `938`, `788` | Jumlah pemakaian aktual bahan baku **gula halus** untuk batch tersebut. |
| 5 | `telur_butir` | `int64` | **Target (`Y`)** | butir | `2 – 25` | `2`, `12`, `10` | Jumlah pemakaian aktual **telur** untuk batch tersebut. |
| 6 | `blue_band_gr` | `int64` | **Target (`Y`)** | gram (`gr`) | `47 – 550` | `49`, `285`, `250` | Jumlah pemakaian aktual margarin **Blue Band** untuk batch tersebut. |
| 7 | `wijen_gr` | `int64` | **Target (`Y`)** | gram (`gr`) | `225 – 15.900` | `245`, `1.552`, `1.200` | Jumlah pemakaian aktual **wijen** untuk batch tersebut. |
| 8 | `vanili_gr` | `int64` | **Target (`Y`)** | gram (`gr`) | `5 – 50` | `5`, `30`, `25` | Jumlah pemakaian aktual **vanili** untuk batch tersebut. |
| 9 | `baking_powder_gr` | `int64` | **Target (`Y`)** | gram (`gr`) | `6 – 100` | `10`, `60`, `50` | Jumlah pemakaian aktual **baking powder** untuk batch tersebut. |
| 10 | `garam_sdt` | `float64` | **Target (`Y`)** | sendok teh (`sdt`) | `0.1 – 7.5` | `0.25`, `1.5`, `1.25` | Jumlah pemakaian aktual **garam** untuk batch tersebut dalam satuan sendok teh. |
| 11 | `minyak_goreng_l` | `float64` | **Target (`Y`)** | liter (`L`) | `0.37 – 6.0` | `1.07`, `2.82`, `2.53` | Jumlah pemakaian aktual **minyak goreng** untuk batch tersebut dalam satuan liter. |
| 12 | `packaging_pouch_pcs` | `int64` | **Target (`Y`)** | buah (`pcs`) | `5 – 50` | `5`, `30`, `25` | Jumlah pemakaian aktual **kemasan pouch** untuk batch tersebut. |

---

## 4. `kamus_standarisasi.xlsx`

Kamus pemetaan (*mapping*) dan standardisasi entitas teks mentah ke format baku yang digunakan di **program backend (BE) Tim AI** untuk menormalisasi input bahan, satuan, dan penulisan harga.

- **Nama Sheet:** `kamus_standarisasi`
- **Kolom:**
  - `alias` — Variasi penulisan mentah/tidak baku yang mungkin muncul pada input (seperti singkatan, salah ketik, merek, istilah lisan, variasi satuan, atau format penulisan harga).
  - `standar` — Bentuk nama atau format standar hasil pemetaan.
  - `tipe_entitas` — Kategori entitas yang distandardisasi (`BAHAN`, `SATUAN`, `HARGA`).
  - `jenis_alias` — Jenis variasi alias (`nama_baku`, `singkatan`, `salah_ketik`, `merek`, `istilah_lisan`, `generik`, `merek_gabungan`, `variasi_satuan`, `penulisan_harga`).
  - `konversi_ke_standar` — Nilai atau faktor konversi menuju satuan/format standar (jika berlaku).
  - `catatan` — Keterangan tambahan terkait aturan pemetaan atau konversi.
