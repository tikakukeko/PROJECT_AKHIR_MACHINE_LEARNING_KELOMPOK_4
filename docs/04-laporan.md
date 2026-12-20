# Laporan AquaCheck: klasifikasi kelayakan air irigasi

Bagian Tahap 1 sampai 3 serta audit dataset ada di berkas terpisah
(`01-audit-dataset-lama.md`, `02-kandidat-dataset.md`, `03-keputusan-dataset.md`,
`07-audit-dataset-telangana.md`, dan `09-audit-gabungan-pasca-monsun.md`).
Berkas ini mengisi Tahap 4 sampai 6 dengan angka hasil eksekusi nyata dari
`metrics.json` pada **dataset gabungan 2.186 baris (pra + pasca-monsun 2018–2020)**.

## Tahap 4. Proses machine learning

### 4.1 Kualitas data (diperiksa, bukan diasumsikan)

| Pemeriksaan | Hasil |
|---|---|
| Sumber & periode data | Gabungan 2 dataset CC0 air tanah Telangana, India (**bukan air sungai Indonesia**), **pra-monsun** (2018–2020) + **pasca-monsun** (2018–2020), 33/33 distrik identik |
| Baris mentah / dipakai | **2.196** (pra 1.090 + pasca 1.106) → **2.186 bersih** (pra 1.085 + pasca 1.101) |
| Pembersihan | Pra: 5 label kotor dibuang. Pasca: 4 label kotor (`OG`/`O.G`) + 1 typo `pH='8..05'` dibuang; 160 `CO3` kosong 2019 terverifikasi `0,0` via `RSC /50` (159/160 cocok `< 1e-4`) |
| Baris duplikat | **0** (internal maupun lintas dataset) |
| Kecocokan label `CxSy` | Pra: C **99,45%**, S tetap **91,80%**. Pasca: C **99,64%**, S tetap **94,28%** |
| Audit RSC & `Classification.1` | `CO3`/`HCO3` berunit mg/L sebagai CaCO3 (eq. 50): median `\|CBE\|` pra **0,76%**, pasca **0,64%** (97,3% ≤ 5%). Final: `P.S.` 1.943, `U.S.` 143, `MR` 100 |
| Perluasan rentang data | **11 dari 12 fitur melebar** (`E.C` maks `5.560` → **`9.499 µS/cm`**, `TDS` maks `3.558` → **`6.079 mg/L`**, `pH` min `6,66` → **`6,11`**) |
| Sebaran target (buatan kelompok) | `Suitable` **489 (22,4%)**, `Moderately Suitable` **1.456 (66,6%)**, `Unsuitable` **241 (11,0%)** |

Kelas tidak seimbang (66,6% di kelas tengah), meski penambahan pasca-monsun menaikkan
sampel kritis `Unsuitable` sebesar **+130%** (105 → 241 baris) dan menambah kelas
langka `C3S4` (1 → 2) serta `C2S2` (1).

### 4.2 Exploratory Data Analysis (3 visualisasi utama)

1. **Sebaran kelas target**: Suitable 489 (22,4%), Moderately 1.456 (66,6%), Unsuitable 241 (11,0%).
2. **E.C vs SAR per kelas**: pemisahan jelas di sekitar batas USSL 750 dan 2.250 µS/cm, dengan rentang E.C kini mencapai **9.499 µS/cm**.
3. **Korelasi Pearson terhadap `Unsuitable`**: `TDS` (0,74) dan `E.C` (0,74) tertinggi, diikuti `Cl` (0,69), `Na` (0,63), `Mg` (0,50), `Ca` (0,42), `SAR` (0,40). Ini pola korelasi, bukan sebab-akibat.

### 4.3 Preprocessing, pencegahan leakage, dan revisi seleksi CV

- Pembagian **stratified 80/20 sebelum preprocessing**: **1.748 latih, 438 uji** (`random_state=42`, `stratify=y`).
- Seluruh kolom label/turunan/musim (`Classification`, `Classification.1`, `Classification_RSC`, `target`, `RSC  meq  / L`, `RSC_meq_L`, `T.H`, `season`, `tahun`, `musim`, `sumber_data`) diblokir `KOLOM_TERLARANG`.
- `SimpleImputer(strategy="median")` dan `StandardScaler` berada di dalam `Pipeline`, serta statistik referensi aplikasi (`median`, `p05–p95`) dan ambang zona ragu dihitung **murni dari 1.748 data latih (`Xtr`)**.
- **Revisi aturan seleksi CV berbasis bukti**: pada dataset gabungan 2.186 baris, urutan lama *recall-first* memilih `Logistic Regression` hanya karena unggul **1 sampel** `Unsuitable` di CV (`189/193` vs `188/193`), namun menimbulkan **96 vs 8 kesalahan CV** (termasuk 50 alarm palsu `Unsuitable` dan 38 `Moderately → Suitable`). Karena itu urutan seleksi direvisi menjadi **`cv_macro_f1 → cv_recall_unsuitable → cv_precision_unsuitable → cv_accuracy → SKOR_KESEDERHANAAN`**, yang memilih **`Random Forest`**.

### 4.4 Perbandingan algoritma (E1, E2, E3 kronologis, dan E4 lintas musim)

| Eksperimen | Model | CV Rec. Unsuit. | CV Macro-F1 | Akurasi Uji | Macro-F1 Uji | Rec. Unsuit. Uji | Salah Uji |
|---|---|---:|---:|---:|---:|---:|---:|
| E1 (12 fitur, 1.748/438) | baseline mayoritas | 0,0000 | 0,2665 | 0,6667 | 0,2667 | 0,0000 | 146 |
| E1 (12 fitur, 1.748/438) | Logistic Regression | 0,9793 | 0,9269 | 0,9384 | 0,9197 | 0,9792 | 27 |
| E1 (12 fitur, 1.748/438) | **Random Forest (AKTIF)** | **0,9741** | **0,9932** | **0,9954** | **0,9918** | **0,9583** | **2** |
| E1 (12 fitur, 1.748/438) | Gradient Boosting (HistGB) | 0,9689 | 0,9917 | 0,9886 | 0,9789 | 0,8958 | 5 |
| E2 (tanpa EC, SAR) | Logistic Regression | 0,9793 | 0,9217 | 0,9338 | 0,9159 | 0,9583 | 29 |
| E2 (tanpa EC, SAR) | **Random Forest (CV E2)** | 0,9793 | **0,9942** | **0,9954** | **0,9918** | **0,9583** | **2** |
| E2 (tanpa EC, SAR) | Gradient Boosting (HistGB) | 0,9689 | 0,9917 | 0,9909 | 0,9832 | 0,9167 | 4 |
| E3 (2018–19 → 2020, 1.468/718) | Logistic Regression | — | — | 0,9304 | 0,9106 | 1,0000 | 50 |
| E3 (2018–19 → 2020, 1.468/718) | **Random Forest** | — | — | **0,9986** | **0,9986** | **1,0000** | **1** |
| E3 (2018–19 → 2020, 1.468/718) | Gradient Boosting (HistGB) | — | — | 0,9972 | 0,9961 | 0,9873 | 2 |
| E4 (`pra → pasca`, 1.085/1.101) | Logistic Regression | — | — | 0,9328 | 0,9142 | 0,9632 | 74 |
| E4 (`pra → pasca`, 1.085/1.101) | **Random Forest** | — | — | **0,9973** | **0,9956** | **0,9779** | **3** |
| E4 (`pra → pasca`, 1.085/1.101) | Gradient Boosting (HistGB) | — | — | 0,9964 | 0,9941 | 0,9779 | 4 |
| E4 (`pasca → pra`, 1.101/1.085) | Logistic Regression | — | — | 0,9355 | 0,9156 | 0,9714 | 70 |
| E4 (`pasca → pra`, 1.101/1.085) | **Random Forest** | — | — | **0,9963** | **0,9936** | 0,9714 | **4** |
| E4 (`pasca → pra`, 1.101/1.085) | Gradient Boosting (HistGB) | — | — | 0,9972 | 0,9954 | **0,9810** | 3 |

### 4.5 Confusion matrix & analisis kesalahan model aktif (`Random Forest`)

- **Data uji E1 (438 sampel):** `Suitable` 98/98; `Moderately` 292/292; `Unsuitable` 46/48 (**2 salah**, presisi Unsuitable `1,0000`, recall `0,9583`).
  1. `E.C=1705, SAR=25,8` (`Unsuitable → Moderately`): kelas sangat langka **`C3S4`** (hanya 2 baris di seluruh 2.186 sampel).
  2. `E.C=2070, SAR=3,6` (`Unsuitable → Moderately`): **anomali label sumber** pasca-monsun 2018 (`MEDAK`, `sno=147`, tertulis `C4S2`).
- **5-fold CV OOF (1.748 data latih):** `Suitable` 391/391; `Moderately` 1.161/1.164 (3 → Suitable); `Unsuitable` 188/193 (5 → Moderately). **Total 8 salah**, **0 salah fatal `Unsuitable → Suitable`**. Seluruh 8 kesalahan teridentifikasi: 4 anomali sumber (`EC=616, 828, 955, 1350`), 3 tepat di batas USSL (`EC=750` ×2, `EC=2250` ×1), dan 1 kelas langka `C3S4` (`EC=1846, SAR=22,4`).
- **E3 kronologis 2020 (718 sampel):** **1 salah** (`EC=616, SAR=1,2` — anomali sumber #949).
- **E4 lintas musim:** `pra → pasca` hanya **3 salah** dari 1.101 (`EC=2070` anomali, `EC=955` anomali, `C3S4` `EC=1705`), dan `pasca → pra` hanya **4 salah** dari 1.085 (3 anomali pra + 1 `C3S4`).

### 4.6 Ambang zona ragu & model tersimpan

- **Ambang zona ragu:** kuantil 15% keyakinan out-of-fold 5-fold CV pada 1.748 data latih `Random Forest` = **`0,9760`**.
- **Artefak:** `models/model.joblib` berisi pipeline `SimpleImputer + RandomForestClassifier`, `fitur`, `ambang`, `kelas`, `median`, dan `statistik_latih` (`p05–p95` khusus `Xtr`).
- **Permutation importance CV:** `E.C` (`0,1837`) dan `TDS` (`0,0786`) paling dominan.

### 4.7 Kejujuran ilmiah

Skor tinggi (`0,992–0,999`) tetap sebagian mencerminkan sifat deterministik label
`CxSy` terhadap `E.C` dan `SAR`; uji **E2** (tanpa EC/SAR) tetap mencapai `0,992`
karena informasi salinitas dan sodium tersimpan dalam `TDS` dan ion `Na/Ca/Mg`.

## Tahap 5–6. Prototipe, pengujian teknis, dan uji pengguna

- Prototipe Streamlit 6 halaman (`app.py`) telah diperbarui menampilkan dataset **2.186 baris**, **E1–E4**, CM uji & CV OOF, 2 kesalahan uji + expander 8 kesalahan CV OOF, serta **Mode Uji Pengguna** yang teruji otomatis.
- **`python -m pytest tests/ -v`:** **19/19 lulus** (termasuk `AppTest` 6 halaman + alur Mode Uji Pengguna end-to-end).
- **`pyrefly check`:** **`0 errors`** pada seluruh 15 file Python.
- **Uji 2 peserta nyata (belum dijalankan, tidak dikarang):** instrumen siap di `docs/06-instrumen-uji-pengguna.md` menggunakan ID anonim `P01`/`P02`.

### Yang harus dilengkapi kelompok
1. Jalankan uji 2 peserta nyata secara anonim (`P01`, `P02`), isi tabel di `docs/06-instrumen-uji-pengguna.md` dan Tabel IV–V laporan Word, lalu lakukan minimal 1 revisi pascauji.
2. Lengkapi refleksi individu (200–300 kata/anggota) dan *peer assessment* di `docs/08-refleksi-dan-peer-assessment.md`.
3. Konfirmasi kolom `Nama / NPM` untuk 3 baris kegiatan 19 Desember pada `docs/05-logbook.md`.
4. Commit dan push seluruh perubahan ke GitHub sebelum demo UAS.

## Referensi

1. Richards, L. A. (Ed.). (1954). *Diagnosis and Improvement of Saline and Alkali Soils*. USDA Agriculture Handbook No. 60.
2. Zubair, S. *Telangana Ground Water Quality Data* (`water_data 1.xlsx`, CC0 Public Domain). Kaggle.
3. Garladinne, S. P. *Water Quality Data [Telangana Groundwater]* (CC0 Public Domain). Kaggle.
4. Pedregosa, F., et al. (2011). *Scikit-learn: Machine Learning in Python*. JMLR, 12, 2825–2830.
5. Anderson, L. W., & Krathwohl, D. R. (Eds.). (2001). *A Taxonomy for Learning, Teaching, and Assessing*. Longman.
6. Mezirow, J. (1991). *Transformative Dimensions of Adult Learning*. Jossey-Bass.
