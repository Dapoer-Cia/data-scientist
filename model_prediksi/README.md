# Model Prediksi

Folder ini berisi dataset hasil *data wrangling* (dari folder `data_wrangling_&_eda`) dan notebook yang digunakan untuk membangun, membandingkan, serta mengevaluasi model prediksi.
1. **dataset_training_mlp.xlsx** : Dataset utama hasil preprocessing (sheet `Data_Training_MLP`) yang dihasilkan oleh `Data_Wrangling_&_EDA.ipynb` untuk melatih model regresi prediksi kebutuhan bahan baku (termasuk Multilayer Perceptron / MLP Regressor dan perbandingan multi-model).
2. **dataset_onde_ketawa_clean.xlsx** : Dataset bersih hasil *data wrangling* (sheet `Rekap_Batch_Clean`) yang digunakan untuk model pendukung, yaitu klasifikasi deteksi dini risiko *batch* rugi dan *forecasting* permintaan produksi bulanan.
3. **Model_Prediksi.ipynb** : Notebook yang berisi proses pembagian data (*train-test split*), rekayasa fitur (*feature engineering*), pelatihan dan perbandingan multi-model regresi, serta pembangunan model pendukung (klasifikasi dan *time-series forecasting*).
