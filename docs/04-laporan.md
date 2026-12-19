# Laporan AquaCheck: klasifikasi kelayakan air irigasi

Bagian Tahap 1 sampai 3 dan audit final ada di berkas terpisah (`01-audit-dataset-lama.md`,
`02-kandidat-dataset.md`, `03-keputusan-dataset.md`, `07-audit-dataset-telangana.md`).
Berkas ini mengisi Tahap 4 sampai 6 dengan angka hasil eksekusi.

Semua angka di sini dibaca dari `metrics.json` yang dihasilkan `python -m src.model`.
Tidak ada angka yang ditulis tangan.

## Tahap 4. Proses machine learning

### 4.1 Kualitas data (diperiksa, bukan diasumsikan)

| Pemeriksaan | Hasil |
|---|---|
| Sumber & periode data | Air tanah Telangana, India (**bukan air sungai Indonesia**), pra-monsun **2018, 2019, dan 2020** (374 / 362 / 354 mentah → 372 / 360 / 353 terpakai) |
| Baris mentah / dipakai | 1.090 / **1.085** (`data/kualitas_air_telangana_final.csv` dan `data_aquacheck_berlabel.csv`) |
| Baris duplikat | **0** |
| Kolom label kosong / rusak | 5 baris dibuang (`OG`, `OG`, `O.G`, `BELOW THE GRAPH`, satu kosong) |
| Kecocokan label `CxSy` | Kelas C dari EC **99,45%** (1.079/1.085; **6 ketidaksesuaian**); kelas S dari ambang tetap SAR **91,80%** (996/1.085; **89 ketidaksesuaian**, rujuk `07-audit-dataset-telangana.md`) |
| Audit RSC & `Classification.1` | `RSC` asli mengikuti `(CO3+HCO3)/50 - (Ca/20+Mg/12,16)` (cocok di 1.072/1.085 baris; median CBE 0,76%), berbeda dari rumus ion `/30` & `/61` (1.078/1.085 baris berbeda >0,01). Penulisan `M.R` (3) dan `MR` (48) diseragamkan menjadi **`MR` (51)** |
| Kolom dengan nilai kosong | `gwl` 27 baris (tidak dipakai sebagai fitur), `TDS`, `CO3`, `HCO3`, `Cl`, `F`, `NO3` masing-masing 1 baris di data mentah (terbuang bersama baris 271) |
| Missing value pada fitur model | ditangani `SimpleImputer(strategy="median")` di dalam pipeline, bukan di luar |
| Sebaran kelas (target buatan kelompok) | Pengelompokan buatan kelompok atas `CxSy`: Suitable 238 (21,9%), Moderately Suitable 742 (68,4%), Unsuitable 105 (9,7%) |

Kelas tidak seimbang: 68% data ada di kelas tengah. Ini berpengaruh langsung ke
hasil, dan dijelaskan di bagian analisis kesalahan.

### 4.2 Exploratory Data Analysis (hasil nyata)

1. **Sebaran kelas** (grafik batang di tab Eksplorasi): Suitable 238, Moderately 742,
   Unsuitable 105. Pertanyaan yang dijawab: seberapa seimbang kelasnya. Jawaban:
   tidak seimbang, kelas tengah mendominasi.
2. **EC vs SAR per kelas** (sebaran titik): sampel Unsuitable bergerak ke kanan atas.
   Pertanyaan: apakah kedua parameter ini memisahkan kelas. Jawaban: ya, dan itu
   masuk akal karena keduanya memang bahan kelas USSL.
3. **Korelasi terhadap status Unsuitable**: EC dan SAR paling menonjol, diikuti TDS,
   Na, dan Cl. Pertanyaan: parameter mana yang bergerak searah dengan status tidak
   layak. Angka lengkap ada di `metrics.json` bagian `pentingnya_fitur`.

Catatan wajib: korelasi bukan sebab-akibat. Grafik ini menunjukkan pola di data,
bukan bukti bahwa satu parameter menyebabkan yang lain.

### 4.3 Preprocessing, pencegahan leakage, dan pembagian data

- Pembagian **stratified 80/20 sebelum preprocessing**: 868 latih, 217 uji (`random_state = 42`, `stratify=y`).
- Seluruh kolom label/turunan (`Classification`, `Classification.1`, `Classification_RSC`, `target`, `RSC  meq  / L`, `RSC_meq_L`, `T.H`, `season`, `tahun`) diblokir lewat `KOLOM_TERLARANG` di `src/model.py`.
- Imputasi median (`SimpleImputer`) dan `StandardScaler` berada **di dalam** `Pipeline`, sehingga hanya dipelajari dari data latih (atau fold latih saat CV).
- **Alternatif rancangan yang dibandingkan**:
  - *Alternatif 1*: Memilih `Logistic Regression` secara manual karena punya koefisien linear, meskipun skor CV lebih rendah dan tidak memiliki zona ragu.
  - *Alternatif 2 (dipilih)*: Menyeleksi model murni lewat **5-fold StratifiedKFold CV** pada data latih (`cv_recall_unsuitable` → `cv_macro_f1` → `cv_precision_unsuitable` → `cv_accuracy` → `SKOR_KESEDERHANAAN`), menjaga penjelasan pemicu per sampel lewat sensitivitas peluang untuk model non-linear, dan melengkapi aplikasi dengan zona ragu serta pemisahan batas fisik vs statistik.

### 4.4 Perbandingan algoritma (E1, 12 fitur, seleksi berbasis CV)

| Model | CV recall Unsuitable | CV macro-F1 | Akurasi uji | Macro-F1 uji | Recall Unsuitable | Presisi Unsuitable |
|---|---:|---:|---:|---:|---:|---:|
| baseline mayoritas | 0,0000 | 0,2709 | 0,6820 | 0,2703 | 0,0000 | 0,0000 |
| Logistic Regression | 0,9643 | 0,9231 | 0,9124 | 0,8869 | 1,0000 | 0,7000 |
| **Random Forest (TERPILIH CV)** | **0,9643** | **0,9874** | **1,0000** | **1,0000** | **1,0000** | **1,0000** |
| Gradient Boosting (HistGB) | 0,9643 | 0,9874 | 1,0000 | 1,0000 | 1,0000 | 1,0000 |

Catatan konfigurasi imbalance: `LogisticRegression` memakai `class_weight="balanced"` dan `RandomForestClassifier` memakai `class_weight="balanced_subsample"`, sedangkan `HistGradientBoostingClassifier` berjalan tanpa pembobotan kelas.

### 4.5 Confusion matrix model aktif (`Random Forest`, CV & Uji)

**Data uji (217 sampel — belum pernah dipakai saat seleksi):**

| Sebenarnya → / Prediksi ↓ | Suitable | Moderately | Unsuitable |
|---|---|---|---|
| Suitable | **48** | 0 | 0 |
| Moderately | 0 | **148** | 0 |
| Unsuitable | 0 | 0 | **21** |

**Validasi silang 5-fold OOF (868 data latih):** Suitable 189 benar (1 Moderately); Moderately 591 benar (2 Suitable, 1 Unsuitable); Unsuitable 81 benar (3 Moderately). Total 7 kesalahan di CV (`cv_accuracy = 0,9919`, `cv_recall_unsuitable = 0,9643`, `cv_precision_unsuitable = 0,9878`).

### 4.6 Analisis kesalahan

Pada model terpilih `Random Forest`:
- Pada **217 data uji**, kesalahan berjumlah **0**.
- Pada **5-fold CV data latih (868 sampel)**, terdapat **7 kesalahan** (3 sampel `Unsuitable` diprediksi `Moderately Suitable`, 2 sampel `Moderately Suitable` diprediksi `Suitable`, 1 `Moderately Suitable` diprediksi `Unsuitable`, dan 1 `Suitable` diprediksi `Moderately Suitable`).
- Sebagai pembanding, **Logistic Regression** menghasilkan **19 kesalahan** pada 217 data uji (seluruhnya di kelas tengah: 10 ditebak `Suitable`, 9 ditebak `Unsuitable`; `test_precision_unsuitable = 0,7000`, `test_recall_unsuitable = 1,0000`) karena batas linear kesulitan mengikuti ambang tajam USSL pada `E.C` dan `SAR`.

### 4.7 Alasan pemilihan `Random Forest` oleh CV dan catatan jujur skor 1,000

`Random Forest` terpilih secara otomatis dari 5-fold `StratifiedKFold` CV pada data latih: unggul atas `Logistic Regression` di `cv_macro_f1` (`0,9874` vs `0,9231`) dan `cv_precision_unsuitable` (`0,9878` vs `0,7714`), serta menang atas `HistGradientBoosting` (yang skor CV-nya seri) pada tie-breaker kesederhanaan model.

**Kejujuran ilmiah**: skor uji `1,0000` pada `Random Forest` dan `Gradient Boosting` **bukan bukti keajaiban model**, melainkan bukti bahwa label bawaan `CxSy` USSL adalah fungsi deterministik dari `E.C` dan `SAR`, sehingga model berbasis pohon langsung memetakan ambang batas tersebut. Untuk menjaga fitur penjelasan per sampel tetap berjalan pada model non-linear, `src/predict.py` menghitung sensitivitas peluang setiap fitur terhadap median data latih.

### 4.8 Uji kebocoran label (E2, tanpa `E.C` dan `SAR`)

| Eksperimen | Model | CV recall Unsuitable | CV macro-F1 | Akurasi uji | Macro-F1 uji | Recall Unsuitable |
|---|---|---:|---:|---:|---:|---:|
| E1 (12 fitur) | Logistic Regression | 0,9643 | 0,9231 | 0,9124 | 0,8869 | 1,0000 |
| E2 (tanpa EC, SAR) | Logistic Regression | 0,9643 | 0,9129 | 0,9078 | 0,8828 | 1,0000 |
| E1 (12 fitur) | Random Forest (terpilih CV E1) | 0,9643 | 0,9874 | 1,0000 | 1,0000 | 1,0000 |
| E2 (tanpa EC, SAR) | Random Forest | 0,9643 | 0,9852 | 1,0000 | 1,0000 | 1,0000 |
| E2 (tanpa EC, SAR) | Gradient Boosting (terpilih CV E2) | 0,9643 | 0,9874 | 1,0000 | 1,0000 | 1,0000 |

Selisih antara E1 dan E2 sangat kecil (`0,0000` pada uji RF, `0,0041` pada uji LR). Ini membuktikan sinyal salinitas dan sodium sudah terbaca dari fitur lain: `TDS` berkorelasi erat dengan `E.C` (sekitar `0,64 × EC`), sedangkan `Na`, `Ca`, dan `Mg` membawa informasi pembentuk `SAR`.

### 4.9 Ambang zona ragu

Kuantil 15% dari keyakinan out-of-fold CV pada **data latih** untuk model aktif `Random Forest` = **0,9644**. Di bawah ambang itu, aplikasi menolak memaksa jawaban tegas dan menyarankan uji laboratorium. Ambang tidak pernah dihitung dari data uji.

### 4.10 Model tersimpan

`models/model.joblib` berisi pipeline lengkap (`SimpleImputer` + `RandomForestClassifier`), `model_nama`, daftar 12 fitur, ambang ragu (`0,9644`), urutan kelas, dan median tiap fitur. Prediksi di aplikasi memakai objek pipeline yang sama tanpa penskalaan manual.

## Tahap 5. Penyesuaian website

Yang berubah dari versi sebelumnya:

| Bagian | Sebelum | Sesudah |
|---|---|---|
| Navigasi | 4 tab dalam satu halaman, diawali halaman pembuka terpisah | **6 halaman** di rel kiri: Beranda, Prediksi, Analisis, Riwayat, Evaluasi Model, Tentang |
| Riwayat | tidak ada | setiap prediksi tersimpan di `history.csv`, bisa dicari, disaring, diunduh, dan dihapus |
| Metrik | tabel E1/E2 mencampur 4 model tanpa penanda | empat kartu metrik khusus model aktif, tabel pembanding berkolom status AKTIF/pembanding |
| Analisis kesalahan | memakai angka Random Forest (0 salah) padahal model aktif LR (19 salah) | dihitung per model; halaman menampilkan hasil model aktif (`0 dari 217` untuk `random_forest`, `19 dari 217` untuk pembanding `logistic_regression`) |
| Form input | 8 kolom (Temperatur, TDS, TSS, pH, BOD, COD, DO, CurahHujan) | **12 kolom**: pH, EC, TDS, SAR, Na, Ca, Mg, K, Cl, HCO3, CO3, SO4, lengkap dengan satuan |
| Kategori hasil | aman / perlu perhatian / tidak layak | **Suitable / Moderately Suitable / Unsuitable** |
| Prediksi | model lama (dataset Jatim) | model baru, dibaca dari `models/model.joblib` |
| Penjelasan pemicu | berbasis DO/BOD/COD | berbasis EC, TDS, SAR, Na, Ca, Mg |
| Keterangan alat ukur | tidak ada | **ditambahkan**: EC meter, pH meter, dan uji laboratorium untuk ion |
| Batasan penggunaan | ada | diperbarui: asal data India, label melingkar, kelas Unsuitable kecil |

Semua 6 halaman terhubung ke `models/model.joblib` dan `metrics.json` terbaru secara dinamis (terverifikasi otomatis dengan `AppTest`).

## Tahap 6. Pengujian dan dokumentasi

### 6.1 Uji teknis (sudah dijalankan)

| Uji | Hasil |
|---|---|
| `pytest tests/ -q` | **15 lulus** (9 prediksi/validasi/anti-leakage, 6 riwayat) |
| Verifikasi Streamlit `AppTest` | **6 halaman lulus** (Beranda, Prediksi, Analisis, Riwayat, Evaluasi Model, Tentang) dengan model aktif `random_forest` dan ambang `0,964` |
| Halaman publik `https://air.pantaikito.site` | **HTTP 200** |
| Jumlah kolom input di halaman | **12** (dihitung dari DOM, bukan dari kode) |
| Klik "Cek kondisi air" dengan nilai default | keluar hasil prediksi dan 3 pemicu teratas, tersimpan ke Riwayat |
| Tab Eksplorasi / Performa / Tentang | terbuka tanpa galat (dicek teks halaman untuk `KeyError`/`Traceback`) |
| Unggah CSV 3 baris | 2 diproses, 1 ditolak: pH 15,5 di luar batas wajar 0-14 |
| Portabilitas zip | folder disalin ke direktori lain, `python -m src.model` jalan dan menulis artefak di folder salinan |

### 6.2 Uji pengguna (belum dijalankan, dan tidak dikarang)

Instrumen lengkap ada di `06-instrumen-uji-pengguna.md`: 5 tugas, lembar pencatatan
2 peserta, dan tabel revisi. Kelompok harus mengisi sendiri setelah peserta nyata
mencoba. Aplikasi sudah punya mode uji pengguna di sidebar yang mencatat durasi per
skenario ke `usertest_log.csv` tanpa data pribadi.

### 6.3 Yang harus dilengkapi kelompok

1. Isi nama dan NPM di tab Tentang (masih placeholder).
2. Jalankan uji 2 peserta, isi tabel, lakukan minimal 1 revisi, catat sebelum-sesudah.
3. Sunting PPT yang sudah dibuat (`AquaCheck-Presentasi.pptx`) dengan nama anggota.
4. Pastikan logbook harian diisi sampai hari presentasi.

## Keterbatasan dan referensi

### Keterbatasan yang harus disebut saat presentasi

1. Data berasal dari **air tanah Telangana, India** (pra-monsun **2018, 2019, dan 2020**),
   **bukan air sungai Indonesia**. Generalisasi ke air Indonesia belum diuji, dan
   dataset Indonesia yang memuat EC dan SAR hanya 58 sampel.
2. Target tiga kategori (`Suitable`, `Moderately Suitable`, `Unsuitable`) adalah
   **pengelompokan buatan kelompok** atas label `CxSy` USSL, sedangkan label `CxSy`
   diturunkan dari EC (kecocokan 99,45% dengan 6 ketidaksesuaian) dan SAR (91,80%
   terhadap ambang tetap dengan 89 ketidaksesuaian), sehingga model dengan fitur
   lengkap sebagian mereproduksi aturan standar.
3. Kelas Unsuitable hanya 105 baris (9,7%; 21 sampel di data uji), sehingga angka
   recall 1,000 mudah berubah kalau split diacak ulang.
4. `HistGradientBoostingClassifier` pada eksperimen perbandingan berjalan tanpa
   pembobotan kelas (`class_weight`), berbeda dari `LogisticRegression` dan
   `RandomForestClassifier`.
5. Aplikasi tidak mengukur apa pun. Ia hanya menafsirkan angka yang dimasukkan.
6. Dua peserta uji bukan bukti dampak, hanya uji kegunaan awal.
7. Ini bukan sertifikasi kelayakan. Keputusan penting tetap perlu uji laboratorium.

### Referensi

1. Richards, L. A. (Ed.). (1954). *Diagnosis and Improvement of Saline and Alkali Soils*. USDA Agriculture Handbook No. 60.
2. Zubair, S. *Telangana Ground Water Quality Data* (`water_data 1.xlsx`, CC0 Public Domain). Kaggle.
3. Pedregosa, F., et al. (2011). *Scikit-learn: Machine Learning in Python*. Journal of Machine Learning Research, 12, 2825–2830.
4. Anderson, L. W., & Krathwohl, D. R. (Eds.). (2001). *A Taxonomy for Learning, Teaching, and Assessing*. Longman.
5. Mezirow, J. (1991). *Transformative Dimensions of Adult Learning*. Jossey-Bass.