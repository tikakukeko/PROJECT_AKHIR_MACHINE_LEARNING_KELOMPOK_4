# Tahap 3. Keputusan dataset final

## Tabel perbandingan sesuai kriteria kamu

| Kriteria | Dataset lama (Jawa Timur) | Dataset baru (Telangana pra-monsun) |
|---|---|---|
| Jumlah sampel | 213 | **1.090 mentah, 1.085 dipakai** |
| Parameter irigasi | 2 dari 7 (pH, TDS). EC, SAR, Na, Ca, Mg tidak ada | **7 dari 7**, plus K, Cl, HCO3, CO3, SO4 |
| Sumber data | Kaggle perorangan, deskripsi menyebut 3 titik di Jawa Timur tahun 2021 | Kaggle perorangan (Sadiya Zubair), CC0, **air tanah pra-monsun 2018, 2019, dan 2020** di 33 distrik Telangana, India (**bukan air sungai Indonesia**) |
| Label kelayakan | kelas 2-5, tidak tertulis dasarnya, dan bertentangan dengan kartu dataset | **CxSy USDA/USSL bawaan**, standar penilaian air irigasi |
| Satuan | tidak ditulis di berkas (harus disimpulkan) | EC µS/cm, TDS/ion mg/L (CO3 & HCO3 sebagai CaCO3 eq. 50), TH dan RSC meq/L |
| Bukti bukan fiktif | ada, lihat `01-audit-dataset-lama.md` | ada, lihat catatan di bawah |
| Kelemahan utama | tidak mengukur parameter irigasi, label tidak dapat dipertanggungjawabkan | **bukan air sungai/data Indonesia** (air tanah Telangana, India) |

## Keputusan: memakai Telangana pra-monsun

Alasannya bukan karena barisnya paling banyak, tetapi karena **labelnya yang paling
bisa dipertanggungjawabkan**:

1. Label bawaan memakai standar **USSL (CxSy)**, standar yang memang dipakai
   menilai air irigasi: salinitas C1-C4 dan sodium S1-S4.
2. Kelasnya bisa dihitung ulang dari fitur dan hasilnya cocok: kelas salinitas dari
   EC **99,45% cocok** (1.079/1.085, 6 ketidaksesuaian), kelas sodium dari SAR
   **91,80% cocok** terhadap ambang tetap SAR (996/1.085, 89 ketidaksesuaian karena
   kurva nomogram USSL bergantung pada EC serta 6 anomali data 2019). Rincian
   lengkap pemeriksaan ada di `07-audit-dataset-telangana.md`.
3. Tujuh parameter yang kamu minta semuanya tersedia, sehingga form aplikasi bisa
   benar-benar meminta pH, EC, TDS, SAR, Na, Ca, Mg.
4. Lisensinya **CC0 Public Domain**, tidak ambigu seperti dataset lama.
5. Ada bukti silang: dataset pasca-monsun dari **pengunggah berbeda** memuat
   **33 kabupaten yang sama (irisan 33 dari 33)**, sehingga lokasi dan rentang
   nilainya bukan karangan satu orang.

## Yang kita korbankan, dan cara menyebutkannya di laporan

**Asal data air tanah Telangana, India, bukan air sungai Indonesia.** Ini tidak bisa dihilangkan. Kalimat yang harus
dipakai di laporan dan saat presentasi:

> Dataset publik Indonesia yang memuat EC, SAR, dan ion lengkap (Semarang dan
> Surabaya-Lamongan) hanya berisi 58 sampel, sehingga tidak memenuhi syarat ratusan
> sampel. Karena kesesuaian parameter dan validitas label lebih penting daripada
> asal data, kami memakai dataset Telangana yang berlabel USSL, dan mencatat bahwa
> generalisasi ke air Indonesia adalah keterbatasan penelitian ini.

Kalau dosen menuntut data Indonesia, opsi yang tersedia hanya:
**Semarang 58 sampel** (EC dan ion lengkap, DOI lembaga, tetapi label harus disusun
sendiri dan syarat "ratusan sampel" gugur).

## Aturan label tiga kategori (pengelompokan buatan kelompok)

Target tiga kategori (`Suitable`, `Moderately Suitable`, `Unsuitable`) merupakan
**pengelompokan buatan kelompok** yang memetakan 10 kelas bawaan `CxSy` USSL
untuk menyederhanakan keputusan aplikasi:

```
Suitable              = C1/C2 dan S1/S2
Unsuitable            = C4 apa pun, atau S4, atau C3S4
Moderately Suitable   = sisanya (C3S1..C3S3, serta C1/C2 dengan S3)
```

Hasil pada 1.085 baris: **Suitable 238 (21,9%), Moderately Suitable 742 (68,4%),
Unsuitable 105 (9,7%)**.

Alasan C3S4 masuk Unsuitable walaupun kelas salinitasnya C3: C3S4 berarti air
sedang-asin **dan** sangat sodik. Sodium tinggi merusak struktur tanah, dan itu
tidak bisa diperbaiki dengan drainase biasa. Kalau dosen bertanya, jawabannya ada
di baris ini.

Lima baris berlabel kotor (`OG`, `OG`, `O.G`, `BELOW THE GRAPH`, satu kosong)
dibuang: 1.090 menjadi 1.085 (372 baris 2018, 360 baris 2019, 353 baris 2020).
Penulisan `M.R` (3 baris) dan `MR` (48 baris) pada `Classification.1` diseragamkan
menjadi `MR` (51 baris), dan hasil audit serta dataset final disimpan ke
`data/kualitas_air_telangana_final.csv`, `data_aquacheck_berlabel.csv`, serta
`docs/07-audit-dataset-telangana.md` sebagai dasar pelatihan ulang model.