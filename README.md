# AquaCheck

Cek kondisi air untuk irigasi.

**Project Akhir Machine Learning** — Program Studi Informatika, Fakultas Teknik, Universitas Bengkulu (2026)

### Anggota Kelompok 4
* **Atikah Putri Utami** (`G1A024027`) — Data & Masalah
* **Aulia Afdal Hafidzah** (`G1A024029`) — Model & Evaluasi
* **Ali Akbar Bermano** (`G1A024041`) — Produk, Sistem & Pengguna

**Dosen Pengampu:** Ir. Arie Vatresia, S.T., M.T.I., Ph.D., IPM.

---

Dashboard prototipe yang menilai kelayakan air untuk irigasi tanaman,
menyebut parameter pemicu, dan menolak menjawab ketika model tidak yakin.
Model dilatih dari data air tanah Telangana, India (bukan air sungai Indonesia).

**Ini perkiraan berbasis data, bukan sertifikasi.** Keputusan penting tetap perlu
uji laboratorium.

## Sumber data

Gabungan dua dataset publik Kaggle berlisensi **CC0 Public Domain** (33 distrik
Telangana, India, periode **2018, 2019, dan 2020**; **bukan air sungai Indonesia**):

1. **Pra-monsun** (`sadiyazubair`, `water_data 1.xlsx`): 1.090 baris → **1.085** bersih (`data/kualitas_air_telangana_final.csv`, audit di `docs/07-audit-dataset-telangana.md`).
2. **Pasca-monsun** (`sivapriyagarladinne`, 3 berkas musiman): 1.106 baris → **1.101** bersih (`data/kualitas_air_telangana_post_final.csv`, audit di `docs/09-audit-gabungan-pasca-monsun.md`).

- **Total gabungan:** **2.186 baris bersih**, 0 duplikat (`data/kualitas_air_telangana_gabungan_final.csv` dan `data_aquacheck_berlabel.csv`).
- **Rentang data melebar di 11 dari 12 fitur** (mis. `E.C` `102–5.560` → **`102–9.499 µS/cm`**, `TDS` `65–3.558` → **`65–6.079 mg/L`**, `pH` `6,66–10,59` → **`6,11–10,59`**, `Unsuitable` `105` → **`241` baris**).
- 12 fitur: pH, EC, TDS, SAR, Na, Ca, Mg (tujuh wajib) plus K, Cl, HCO3, CO3, SO4.
- Satuan: EC dalam uS/cm, TDS dan kation/anion utama dalam mg/L, `CO3` dan `HCO3` dalam mg/L sebagai CaCO3 (ekivalen 50, terverifikasi lewat audit RSC dan CBE: pra 0,76%, pasca 0,64%), T.H dan RSC dalam meq/L.
- Label bawaan: kelas **CxSy** (USDA/USSL) serta `Classification.1` berbasis RSC (`P.S.`, `MR`, `U.S.`).

Catatan mengapa bukan data Indonesia: dataset publik Indonesia yang memuat EC,
SAR, dan ion lengkap hanya 58 sampel (Semarang PANGAEA 862987, Surabaya-Lamongan
Mendeley h9wtdgms8m), tidak memenuhi syarat ratusan sampel. Dataset Indonesia
yang berisi 213 baris (Jawa Timur) tidak mengukur EC maupun ion, sehingga lima
dari tujuh fitur wajib tidak ada.

## Definisi target

Tiga tingkat target (`Suitable`, `Moderately Suitable`, `Unsuitable`) adalah
**pengelompokan buatan kelompok** yang diturunkan secara eksplisit dari label
bawaan USSL `CxSy` di `src/data.py`:

| Target | Aturan USSL | Jumlah (gabungan 2.186) |
|---|---|---|
| Suitable | C1/C2 dengan S1/S2 | 489 (22,4%) |
| Moderately Suitable | C3S1 sampai C3S3, serta C1/C2 dengan S3 | 1.456 (66,6%) |
| Unsuitable | C4 apa pun, S4, atau C3S4 | 241 (11,0%) |

## Hasil nyata (dataset gabungan 2.186 baris)

Data uji 438 baris (20% dari 2.186), dipisah sebelum preprocessing dan tidak
pernah dipakai untuk memilih model maupun ambang. Seleksi model murni memakai
5-fold `StratifiedKFold` CV pada 1.748 data latih (`cv_macro_f1` →
`cv_recall_unsuitable` → `cv_precision_unsuitable` → `cv_accuracy` → `SKOR_KESEDERHANAAN`).

| Eksperimen | Model | CV recall Unsuitable | CV macro-F1 | Akurasi uji | Macro-F1 uji | Recall "Unsuitable" |
|---|---|---:|---:|---:|---:|---:|
| E1 (12 fitur) | baseline mayoritas | 0,000 | 0,267 | 0,667 | 0,267 | 0,000 |
| E1 (12 fitur) | Logistic Regression | 0,979 | 0,927 | 0,938 | 0,920 | 0,979 |
| E1 (12 fitur) | **Random Forest (terpilih CV)** | 0,974 | **0,993** | **0,995** | **0,992** | 0,958 |
| E1 (12 fitur) | Gradient Boosting (HistGB) | 0,969 | 0,992 | 0,989 | 0,979 | 0,896 |
| E2 (tanpa EC, SAR) | Logistic Regression | 0,979 | 0,922 | 0,934 | 0,916 | 0,958 |
| E2 (tanpa EC, SAR) | **Random Forest (terpilih CV E2)** | 0,979 | **0,994** | **0,995** | **0,992** | 0,958 |
| E2 (tanpa EC, SAR) | Gradient Boosting | 0,969 | 0,992 | 0,991 | 0,983 | 0,917 |
| E3 (kronologis 2018–2019 → 2020) | Logistic Regression | — | — | 0,930 | 0,911 | 1,000 |
| E3 (kronologis 2018–2019 → 2020) | Random Forest | — | — | **0,999** | **0,999** | 1,000 |
| E4 (lintas musim pra → pasca) | Logistic Regression | — | — | 0,933 | 0,914 | 0,963 |
| E4 (lintas musim pra → pasca) | Random Forest | — | — | **0,997** | **0,996** | **0,978** |
| E4 (lintas musim pasca → pra) | Logistic Regression | — | — | 0,936 | 0,916 | 0,971 |
| E4 (lintas musim pasca → pra) | Random Forest | — | — | **0,996** | **0,994** | 0,971 |

**Revisi kriteria seleksi CV berbasis bukti**: urutan seleksi di `src/model.py`
diubah dari recall-first menjadi **`cv_macro_f1 → cv_recall_unsuitable →
cv_precision_unsuitable → cv_accuracy → SKOR_KESEDERHANAAN`**. Sebelum revisi,
aturan recall-first memilih `Logistic Regression` hanya karena unggul **1 sampel**
`Unsuitable` di CV (`189/193` vs `188/193`), namun menimbulkan **96 vs 8 kesalahan
CV** (termasuk 50 alarm palsu `Unsuitable` dan 38 `Moderately → Suitable`).
Dengan prioritas `cv_macro_f1`, **`Random Forest`** terpilih otomatis
(`ambang_ragu = 0,9760`, kuantil 15% OOF latih) dengan kesalahan hanya **8 di CV**,
**2 di uji E1**, **1 di E3 kronologis**, dan **3 di E4 `pra → pasca`**.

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
| `docs/09-audit-gabungan-pasca-monsun.md` | Audit pasca-monsun (CO3, RSC, CBE, typo `pH='8..05'`) & penggabungan 2.186 baris |
| `docs/Laporan_Akhir_AquaCheck_Kelompok_4.docx` | Laporan kelompok 8 halaman format Word (2.186 baris, E1–E4, 5 grafik, 13 tabel, RF aktif) |
| `docs/Laporan_Akhir_AquaCheck_Kelompok_4.pdf` | Versi PDF laporan kelompok 8 halaman |
| `docs/AquaCheck-Presentasi.pptx` | Deck 8 slide untuk UAS (2.186 baris, E1–E4, RF aktif) |
| `docs/AquaCheck-Presentasi.pdf` | Versi PDF deck 8 slide |
| `notebooks/AquaCheck_Eksperimen.ipynb` | Notebook eksperimen lengkap (2.186 baris, EDA, E1–E4, CV error) |

## Struktur

```text
data/kualitas_air_telangana.csv               data mentah pra-monsun (1.090 baris)
data/kualitas_air_telangana_final.csv         dataset pra-monsun teraudit (1.085 baris)
data/telangana_post_monsoon/                  data mentah pasca-monsun (1.106 baris, 3 CSV)
data/kualitas_air_telangana_post_final.csv    dataset pasca-monsun teraudit (1.101 baris)
data/kualitas_air_telangana_gabungan_final.csv  dataset gabungan teraudit (2.186 baris, dasar latih)
data/audit_gabungan.json                      ringkasan audit otomatis gabungan
data_aquacheck_berlabel.csv                   dataset ringkas berlabel gabungan (2.186 baris)
src/prepare_gabungan.py                       skrip penyeragaman, audit CxSy/RSC/CBE, & penggabungan
src/data.py                       pemuatan, pemetaan target, ringkasan
src/model.py                      latih, evaluasi (E1-E4), tulis metrics.json
src/predict.py                    muat model, prediksi, penjelasan pemicu
src/validate.py                   validasi input (batas fisik vs statistik)
src/scenarios.py                  6 skenario uji dengan jawaban tersembunyi
src/usertest.py                   pencatatan uji pengguna ke CSV anonim
src/paths.py                      satu titik lokasi berkas (portabel)
src/history.py                    simpan, baca, cari, ekspor riwayat prediksi
src/ui.py                         CSS, hero, kartu, kotak hasil, panel
app.py                            6 halaman: Beranda, Prediksi, Analisis,
                                  Riwayat, Evaluasi Model, Tentang
tests/test_app.py                 9 tes validasi, anti-leakage, E3, dan prediksi
tests/test_history.py             6 tes riwayat (simpan, cari, ekspor, hapus)
tests/test_usertest.py            4 tes skenario, ringkasan efektivitas, dan AppTest 6 halaman
notebooks/AquaCheck_Eksperimen.ipynb   notebook eksperimen & visualisasi EDA
models/model.joblib               pipeline siap pakai + ambang zona ragu
metrics.json                      semua angka yang ditampilkan aplikasi
```

## Menjalankan

```bash
git clone [https://github.com/tikakukeko/PROJECT_AKHIR_MACHINE_LEARNING_KELOMPOK_4.git](https://github.com/tikakukeko/PROJECT_AKHIR_MACHINE_LEARNING_KELOMPOK_4.git)
cd PROJECT_AKHIR_MACHINE_LEARNING_KELOMPOK_4

python -m venv venv
venv/bin/pip install -r requirements.txt     # Windows: venv\Scripts\pip
venv/bin/python -m src.model                 # latih + tulis metrics.json
venv/bin/python -m pytest tests/ -v          # 19 tes (termasuk AppTest 6 halaman)
venv/bin/streamlit run app.py                # http://localhost:8501
```

Versi daring: https://air.pantaikito.site

## Enam halaman (navigasi kiri)

1. **Beranda**, hero, tiga angka ringkasan (2.186 sampel, 12 parameter, 3 kategori),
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

Aktifkan di sidebar: pilih ID peserta (`P01`, `P02`) dan skenario (`S1`–`S6`), klik
**Muat sampel skenario** (otomatis mengisi 12 input di halaman Prediksi tanpa
menampilkan jawaban benar), lalu catat keputusan peserta. Tercatat ke
`usertest_log.csv`: waktu, peserta, skenario, durasi (detik), pilihan, prediksi
model, benar/tidak. Panel sidebar otomatis menampilkan **ringkasan efektivitas awal**
(ketepatan keputusan, rata-rata durasi), tombol **Unduh log uji (CSV)**, dan
**Reset log uji**. Tidak ada data pribadi. Reset log sebelum uji sesungguhnya.

## Keputusan desain

- **Zona ragu** (ambang 0,9760 = kuantil 15% keyakinan out-of-fold CV di data latih
  `random_forest` pada dataset gabungan 2.186 baris, bukan data uji) daripada
  memaksa jawaban tegas. Di bawah ambang tersebut, aplikasi menyarankan uji laboratorium.
- **Batas fisik vs statistik** dipisah: nilai mustahil ditolak, nilai di luar
  kebiasaan hanya diberi peringatan, karena air tercemar berat justru ada di sana.
- **Pipeline** dipakai saat prediksi, tidak ada penskalaan ulang manual.

## Keterbatasan

- Data berasal dari **air tanah Telangana, India** (pra & pasca-monsun **2018, 2019, dan 2020**),
  **bukan air sungai Indonesia**; belum tentu mewakili air irigasi di Indonesia.
  Dataset publik Indonesia yang memuat EC dan SAR hanya 58 sampel, jadi tidak memenuhi
  syarat ratusan sampel.
- Target tiga kategori adalah **pengelompokan buatan kelompok** atas kelas `CxSy`
  bawaan dataset, dan label `CxSy` sendiri diturunkan dari EC (pra 99,45%; pasca 99,64%)
  dan SAR terhadap ambang tetap (pra 91,80%; pasca 94,28%), sehingga model sebagian
  mereproduksi aturan standar. Selisih E1 dan E2 mengukur besarannya.
- Kelas Unsuitable hanya 241 baris (11,0%), lebih kecil daripada kelas lain.
- Aplikasi tidak mengukur apa pun; ia menafsirkan angka yang dimasukkan.
- Uji pengguna dengan 2 peserta berstatus simulasi.
- Bukan sertifikasi kelayakan.

## Dokumentasi penggunaan AI

Sesuai ketentuan panduan (*AI generatif diperbolehkan sebagai pendukung; cantumkan penggunaan AI dan verifikasi hasilnya*), berikut ringkasan penggunaan AI yang tercatat dan terverifikasi pada proyek ini (tambahkan baris lain bila ada sesi AI tambahan pada 17–18 Desember):

| Tahap | Alat AI | Ringkasan bantuan / prompt | Keluaran yang dipakai | Verifikasi yang dilakukan |
|---|---|---|---|---|
| Audit kesesuaian panduan & identitas tim | Antigravity | Memeriksa seluruh repositori terhadap `Panduan_Project_Akhir_Machine_Learning.pdf` serta mengisi nama, NPM, dan peran 3 anggota. | Daftar celah kepatuhan panduan & pembaruan identitas di `app.py`, `DESIGN.md`, `00-proposal.md`, `05-logbook.md`, `08-refleksi-dan-peer-assessment.md`. | Pengecekan silang manual per butir panduan, `git diff`, dan `py_compile`. |
| Perbaikan anti-leakage, validasi kronologis E3 & Mode Uji Pengguna | Antigravity | Memperbaiki kekurangan teknis Bagian 4: median/p05–p95 khusus dari `Xtr`, validasi kronologis E3 (`2018–2019 → 2020`), perbaikan callback Mode Uji Pengguna, fungsi efektivitas `src/usertest.py`, dan pengecekan tipe. | Pembaruan `src/model.py`, `src/usertest.py`, `src/history.py`, `src/data.py`, `src/scenarios.py`, `app.py`, `tests/test_usertest.py`, `models/model.joblib`, `metrics.json`. | Eksekusi nyata `python -m src.model`, **19/19 tes `pytest` lulus** (termasuk `AppTest` 6 halaman), dan **`0 errors` pada Pyrefly**. |
| Penyusunan draf laporan Word/PDF & deck 8 slide | Antigravity | Menyelaraskan format penulisan dengan contoh `laporan_uas_daa_ra_ie.pdf` dan struktur Panduan ML serta menyusun deck 8 slide berbasis angka `metrics.json`. | `docs/Laporan_Akhir_AquaCheck_Kelompok_4.docx/.pdf`, `docs/AquaCheck-Presentasi.pptx/.pdf`, grafik 300 DPI dari data & `metrics.json`. | Pemeriksaan silang seluruh angka terhadap `metrics.json` dan inspeksi visual halaman PDF/slide; hasil uji pengguna nyata & refleksi individu tidak dikarang. |
