# Tahap 3c. Audit Pasca-Monsun & Penggabungan Dataset Telangana (2018–2020)

Dokumen ini mencatat pengunduhan, penyeragaman skema, audit hidrokimia (`CxSy`,
`RSC`, `CBE`), serta penggabungan dataset **Telangana pasca-monsun 2018–2020**
dengan dataset pra-monsun teraudit (`docs/07-audit-dataset-telangana.md`).

Seluruh angka dihitung langsung oleh `python -m src.prepare_gabungan` dan
disimpan pada `data/audit_gabungan.json`.

## 1. Sumber Data Tambahan

- **Nama dataset:** *Water Quality Data [Telangana Groundwater]* (Kaggle)
- **Pengunggah:** Siva Priya Garladinne (`sivapriyagarladinne`)
- **Tautan:** https://www.kaggle.com/datasets/sivapriyagarladinne/telangana-post-monsoon-ground-water-quality-data
- **Lisensi:** CC0 Public Domain
- **Berkas mentah (disimpan utuh di `data/telangana_post_monsoon/`):**
  - `ground_water_quality_2018_post.csv` — 374 baris
  - `ground_water_quality_2019_post.csv` — 364 baris
  - `ground_water_quality_2020_post.csv` — 368 baris
  - **Total mentah:** **1.106 baris** (33 distrik identik dengan pra-monsun).

## 2. Penyeragaman Skema & Pembersihan

- **Berkas 2019** memakai nama kolom berbeda: `EC` → `E.C`, `CO_-2` → `CO3`,
  `HCO_ -` → `HCO3`, `Cl -` → `Cl`, `F -` → `F`, `NO3-` → `NO3`, `SO4-2` → `SO4`,
  `Na+` → `Na`, `K+` → `K`, `Ca+2` → `Ca`, `Mg+2` → `Mg`.
- **Berkas 2020** memuat 1 kolom kosong tambahan (`Unnamed: 8`, 368 NaN) yang dibuang.
- **Typo nilai fitur:** 1 sel `pH` pada 2020 (`PEDDAPALLY`, `sno=269`, `C2S1`)
  bertulis `'8..05'`. Dikonversi ke `NaN` lalu **dibuang** (tidak ditebak diam-diam).
- **4 baris label kotor (`OG` / `O.G`) dibuang:**
  - 2019 `sno=279` (`RANGAREDDY`, `E.C=5560`, `SAR=18,98`, `OG`)
  - 2019 `sno=288` (`RANGAREDDY`, `E.C=5510`, `SAR=23,32`, `OG`)
  - 2020 `sno=183` (`NAGARKURNOOL`, `E.C=5457`, `SAR=10,88`, `O.G`)
  - 2020 `sno=215` (`NALGONDA`, `E.C=5988`, `SAR=8,87`, `O.G`)
- **Total baris pasca-monsun bersih:** **1.101** (`2018`: 374, `2019`: 362, `2020`: 365), **0 duplikat**.
- **Nilai `CO3` kosong pada 2019 (160 baris):** diverifikasi terhadap kolom
  `RSC  meq  / L` sumber dengan asumsi `CO3 = 0,0` dan rumus `/50`:
  **159 / 160 baris cocok `< 0,0001 meq/L`** (median selisih `0,000000`,
  selisih maksimum `0,002467 meq/L`). Berdasarkan bukti ini, 160 nilai kosong
  tersebut diisi `0,0`.

## 3. Hasil Audit Hidrokimia Pasca-Monsun (`n = 1.101`)

| Pemeriksaan | Hasil |
|---|---|
| Kecocokan kelas C terhadap `E.C` | **1.097 / 1.101 (99,64%)** — 4 tidak cocok (2 tepat di batas `E.C=2250`, 2 anomali 2018: `MEDAK E.C=2070` & `RANGAREDDY E.C=955`) |
| Kecocokan kelas S terhadap ambang tetap `SAR` | **1.038 / 1.101 (94,28%)** — 63 tidak cocok (`S2→S1`: 45, `S3→S2`: 9, `S4→S3`: 4, `S4→S2`: 2, `S1→S2`: 2, `S3→S1`: 1) |
| Audit `RSC` rumus `/50` (`CaCO3`) vs sumber | **1.088 / 1.101 cocok `< 1e-4`**, median beda `0,000000` (11 baris beda `≥ 0,01`) |
| Audit `RSC` rumus ion bebas (`/30`, `/61`) | **1.100 / 1.101 berbeda `≥ 0,01`**, median beda `1,0098 meq/L` |
| Audit `|CBE|%` dengan ekivalen `/50` (`CaCO3`) | Median **`0,64%`**, **1.071 / 1.101 (97,3%) lolos QC `≤ 5%`** |
| Audit `|CBE|%` dengan ion bebas (`/30`, `/61`) | Median **`4,97%`**, hanya **562 / 1.101 (51,0%) lolos QC `≤ 5%`** |
| `Classification.1` (RSC) final | `P.S.` = 979, `U.S.` = 73, `MR` = 49 (sudah seragam, tidak ada `M.R`) |

Kesimpulan audit satuan **konsisten** dengan dataset pra-monsun: `CO3` dan `HCO3`
berunit **mg/L sebagai CaCO3 (ekivalen 50)**.

## 4. Ringkasan Penggabungan & Perluasan Rentang Data

- **Pra-monsun:** 1.085 baris bersih (`2018`: 372, `2019`: 360, `2020`: 353)
- **Pasca-monsun:** 1.101 baris bersih (`2018`: 374, `2019`: 362, `2020`: 365)
- **Total gabungan:** **2.186 baris bersih** (`2018`: 746, `2019`: 722, `2020`: 718), **0 duplikat**, **irisan 33 / 33 distrik identik**.
- **Sebaran target (pengelompokan buatan kelompok atas `CxSy`):**
  - `Suitable`: 238 → **489 baris (22,4%)**
  - `Moderately Suitable`: 742 → **1.456 baris (66,6%)**
  - `Unsuitable`: 105 → **241 baris (11,0%)** (+130% sampel kelas kritis!)
- **Kelas langka bertambah:** `C3S4` naik dari 1 → **2** baris; muncul kelas baru **`C2S2` (1)**; `C4S4` naik 9 → **16**; `C4S3` naik 8 → **13**.
- **Sebelas dari 12 fitur melebar rentangnya:**

| Fitur | Rentang Pra-Monsun | Rentang Gabungan (Pra + Pasca) | Status |
|---|---|---|---|
| `pH` | `6,66 – 10,59` | **`6,11 – 10,59`** | Melebar |
| `E.C` (µS/cm) | `102,0 – 5.560,0` | **`102,0 – 9.499,0`** | **Melebar (+71% maks)** |
| `TDS` (mg/L) | `65,28 – 3.558,4` | **`65,28 – 6.079,36`** | **Melebar (+71% maks)** |
| `SAR` | `0,232 – 31,08` | **`0,181 – 31,435`** | Melebar |
| `Na` (mg/L) | `6,0 – 733,411` | **`5,076 – 748,1`** | Melebar |
| `Ca` (mg/L) | `8,0 – 496,0` | **`1,2 – 640,0`** | Melebar |
| `Mg` (mg/L) | `4,862 – 252,824` | **`4,862 – 457,028`** | Melebar |
| `K` (mg/L) | `0,18 – 224,2` | **`0,07 – 354,6`** | Melebar |
| `Cl` (mg/L) | `10,0 – 1.610,0` | **`10,0 – 2.480,0`** | Melebar |
| `HCO3` (mg/L) | `10,132 – 1.017,159` | **`10,132 – 1.070,0`** | Melebar |
| `CO3` (mg/L) | `0,0 – 200,0` | `0,0 – 200,0` | Tetap |
| `SO4` (mg/L) | `3,0 – 527,0` | **`1,0 – 860,0`** | Melebar |

## 5. Berkas Keluaran

- `data/kualitas_air_telangana_post_final.csv` (1.101 baris pasca-monsun teraudit)
- `data/kualitas_air_telangana_gabungan_final.csv` (2.186 baris gabungan — sumber latih `src/data.py`)
- `data_aquacheck_berlabel.csv` (2.186 baris ringkas berlabel)
- `data/audit_gabungan.json` (log angka audit terstruktur)
