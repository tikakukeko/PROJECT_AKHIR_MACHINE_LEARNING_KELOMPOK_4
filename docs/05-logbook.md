# Logbook AquaCheck

Diisi berdasarkan pekerjaan yang benar-benar dijalankan. Tanggal mengikuti waktu
kerja nyata, bukan rencana. Kalau satu hari dipakai untuk beberapa kegiatan,
tulisannya digabung.

**Anggota Kelompok (wajib diisi sebelum pengumpulan sesuai Lampiran A):**
- Anggota 1 (Data & Masalah): Atikah Putri Utami (`G1A024027`)
- Anggota 2 (Model & Evaluasi): Aulia Afdal Hafidzah (`G1A024029`)
- Anggota 3 (Produk, Sistem & Pengguna): Ali Akbar Bermano (`G1A024041`)

## 17 Desember 2026

| Kegiatan | Hasil terukur | Bukti / Tautan |
|---|---|---|
| Membangun proyek `pa-ml-id` (data loader, model, predict, validate, scenarios, tests) | 6 tes lulus | `src/`, `tests/test_app.py`, commit `b372884` |
| Melatih dataset Jawa Timur, target biner layak/tidak | CV macro-F1 0,643; uji 0,659 | `docs/01-audit-dataset-lama.md` |
| Menyusun DESIGN.md dan tampilan antarmuka | palet terukur, kontras dicek per pasangan | `DESIGN.md`, `src/ui.py` |
| Deploy ke `air.pantaikito.site` | halaman 200 | `pa-ml-id-air.service` |

## 18 Desember 2026, sesi audit

| Waktu | Kegiatan | Hasil |
|---|---|---|
| pagi | Audit dataset lama Jawa Timur: unduh ulang `8FPP21.csv`, hitung ulang isi | 213 baris, 0 kosong, 0 duplikat, kelas 2/3/4/5 = 3/126/71/13, kartu dataset menyebut 1-4 |
| pagi | Cek arti label dan dasar target | tidak berdasar standar irigasi; 5 dari 7 fitur wajib tidak ada (EC, SAR, Na, Ca, Mg) |
| pagi | Korelasi parameter dengan kelas | DO -0,775; TDS 0,739; COD 0,504; BOD 0,488; TSS 0,081 |
| siang | Cari kandidat dataset pembanding (Kaggle, Mendeley, PANGAEA) | 7 kandidat, semuanya diunduh dan dihitung ulang |
| siang | Periksa Semarang (PANGAEA 862987) | 58 baris, EC + ion lengkap, tanpa label |
| siang | Periksa Surabaya-Lamongan (Mendeley h9wtdgms8m) | 58 sampel, berkas 141-634 MB, tanpa label |
| siang | Periksa Karnal (Mendeley fkh2tttwjv.1) | 127 sampel (59 + 68), ada SAR/Na%/MH/RSC, tanpa kolom kelas |
| siang | Periksa Telangana pra-monsun dan pasca-monsun | 1.090 dan 1.106 baris, label CxSy, CC0, 33 kabupaten sama |
| siang | Tolak Hydrochemical Irrigation Dataset | 8.631 baris tetapi 4 unduhan, tanpa institusi, kolom ekor tanpa nama |
| sore | Putuskan dataset final | Telangana pra-monsun, 1.085 baris dipakai |
| sore | Hitung ulang kelas C dan S dari fitur | C cocok 99,45% (1.079/1.085; 6 beda), S cocok 91,80% (996/1.085; 89 beda) |
| sore | Latih ulang dengan 3 algoritma + baseline dan tambah gradient boosting | lihat `metrics.json` (angka diambil dari eksekusi, bukan ditulis tangan) |
| sore | Sesuaikan situs: 12 kolom input, label Suitable/Moderately/Unsuitable, keterangan alat ukur | halaman 200, 6 tes lulus |

## 18 Desember 2026, sesi rombak tampilan

| Kegiatan | Hasil terukur |
|---|---|
| Tulis ulang DESIGN.md untuk arah baru (navy, biru air, putih, 6 halaman) | dial ENERGY 2 / RHYTHM 2 / MOTION 1, kontras tiap pasangan warna diukur |
| Ganti 4 tab + halaman pembuka menjadi 6 halaman bernavigasi | Beranda, Prediksi, Analisis, Riwayat, Evaluasi Model, Tentang |
| Tambah modul riwayat (`src/history.py`) dan halaman Riwayat | simpan, cari, saring, unduh CSV, hapus dengan konfirmasi |
| Perbaiki metrik yang tidak sesuai model aktif | kartu metrik dan analisis kesalahan kini dari baris LR: 19 dari 217 salah (sebelumnya menampilkan 0 dari RF) |
| Perbaiki urutan parameter di ponsel | 12 kolom dibagi per baris 3, urutan tetap pH, EC, TDS, SAR, ... |
| Perbaiki penjelasan pemicu saat nilai bawaan dipakai | tiga parameter tetap tampil dengan kalimat "pengaruhnya kecil", bukan halaman kosong |
| Uji | 12 tes lulus, halaman 200, overflow 0 di 390px, tombol buka rel 44x44 |

## 18 Desember 2026, sesi finalisasi audit dataset

| Kegiatan | Hasil terukur |
|---|---|
| Periksa periode dataset pada kolom `season` | 3 periode pra-monsun: **2018** (374 mentah → 372), **2019** (362 → 360), **2020** (354 → 353) |
| Audit ulang kecocokan kelas C dan S terhadap aturan USSL | C cocok **99,45%** (1.079/1.085; **6 ketidaksesuaian**: 3 di batas `EC=2250`, 3 anomali non-batas); S terhadap ambang tetap SAR cocok **91,80%** (996/1.085; **89 ketidaksesuaian**: 83 dipengaruhi kurva nomogram USSL bergantung EC, 6 anomali `S1` ber-SAR ≥ 10 pada 2019) |
| Telusuri perbedaan nilai RSC asli vs perhitungan ulang ion | 1.078/1.085 baris berbeda >0,01 dari rumus ion `/30` & `/61` (median 0,84 meq/L). Rumus `(CO3+HCO3)/50 - (Ca/20+Mg/12,16)` cocok <1e-4 di 1.072/1.085 baris; CBE median 0,76% (98,2% ≤ 5%) membuktikan `CO3`/`HCO3` berunit mg/L sebagai CaCO3 (eq. 50) |
| Seragamkan `M.R` dan `MR` pada `Classification.1` | 3 baris `M.R` diubah menjadi `MR` (total `MR` = 51, `P.S.` = 964, `U.S.` = 70) |
| Perjelas asal data & definisi target di dokumentasi dan kode | Dinyatakan bahwa data berasal dari air tanah Telangana, India (bukan air sungai Indonesia) dan target 3 kategori adalah pengelompokan buatan kelompok |
| Simpan dataset final dan catatan audit | Tersimpan `data/kualitas_air_telangana_final.csv`, `data_aquacheck_berlabel.csv`, dan `docs/07-audit-dataset-telangana.md`; `src/data.py` diarahkan ke dataset final |

## 19 Desember 2026, perbaikan seleksi CV & kelengkapan panduan

| Kegiatan | Hasil terukur | Nama / NPM | Bukti / Tautan |
|---|---|---|---|
| Perbaiki seleksi model agar murni berbasis 5-fold StratifiedKFold CV tanpa data uji, cegah leakage `KOLOM_TERLARANG`, latih ulang `model.joblib` & `metrics.json` | `Random Forest` terpilih lewat CV (`cv_recall_unsuitable 0,9643`, `cv_macro_f1 0,9874`, `ambang_ragu 0,9644`); `test_macro_f1 1,0000` | `[Isi Nama / NPM]` | `src/model.py`, `metrics.json`, commit `5d9ed85` |
| Perbarui integrasi `src/predict.py` (cache `mtime` & sensitivitas non-linear) serta `app.py` (6 halaman mengikuti model aktif) | 15/15 tes `pytest` lulus; 6 halaman `AppTest` Streamlit lulus tanpa galat | `[Isi Nama / NPM]` | `src/predict.py`, `app.py`, commit `5d9ed85` |
| Susun notebook eksperimen, proposal 1 halaman, template refleksi/peer assessment, sinkronisasi laporan | `notebooks/AquaCheck_Eksperimen.ipynb`, `00-proposal.md`, `08-refleksi-dan-peer-assessment.md`, `04-laporan.md` | `[Isi Nama / NPM]` | `notebooks/`, `docs/`, commit `5d9ed85` |

## 20 Desember 2026, perbaikan teknis Bagian 4, laporan Word/PDF & deck 8 slide

| Kegiatan | Hasil terukur | Nama / NPM | Bukti / Tautan |
|---|---|---|---|
| Perbaiki anti-leakage `median` dan batas `p05–p95` agar dihitung murni dari 868 data latih (`Xtr`), simpan 7 sampel kesalahan CV OOF, serta tambah validasi kronologis E3 (`2018–2019 → 2020`, 732 latih / 353 uji) di `src/model.py` dan latih ulang `model.joblib` & `metrics.json` | E1/E2 konsisten (`RF` terpilih CV `0,9874`); E3 kronologis `RF` akurasi `0,9972`, macro-F1 `0,9972`, recall Unsuitable `1,0000` (1 salah pada baris anomali #949 `EC=616`) | Ali Akbar Bermano (`G1A024041`) / Kelompok 4 | `src/model.py`, `metrics.json`, `models/model.joblib` |
| Perbaiki bug kritis Mode Uji Pengguna di `app.py` (callback `muat_skenario_cb` agar tidak crash `st.session_state["nav"]` dan mengisi 12 input `in_*`), lengkapi `src/usertest.py` dengan ringkasan efektivitas (`ringkas`, `ke_csv`, `hapus_semua`), tampilkan E3 + 7 kesalahan CV OOF di Evaluasi Model, serta perbaiki filter kategori kosong & tipe Python | **19/19 tes `pytest` lulus** (termasuk `tests/test_usertest.py` & `AppTest` 6 halaman + Mode Uji Pengguna) dan **`0 errors` Pyrefly** pada seluruh 14 file `.py` | Ali Akbar Bermano (`G1A024041`) / Kelompok 4 | `app.py`, `src/usertest.py`, `src/history.py`, `tests/test_usertest.py` |
| Sinkronkan notebook E3 & CV error, buat laporan 5–8 halaman (Word & PDF) mengikuti gaya `laporan_uas_daa_ra_ie.pdf` serta presentasi 8 slide (PPTX & PDF), dan lengkapi tabel transparansi AI | Notebook terekseskusi penuh, `Laporan_Akhir_AquaCheck_Kelompok_4.docx/.pdf` (6 halaman), `AquaCheck-Presentasi.pptx/.pdf` (8 slide) | Ali Akbar Bermano (`G1A024041`) / Kelompok 4 | `notebooks/AquaCheck_Eksperimen.ipynb`, `docs/Laporan_Akhir_AquaCheck_Kelompok_4.pdf`, `docs/AquaCheck-Presentasi.pdf` |
| Unduh Telangana pasca-monsun 2018–2020 (CC0), buat `src/prepare_gabungan.py` untuk penyeragaman skema & audit hidrokimia (`CO3` NaN 2019 = 0 terverifikasi RSC `/50` 159/160, CBE median 0,64%, 4 label kotor & 1 typo `pH='8..05'` dibuang), gabung dengan pra-monsun menjadi 2.186 baris, tambah uji lintas musim E4 (`pra ↔ pasca`), dan revisi urutan seleksi CV menjadi `cv_macro_f1 → cv_recall_unsuitable` | 1.085 → **2.186 baris** (0 duplikat, 33/33 distrik); 11/12 fitur melebar (`E.C` maks `5.560` → `9.499 µS/cm`; `Unsuitable` `105` → `241`); **`random_forest`** terpilih CV E1 (`cv_macro_f1 0,9932`, `cv_recU 0,9741`, `ambang_ragu 0,9760`, 8 salah CV / 2 salah uji); E3 `0,9986` (1/718); E4 `pra → pasca` `0,9973` (3/1.101); **19/19 `pytest` lulus**, **`0 errors` Pyrefly** | Ali Akbar Bermano (`G1A024041`) / Kelompok 4 | `src/prepare_gabungan.py`, `src/model.py`, `data/audit_gabungan.json`, `docs/09-audit-gabungan-pasca-monsun.md`, `metrics.json` |
| Sinkronkan notebook eksperimen, `docs/04-laporan.md`, 5 grafik 300 DPI, laporan Word/PDF (8 halaman penuh, 13 tabel), dan presentasi 8 slide (PPTX/PDF) ke dataset gabungan 2.186 baris + E1–E4 | Seluruh artefak sinkron dengan `metrics.json` terbaru (`random_forest` aktif, `ambang_ragu 0,9760`); laporan terverifikasi visual 8/8 halaman rapi | Ali Akbar Bermano (`G1A024041`) / Kelompok 4 | `notebooks/AquaCheck_Eksperimen.ipynb`, `docs/04-laporan.md`, `docs/Laporan_Akhir_AquaCheck_Kelompok_4.pdf`, `docs/AquaCheck-Presentasi.pdf` |

## Yang belum selesai (harus dikerjakan kelompok)

| Pekerjaan | Status |
|---|---|
| Uji pengguna dengan 2 peserta nyata | **belum**, instrumen sudah siap di `06-instrumen-uji-pengguna.md` |
| Minimal 1 revisi berdasarkan temuan peserta | **belum**, menunggu hasil uji |
| Isi nama dan NPM anggota di tab Tentang, Proposal, dan Logbook | sebagian (identitas & peran sudah diisi; kolom `Nama / NPM` pada 3 baris 19 Desember perlu dikonfirmasi per kontribusi nyata) |
| Isi refleksi individu (200–300 kata/anggota) & Peer Assessment | belum, template tersedia di `08-refleksi-dan-peer-assessment.md` |
| Isi tabel penggunaan AI & verifikasinya di README / laporan | selesai (tercatat di `README.md` & Lampiran Laporan; tambahkan baris sesi awal 17–18 Des bila diperlukan) |
| Rekam presentasi / latihan tanya jawab | belum |

## Aturan pengisian berikutnya

- Satu baris per kegiatan, dengan angka hasil, bukan "sudah dikerjakan".
- Kalau gagal, tulis gagalnya dan apa yang dicoba berikutnya.
- Jangan menulis kegiatan yang tidak dijalankan hanya supaya logbook terlihat penuh.