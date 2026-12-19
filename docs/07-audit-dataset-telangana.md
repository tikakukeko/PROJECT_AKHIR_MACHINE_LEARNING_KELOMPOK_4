# Tahap 3b. Catatan Audit Final Dataset Telangana

Berkas ini mencatat hasil pemeriksaan ulang menyeluruh terhadap dataset sumber
`data/kualitas_air_telangana.csv` sebagai dasar pembentukan dataset final
(`data/kualitas_air_telangana_final.csv` dan `data_aquacheck_berlabel.csv`) untuk
pelatihan ulang model.

Seluruh angka di bawah ini dihitung langsung dari isi berkas CSV, bukan dari deskripsi
halaman Kaggle.

## 1. Asal data dan periode pengamatan

- **Sumber asli**: Kaggle *Telangana Ground Water Quality Data* (`sadiyazubair`,
  Sadiya Zubair), berkas `water_data 1.xlsx`, lisensi **CC0 Public Domain**.
- **Jenis dan lokasi air**: Data berasal dari **air tanah (*groundwater*) pra-monsun**
  pada 33 distrik di negara bagian **Telangana, India**, **bukan air sungai Indonesia**.
- **Periode dataset**: **2018, 2019, dan 2020** (tiga musim pra-monsun berturut-turut):

| Periode (`season` di data mentah) | Baris mentah | Dibuang (label kotor) | Baris final terpakai |
|---|---:|---:|---:|
| `premonsoon 2018` | 374 | 2 (baris 67 `OG`, baris 271 kosong) | **372** |
| `pre monsoon 2019` | 362 | 2 (baris 541 `BELOW THE GRAPH`, baris 650 `O.G`) | **360** |
| `Pre-monsoon 2020` | 354 | 1 (baris 803 `O.G`) | **353** |
| **Total** | **1.090** | **5** | **1.085** |

Penulisan kolom `season` diseragamkan di dataset final menjadi `premonsoon 2018`,
`premonsoon 2019`, dan `premonsoon 2020`, disertai kolom `tahun` (`2018`, `2019`, `2020`).

## 2. Pemeriksaan ulang kelas C (salinitas dari EC)

Aturan ambang standar USSL untuk kelas salinitas dari daya hantar listrik (`E.C`, µS/cm):

- `C1`: `< 250`
- `C2`: `250` sampai `< 750`
- `C3`: `750` sampai `2250` (inklusif)
- `C4`: `> 2250`

Hasil pemeriksaan ulang pada **1.085 baris valid**:

- **Cocok**: **1.079 / 1.085 = 99,45%** (angka dokumentasi sebelumnya `99,7%` dikoreksi
  menjadi `99,45%`; angka `99,7%` sebelumnya muncul apabila 3 baris tepat di batas
  `EC = 2250` dimasukkan ke `C4`, yaitu `1.082 / 1.085 = 99,72%`).
- **Tidak cocok**: **6 baris**, terdiri atas 3 baris tepat di batas `2250` dan 3 baris
  anomali pelabelan non-batas:

| Baris CSV mentah | `sno` | Distrik | Periode | `E.C` (µS/cm) | Label asli | Kelas C asli | Kelas C aturan | Catatan |
|---:|---:|---|---|---:|---|---|---|---|
| 33 | 33 | HYDERABAD | 2018 | 828 | `C4S2` | `C4` | `C3` | Anomali non-batas |
| 79 | 79 | KAMAREDDY | 2018 | 1.350 | `C4S2` | `C4` | `C3` | Anomali non-batas |
| 546 | 176 | NAGARKURNOOL | 2019 | 2.250 | `C4S1` | `C4` | `C3` | Tepat di batas `2250` |
| 554 | 184 | NAGARKURNOOL | 2019 | 2.250 | `C4S1` | `C4` | `C3` | Tepat di batas `2250` |
| 728 | 366 | YADADRI | 2019 | 2.250 | `C4S1` | `C4` | `C3` | Tepat di batas `2250` |
| 949 | 234 | NIRMAL | 2020 | 616 | `C3S1` | `C3` | `C2` | Anomali non-batas |

## 3. Pemeriksaan ulang kelas S (bahaya sodium dari SAR)

Jika dibandingkan terhadap ambang tetap `SAR` (`S1 < 10`, `S2: 10–<18`, `S3: 18–26`,
`S4 > 26`):

- **Cocok**: **996 / 1.085 = 91,80%**
- **Tidak cocok**: **89 baris** (28 baris di 2018, 31 baris di 2019, 30 baris di 2020).

Rincian 89 ketidaksesuaian (`kelas S asli` vs `ambang tetap SAR`):

| Perpindahan (`Asli → Ambang tetap`) | Jumlah | Keterangan |
|---|---:|---|
| `S2 → S1` | 63 | `SAR < 10` tetapi `E.C` tinggi (828–5.560 µS/cm) |
| `S3 → S2` | 7 | `SAR` 10–18 pada `E.C` tinggi |
| `S4 → S3` | 5 | `SAR` 18–26 pada `E.C` tinggi |
| `S4 → S2` | 4 | `SAR` 10–18 pada `E.C` tinggi |
| `S3 → S1` | 4 | `SAR < 10` (3,56–9,13) pada `E.C` tinggi |
| `S1 → S2` | 6 | `SAR >= 10` (10,02–15,55) tetapi dilabeli `S1` (anomali data 2019) |
| **Total** | **89** | |

**Penyebab utama 83 dari 89 perbedaan**: label `Classification` pada dataset sumber
berasal dari pembacaan **nomogram/diagram USSL (Richards, 1954)**—terbukti dari 4 baris
kotor yang secara harfiah tertulis `OG` / `O.G` (*Out of Graph*) dan `BELOW THE GRAPH`.
Pada diagram USSL klasik, garis batas `S1–S4` miring ke bawah seiring naiknya `E.C`,
sehingga air dengan salinitas tinggi masuk kategori sodium lebih tinggi meskipun nilai
`SAR`-nya di bawah ambang tetap 10/18/26. Sebaliknya, **6 baris `S1` dengan `SAR >= 10`**
pada periode 2019 (baris 447 KAMAREDDY; baris 562, 567, 583, 585 NALGONDA; baris 606
NIRMAL) merupakan anomali pelabelan pada data sumber.

## 4. Penelusuran perbedaan nilai RSC asli dan perhitungan ulang dari ion

Kolom `RSC  meq  / L` di dataset mentah dibandingkan dengan rumus buku teks berbasis ion
bebas:

$$\text{RSC}_{\text{ion}} = \left(\frac{\text{CO}_3}{30} + \frac{\text{HCO}_3}{61}\right) - \left(\frac{\text{Ca}}{20} + \frac{\text{Mg}}{12{,}16}\right)$$

Hasil perbandingan pada **1.085 baris valid** (dan 1.089 baris non-kosong di berkas mentah):

- **1.078 dari 1.085 baris valid** (1.082 dari 1.089 baris non-kosong) berbeda lebih dari
  `0,01 meq/L` dari $\text{RSC}_{\text{ion}}$ (median selisih **0,84 meq/L**, rata-rata
  **0,86 meq/L**, maksimum **3,56 meq/L** pada 1.085 baris valid; **6,56 meq/L** jika
  memasukkan 4 baris berlabel kotor). Perbedaan ini mengubah **67 label** pada
  `Classification.1` jika memakai $\text{RSC}_{\text{ion}}$.
- **Penelusuran rumus sumber**: kolom `RSC  meq  / L` dihitung sumber dengan rumus:

$$\text{RSC}_{\text{sumber}} = \frac{\text{CO}_3 + \text{HCO}_3}{50} - \left(\frac{\text{Ca}}{20} + \frac{\text{Mg}}{12{,}16}\right)$$

  Rumus ini cocok dengan `RSC  meq  / L` hingga selisih `< 0,0001 meq/L` pada
  **1.072 dari 1.085 baris valid** (**1.076 dari 1.089 baris non-kosong**).
- **Bukti neraca muatan ion (*Charge Balance Error*, `|CBE|%` pada 1.089 baris)**:
  - Jika `CO3` dan `HCO3` dibagi bobot ekivalen `50` (satuan **mg/L sebagai CaCO3**):
    median `|CBE|` = **0,76%**, dan **1.069 / 1.089 (98,2%)** sampel lolos batas QC `<= 5%`.
  - Jika `CO3` dan `HCO3` dianggap ion bebas (dibagi `30` dan `61`): median `|CBE|`
    melonjak menjadi **4,58%**, dan hanya **609 / 1.089** sampel yang lolos `<= 5%`.
- **Kesimpulan**: kolom `CO3` dan `HCO3` pada dataset Telangana dicatat dalam **mg/L
  sebagai CaCO3** (bobot ekivalen 50, konvensi titrasi alkalinitas laboratorium di India),
  bukan mg/L ion bebas `CO3^2-` dan `HCO3^-`. Karena itu `RSC  meq  / L` asli dari sumber
  konsisten dengan neraca muatan data, dan `RSC` tidak dipakai sebagai fitur model.
- **9 pengecualian kecil** terhadap rumus `/50` (`|selisih| >= 0,01 meq/L`):
  - **5 baris** dengan nilai batas deteksi `Mg = 5,0 mg/L` (baris 44, 168, 356 tahun 2018;
    baris 400, 488 tahun 2019) di mana `RSC` asli dihitung tanpa `Mg` (selisih `+0,411 meq/L`).
  - **3 baris** tahun 2018 (baris 31 `CO3=40`, baris 35 `CO3=60`, baris 253 `CO3=20`) di
    mana `CO3` tidak terjumlahkan dalam `RSC` asli (selisih `-0,796; -1,194; -0,398 meq/L`).
  - **1 baris** tahun 2020 (baris 841, selisih `+0,400 meq/L`). Selain itu, pada baris
    1055 (`Pre-monsoon 2020`), kolom `T.H` tertulis `184,93` (seharusnya `239,93` dari
    `Ca=32, Mg=38,896`), tetapi `RSC` aslinya (`1,0013`) tetap cocok dengan rumus ion `/50`.

## 5. Penyeragaman penulisan `MR` dan `M.R`

Kolom `Classification.1` (klasifikasi berdasarkan RSC: `P.S.` = *Potentially Safe*,
`MR`/`M.R` = *Marginal*, `U.S.` = *Unsuitable*) di berkas mentah memiliki penulisan yang
tidak seragam:

- Di `data/kualitas_air_telangana.csv` (1.090 baris): `P.S.` = 967, `U.S.` = 71,
  `MR` = 48, `M.R` = **3**, kosong = 1 (baris 271).
- Di dataset final (`data/kualitas_air_telangana_final.csv` dan kolom
  `Classification_RSC` di `data_aquacheck_berlabel.csv`, 1.085 baris bersih): seluruh
  `M.R` diseragamkan menjadi **`MR`**, sehingga sebarannya menjadi:
  - `P.S.`: **964** (`RSC < 1,25 meq/L`)
  - `MR`: **51** (`1,25 <= RSC <= 2,5 meq/L`)
  - `U.S.`: **70** (`RSC > 2,5 meq/L`)

## 6. Target tiga kategori sebagai pengelompokan buatan kelompok

Dataset sumber hanya menyediakan label kelas `CxSy` (10 kombinasi di data bersih: `C3S1`
706, `C2S1` 229, `C4S1` 51, `C4S2` 36, `C3S2` 32, `C1S1` 9, `C4S4` 9, `C4S3` 8, `C3S3` 4,
`C3S4` 1) serta `Classification.1` berbasis RSC.

**Target tiga kategori** yang dipakai untuk melatih model (`suitable`, `moderately_suitable`,
`unsuitable`) **bukan kolom bawaan dataset**, melainkan **pengelompokan buatan kelompok**
yang diturunkan secara deterministik dari `Classification` (`CxSy`) melalui fungsi
`tingkat()` di `src/data.py`:

| Target buatan kelompok | Aturan pengelompokan dari `CxSy` | Jumlah (dari 1.085) |
|---|---|---:|
| `suitable` | `C1`/`C2` dengan `S1`/`S2` | 238 (21,9%) |
| `moderately_suitable` | `C3S1`–`C3S3`, serta `C1`/`C2` dengan `S3` | 742 (68,4%) |
| `unsuitable` | `C4` apa pun, `S4` apa pun, atau `C3S4` | 105 (9,7%) |

## 7. Berkas final sebagai dasar pelatihan ulang model

- **Arsip mentah (tidak diubah)**: `data/kualitas_air_telangana.csv` (1.090 baris).
- **Dataset final penuh (untuk pelatihan ulang `src/model.py`)**:
  `data/kualitas_air_telangana_final.csv` (1.085 baris bersih, 30 kolom: 28 kolom asli
  dengan `season` dan `Classification.1` `MR` yang telah diseragamkan + kolom `tahun`
  dan `target`).
- **Dataset ringkas berlabel (fitur + label)**: `data_aquacheck_berlabel.csv` (1.085 baris,
  kolom `tahun`, `season`, 12 fitur model, `RSC_meq_L`, `Classification`,
  `Classification_RSC`, dan `target`).
- **Catatan audit**: berkas ini (`docs/07-audit-dataset-telangana.md`).
