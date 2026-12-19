# Tahap 2. Kandidat dataset pembanding (semua diperiksa dengan unduh, bukan dari kartu)

Kata kunci pencarian yang dipakai: *irrigation water quality dataset*,
*irrigation water suitability dataset*, *water quality for agriculture dataset*,
ditambah pencarian khusus EC/SAR di repositori (Kaggle, Mendeley, PANGAEA, Zenodo).

Tujuh kandidat, semuanya dibuka dan dihitung ulang isinya:

| # | Dataset | Baris | Fitur irigasi wajib (pH, EC, TDS, SAR, Na, Ca, Mg) | Label | Lisensi / DOI | Asal |
|---|---|---|---|---|---|---|
| 1 | Kualitas Air Jawa Timur (`prasetyawidiharsa`) | 213 | **2 dari 7** (pH, TDS saja) | kelas 2-5, dasar tidak tertulis | "Other", isi kosong | Indonesia |
| 2 | Semarang (`PANGAEA 862987`, Putranto dkk.) | **58** | 7 dari 7 (SAR dihitung dari Na/Ca/Mg) | tidak ada | DOI lembaga | Indonesia |
| 3 | Surabaya-Lamongan (`Mendeley h9wtdgms8m`) | **58** | EC + ion tersedia | tidak ada | DOI lembaga | Indonesia |
| 4 | Karnal, Haryana (`Mendeley fkh2tttwjv.1`) | **127** (59 pra + 68 pasca monsun) | 7 dari 7 | tidak ada (hanya indeks SAR, Na%, MH, RSC) | DOI lembaga, peneliti universitas | India |
| 5 | Telangana pra-monsun (`sadiyazubair`) | **1.090** (2018-2020) | 7 dari 7, plus K/Cl/HCO3/CO3/SO4 | **CxSy USDA/USSL** (bawaan) | **CC0** | India (air tanah) |
| 6 | Telangana pasca-monsun (`sivapriyagarladinne`) | **1.106** (374+364+368) | 7 dari 7 | CxSy bawaan | **CC0** | India |
| 7 | Hydrochemical Irrigation Dataset (`commcollabs`) | 8.631 | 7 dari 7 | ada skor kelayakan | CC0 | tidak jelas |

## Catatan pemeriksaan per kandidat

**1. Jawa Timur.** Rincian lengkap ada di `01-audit-dataset-lama.md`. Dua dari
tujuh fitur wajib, label tidak berdasar standar irigasi, lisensi kosong.

**2. Semarang.** Sumber resmi (PANGAEA, DOI 10.1594/PANGAEA.862987), hidrokimia
lengkap termasuk EC dan ion utama. Tetapi hanya **58 baris**, dan **tidak ada kolom
label** sehingga kelas harus disusun sendiri dari ambang USSL.

**3. Surabaya-Lamongan.** DOI 10.17632/h9wtdgms8m.2, **58 sampel**, berkas
berukuran ratusan MB (141-634 MB), tanpa label.

**4. Karnal.** Mendeley 10.17632/fkh2tttwjv.1, peneliti universitas, 11 sheet,
**127 sampel** (59 pra-monsun + 68 pasca-monsun). Sudah memuat SAR, Na%, magnesium
hazard, RSC yang dihitung penulisnya. **Tidak ada kolom kelas**, jadi label harus
dihitung dari indeks. Jumlah sampel kurang dari syarat "ratusan sampai ribuan"
kalau dihitung ketat.

**5. Telangana pra-monsun.** 1.090 baris dari periode **2018, 2019, dan 2020**
(374 + 362 + 354 baris), 12 fitur yang semuanya relevan, label bawaan
**CxSy (USDA/USSL)** yaitu standar penilaian air irigasi dari salinitas (C1-C4)
dan sodium (S1-S4). Lisensi **CC0 Public Domain**. Kelemahan: data berasal dari
**air tanah Telangana, India**, **bukan air sungai Indonesia**.

**6. Telangana pasca-monsun.** Pengunggah berbeda (Siva Priya Garladinne), tiga
berkas musiman, total 1.106 baris, **33 kabupaten yang sama** dengan kandidat 5
(irisan 33 dari 33). Bagus sebagai bukti silang bahwa lokasinya nyata. Kelemahan:
nama kolom tidak seragam antar tahun (`EC` vs `E.C`, `Na+` vs `Na`) sehingga harus
diseragamkan dulu sebelum digabung.

**7. Hydrochemical Irrigation Dataset.** 8.631 baris dan CC0, terlihat paling
menarik dari jumlah. **Ditolak** karena provenance-nya lemah: diunggah 29 September
2026, baru **4 unduhan**, pengunggah tanpa institusi, deskripsi berbunyi "dataset
*developed for* comprehensive hydrochemical profiling" tanpa menyebut lokasi
pengukuran, lembaga, atau penelitian asal, dan sebagian kolom ekor tidak bernama.
Dataset sebesar itu tanpa jejak penelitian tidak boleh dipakai untuk klaim
"bukan data fiktif".

## Yang tidak lolos seleksi awal

- **Water Potability** (Kaggle): labelnya kelayakan **minum**, bukan irigasi.
- **Portal open data provinsi** (data.go.id dan mirror-nya): isinya indeks
  (IKA) atau parameter agregat per tahun, bukan baris per sampel dengan label.
- **Zenodo record 5156911 / API zenodo.org**: API menjawab 403 dari host ini dan
  tidak ada mirror yang bisa diverifikasi, jadi tidak dipakai.