# Logbook AquaCheck

Diisi berdasarkan pekerjaan yang benar-benar dijalankan. Tanggal mengikuti waktu
kerja nyata, bukan rencana. Kalau satu hari dipakai untuk beberapa kegiatan,
tulisannya digabung.

**Anggota Kelompok (wajib diisi sebelum pengumpulan sesuai Lampiran A):**
- Anggota 1 (Data & Masalah): `[Isi Nama / NPM]`
- Anggota 2 (Model & Evaluasi): `[Isi Nama / NPM]`
- Anggota 3 (Produk & Pengguna): `[Isi Nama / NPM]`

## 17 Desember 2026

| Kegiatan | Hasil terukur |
|---|---|
| Membangun proyek `pa-ml-id` (data loader, model, predict, validate, scenarios, tests) | 6 tes lulus |
| Melatih dataset Jawa Timur, target biner layak/tidak | CV macro-F1 0,643; uji 0,659 |
| Menyusun DESIGN.md dan tampilan antarmuka | palet terukur, kontras dicek per pasangan |
| Deploy ke `air.pantaikito.site` | halaman 200 |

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

| Kegiatan | Hasil terukur | Nama / NPM |
|---|---|---|
| Perbaiki seleksi model agar murni berbasis 5-fold StratifiedKFold CV tanpa data uji, cegah leakage `KOLOM_TERLARANG`, latih ulang `model.joblib` & `metrics.json` | `Random Forest` terpilih lewat CV (`cv_recall_unsuitable 0,9643`, `cv_macro_f1 0,9874`, `ambang_ragu 0,9644`); `test_macro_f1 1,0000` | `[Isi Nama / NPM]` |
| Perbarui integrasi `src/predict.py` (cache `mtime` & sensitivitas non-linear) serta `app.py` (6 halaman mengikuti model aktif) | 15/15 tes `pytest` lulus; 6 halaman `AppTest` Streamlit lulus tanpa galat | `[Isi Nama / NPM]` |
| Susun notebook eksperimen, proposal 1 halaman, template refleksi/peer assessment, sinkronisasi laporan & deck maksimal 8 slide | `notebooks/AquaCheck_Eksperimen.ipynb`, `00-proposal.md`, `08-refleksi-dan-peer-assessment.md`, `04-laporan.md`, `AquaCheck-Presentasi.pptx` (8 slide) | `[Isi Nama / NPM]` |

## Yang belum selesai (harus dikerjakan kelompok)

| Pekerjaan | Status |
|---|---|
| Uji pengguna dengan 2 peserta nyata | **belum**, instrumen sudah siap di `06-instrumen-uji-pengguna.md` |
| Minimal 1 revisi berdasarkan temuan peserta | **belum**, menunggu hasil uji |
| Isi nama dan NPM anggota di tab Tentang, Proposal, dan Logbook | belum, masih placeholder |
| Isi refleksi individu (200–300 kata/anggota) & Peer Assessment | belum, template tersedia di `08-refleksi-dan-peer-assessment.md` |
| Isi tabel penggunaan AI & verifikasinya di README / laporan | belum |
| Rekam presentasi / latihan tanya jawab | belum |

## Aturan pengisian berikutnya

- Satu baris per kegiatan, dengan angka hasil, bukan "sudah dikerjakan".
- Kalau gagal, tulis gagalnya dan apa yang dicoba berikutnya.
- Jangan menulis kegiatan yang tidak dijalankan hanya supaya logbook terlihat penuh.