# AquaCheck

Cek kondisi air untuk irigasi.

Project Akhir Machine Learning, Informatika, Fakultas Teknik, Universitas Bengkulu.

Dashboard prototipe yang menilai kelayakan air untuk irigasi tanaman,
menyebut parameter pemicu, dan menolak menjawab ketika model tidak yakin.
Model dilatih dari data air tanah Telangana, India (bukan air sungai Indonesia).

**Ini perkiraan berbasis data, bukan sertifikasi.** Keputusan penting tetap perlu
uji laboratorium.

## Sumber data

Kaggle: **Telangana Ground Water Quality Data** (`sadiyazubair`, Sadiya Zubair),
berkas `water_data 1.xlsx`, lisensi **CC0 Public Domain**.

- 1.090 baris menjadi **1.085** setelah lima baris berlabel kotor dibuang (`data/kualitas_air_telangana_final.csv` dan `data_aquacheck_berlabel.csv`).
- Periode pengamatan: **pra-monsun 2018, 2019, dan 2020** (374 baris 2018 → 372 terpakai; 362 baris 2019 → 360 terpakai; 354 baris 2020 → 353 terpakai).
- Air tanah (*groundwater*) pra-monsun dari 33 distrik di Telangana, India (**bukan air sungai Indonesia**).
- 12 fitur: pH, EC, TDS, SAR, Na, Ca, Mg (tujuh wajib) plus K, Cl, HCO3, CO3, SO4.
- Satuan: EC dalam uS/cm, TDS dan kation/anion utama dalam mg/L, `CO3` dan `HCO3` dalam mg/L sebagai CaCO3 (ekivalen 50, terverifikasi lewat audit RSC dan neraca muatan ion), T.H dan RSC dalam meq/L.
- Label bawaan: kelas **CxSy** (USDA/USSL), standar penilaian air irigasi dari
  salinitas (C1-C4) dan sodium (S1-S4), serta `Classification.1` berbasis RSC
  (`P.S.`, `MR` setelah diseragamkan dari `MR`/`M.R`, `U.S.`).

Catatan mengapa bukan data Indonesia: dataset publik Indonesia yang memuat EC,
SAR, dan ion lengkap hanya 58 sampel (Semarang PANGAEA 862987, Surabaya-Lamongan
Mendeley h9wtdgms8m), tidak memenuhi syarat ratusan sampel. Dataset Indonesia
yang berisi 213 baris (Jawa Timur) tidak mengukur EC maupun ion, sehingga lima
dari tujuh fitur wajib tidak ada.

## Definisi target

Tiga tingkat target (`Suitable`, `Moderately Suitable`, `Unsuitable`) adalah
**pengelompokan buatan kelompok** yang diturunkan secara eksplisit dari label
bawaan USSL `CxSy` di `src/data.py`:

| Target | Aturan USSL | Jumlah |
|---|---|---|
| Suitable | C1/C2 dengan S1/S2 | 238 (21,9%) |
| Moderately Suitable | C3S1 sampai C3S3, serta C1/C2 dengan S3 | 742 (68,4%) |
| Unsuitable | C4 apa pun, S4, atau C3S4 | 105 (9,7%) |

## Hasil nyata

Data uji 217 baris (20% dari 1.085), dipisah sebelum preprocessing dan tidak
pernah dipakai untuk memilih model maupun ambang. Seleksi model murni memakai
5-fold `StratifiedKFold` CV pada 868 data latih (`cv_recall_unsuitable` →
`cv_macro_f1` → `cv_precision_unsuitable` → `cv_accuracy` → `SKOR_KESEDERHANAAN`).

| Eksperimen | Model | CV recall Unsuitable | CV macro-F1 | Akurasi uji | Macro-F1 uji | Recall "Unsuitable" |
|---|---|---:|---:|---:|---:|---:|
| E1 (12 fitur) | baseline mayoritas | 0,000 | 0,271 | 0,682 | 0,270 | 0,000 |
| E1 (12 fitur) | Logistic Regression | 0,964 | 0,923 | 0,912 | 0,887 | 1,000 |
| E1 (12 fitur) | **Random Forest (terpilih CV)** | **0,964** | **0,987** | **1,000** | **1,000** | **1,000** |
| E1 (12 fitur) | Gradient Boosting (HistGB) | 0,964 | 0,987 | 1,000 | 1,000 | 1,000 |
| E2 (tanpa EC, SAR) | Logistic Regression | 0,964 | 0,913 | 0,908 | 0,883 | 1,000 |
| E2 (tanpa EC, SAR) | Random Forest | 0,964 | 0,985 | 1,000 | 1,000 | 1,000 |
| E2 (tanpa EC, SAR) | Gradient Boosting (terpilih CV E2) | 0,964 | 0,987 | 1,000 | 1,000 | 1,000 |

Confusion matrix model aktif **Random Forest** (E1):
- **Cross-validation OOF (868 data latih)**: Suitable 189 benar (1 Moderately);
  Moderately 591 benar (2 Suitable, 1 Unsuitable); Unsuitable 81 benar (3 Moderately).
  `cv_precision_unsuitable = 0,988`, `cv_recall_unsuitable = 0,964`, `cv_accuracy = 0,992`.
- **Data uji (217 sampel)**: Suitable 48/48 benar; Moderately 148/148 benar;
  Unsuitable 21/21 benar (presisi Unsuitable 1,000, recall 1,000).

**Mengapa Random Forest terpilih**: pada CV data latih, `Random Forest` dan
`Gradient Boosting` sama-sama unggul (`cv_recall_unsuitable = 0,9643`,
`cv_macro_f1 = 0,9874`, `cv_precision_unsuitable = 0,9878`, `cv_accuracy = 0,9919`)
dibanding `Logistic Regression` (`cv_macro_f1 = 0,9231`), dan `Random Forest` menang
pada tie-breaker kesederhanaan model. Untuk menjaga kemampuan menjelaskan per
sampel tanpa mengorbankan pemilihan berbasis CV yang objektif, `src/predict.py`
menghitung kontribusi fitur model non-linear melalui sensitivitas peluang terhadap
median data latih.

**Temuan yang jujur**: membuang EC dan SAR (E2) tetap menghasilkan skor tinggi pada
model non-linear (`1,000` di uji, `0,985–0,987` di CV) dan hanya menurunkan
`Logistic Regression` sedikit (`0,887` ke `0,883`). Artinya sinyal salinitas dan
sodium sudah terbaca dari parameter lain, terutama TDS (~0,64 kali EC) dan ion
`Na/Ca/Mg`. Yang lebih penting: skor `1,000` di data uji bukan bukti keajaiban,
melainkan bukti bahwa label `CxSy` memang **fungsi deterministik** dari EC dan SAR.

**Pembanding Logistic Regression**: pada data uji, Logistic Regression mencatat
19 kesalahan pada kelas tengah (10 ditebak Suitable, 9 ditebak Unsuitable; presisi
Unsuitable 0,700, recall 1,000). Seluruh perbandingan tetap dicatat di `metrics.json`.

## Dokumen kerja (docs/)

| Berkas | Isi |
|---|---|
| `docs/00-proposal.md` | Proposal 1 halaman (Lampiran A panduan) |
| `docs/01-audit-dataset-lama.md` | Tahap 1: sumber asli, isi berkas, arti kelas, putusan |
| `docs/02-kandidat-dataset.md` | Tahap 2: tujuh kandidat, semuanya diperiksa dengan unduh |
| `docs/03-keputusan-dataset.md` | Tahap 3: tabel perbandingan dan alasan pemilihan |
| `docs/04-laporan.md` | Tahap 4-6: EDA, preprocessing, empat model, analisis kesalahan, uji |
| `docs/05-logbook.md` | Logbook harian, termasuk yang belum selesai |
| `docs/06-instrumen-uji-pengguna.md` | Instrumen 2 peserta dan tabel revisi |
| `docs/07-audit-dataset-telangana.md` | Audit final dataset Telangana: periode 2018-2020, EC 99,45%, 6 C / 89 S, RSC, MR |
| `docs/08-refleksi-dan-peer-assessment.md` | Lampiran B: template refleksi individu (200-300 kata) & peer assessment |
| `docs/AquaCheck-Presentasi.pptx` | Deck maksimal 8 slide untuk UAS |
| `docs/AquaCheck-Presentasi.pdf` | Versi PDF deck |
| `notebooks/AquaCheck_Eksperimen.ipynb` | Notebook eksperimen lengkap (EDA, CV 4 model, E1/E2, evaluasi) |

## Struktur

```
data/kualitas_air_telangana.csv         data mentah (dari water_data 1.xlsx, 1.090 baris)
data/kualitas_air_telangana_final.csv   dataset final teraudit (1.085 baris, dasar latih ulang)
data_aquacheck_berlabel.csv             dataset ringkas berlabel siap latih (1.085 baris)
src/data.py                       pemuatan, pemetaan target, ringkasan
src/model.py                      latih, evaluasi, tulis metrics.json
src/predict.py                    muat model, prediksi, penjelasan pemicu
src/validate.py                   validasi input (batas fisik vs statistik)
src/scenarios.py                  6 skenario uji dengan jawaban tersembunyi
src/usertest.py                   pencatatan uji pengguna ke CSV anonim
src/paths.py                      satu titik lokasi berkas (portabel)
src/history.py                    simpan, baca, cari, ekspor riwayat prediksi
src/ui.py                         CSS, hero, kartu, kotak hasil, panel
app.py                            6 halaman: Beranda, Prediksi, Analisis,
                                  Riwayat, Evaluasi Model, Tentang
tests/test_app.py                 9 tes validasi, anti-leakage, dan prediksi
tests/test_history.py             6 tes riwayat (simpan, cari, ekspor, hapus)
notebooks/AquaCheck_Eksperimen.ipynb   notebook eksperimen & visualisasi EDA
models/model.joblib               pipeline siap pakai + ambang zona ragu
metrics.json                      semua angka yang ditampilkan aplikasi
```

## Menjalankan

```bash
python -m venv venv
venv/bin/pip install -r requirements.txt     # Windows: venv\Scripts\pip
venv/bin/python -m src.model                 # latih + tulis metrics.json
venv/bin/python -m pytest tests/ -q          # 15 tes
venv/bin/streamlit run app.py                # http://localhost:8501
```

Versi daring: https://air.pantaikito.site

## Enam halaman (navigasi kiri)

1. **Beranda**, hero, tiga angka ringkasan (1.085 sampel, 12 parameter, 3 kategori),
   ringkasan dataset dan model aktif, sebaran kategori dari `metrics.json`.
2. **Prediksi**, formulir 12 parameter dengan satuan dan petunjuk, hasil tiga
   kemungkinan plus zona ragu, peluang tiap kategori, penjelasan pemicu dengan
   grafik, unggah CSV, unduh hasil. Setiap prediksi tersimpan ke Riwayat.
3. **Analisis**, tiga grafik yang masing-masing menjawab satu pertanyaan, plus
   posisi pengukuran terakhir pengguna.
4. **Riwayat**, semua prediksi tersimpan lokal (`history.csv`), dengan pencarian,
   saringan kategori, unduh CSV, dan hapus semua (pakai konfirmasi).
5. **Evaluasi Model**, empat kartu metrik **hanya untuk model aktif**, tabel
   perbandingan dengan kolom status (AKTIF / pembanding), confusion matrix,
   analisis kesalahan model aktif, alasan pemilihan model, pentingnya fitur.
6. **Tentang**, sumber data, definisi label, metode, batasan, versi, tim.

## Mode Uji Pengguna

Aktifkan di sidebar: pilih ID peserta dan skenario, muat sampel (jawaban tidak
ditampilkan), lalu catat keputusan peserta. Tercatat ke `usertest_log.csv`:
waktu, peserta, skenario, durasi, pilihan, prediksi model, benar/tidak.
Tidak ada data pribadi. Hapus berkas itu sebelum uji sesungguhnya.

## Keputusan desain

- **Zona ragu** (ambang 0,9644 = kuantil 15% keyakinan out-of-fold CV di data latih
  `random_forest`, bukan data uji) daripada memaksa jawaban tegas. Di bawah ambang
  tersebut, aplikasi menyarankan uji laboratorium.
- **Batas fisik vs statistik** dipisah: nilai mustahil ditolak, nilai di luar
  kebiasaan hanya diberi peringatan, karena air tercemar berat justru ada di sana.
- **Pipeline** dipakai saat prediksi, tidak ada penskalaan ulang manual.

## Keterbatasan

- Data berasal dari **air tanah Telangana, India** (pra-monsun **2018, 2019, dan 2020**),
  **bukan air sungai Indonesia**; belum tentu mewakili air irigasi di Indonesia.
  Dataset publik Indonesia yang memuat EC dan SAR hanya 58 sampel, jadi tidak memenuhi
  syarat ratusan sampel.
- Target tiga kategori adalah **pengelompokan buatan kelompok** atas kelas `CxSy`
  bawaan dataset, dan label `CxSy` sendiri diturunkan dari EC dan SAR (kecocokan
  EC 99,45% dengan 6 ketidaksesuaian; SAR terhadap ambang tetap 91,80% dengan 89
  ketidaksesuaian), sehingga model sebagian mereproduksi aturan standar. Selisih E1
  dan E2 mengukur besarannya.
- Kelas Unsuitable hanya 105 baris (9,7%), lebih mudah berubah daripada kelas lain.
- Aplikasi tidak mengukur apa pun; ia menafsirkan angka yang dimasukkan.
- Uji pengguna dengan 2 peserta berstatus simulasi.
- Bukan sertifikasi kelayakan.

## Dokumentasi penggunaan AI

Isi tabel sendiri: tahap, prompt ringkas, keluaran yang dipakai, verifikasi yang
dilakukan. Jangan dikosongkan.