"""Pemuatan data kualitas air irigasi, Telangana (India).

Sumber: Kaggle "Telangana Ground Water Quality Data" (Sadiya Zubair),
berkas water_data 1.xlsx, 1.090 baris air tanah (groundwater) pra-monsun
periode 2018, 2019, dan 2020 dari 33 distrik di Telangana, India (bukan air
sungai Indonesia). Lisensi CC0 Public Domain.

Alasan pemilihan, setelah kandidat lain diperiksa satu per satu:

- Fitur wajib lengkap: pH, E.C (salinitas), TDS, SAR, Na, Ca, Mg, ditambah
  K, Cl, HCO3, CO3, SO4, NO3, F, T.H, RSC. Satuan: EC dalam uS/cm, TDS dan ion
  utama dalam mg/L, CO3 dan HCO3 dalam mg/L sebagai CaCO3 (ekivalen 50,
  terverifikasi lewat audit RSC dan neraca muatan ion), T.H dan RSC dalam meq/L.
- Label bawaan memakai klasifikasi USDA/USSL (CxSy), standar penilaian air
  irigasi dari salinitas (C1-C4) dan sodium (S1-S4). Pada pemeriksaan ulang:
  kelas C cocok 99,45% (1.079/1.085; 6 ketidaksesuaian) dan kelas S terhadap
  ambang tetap SAR cocok 91,80% (996/1.085; 89 ketidaksesuaian). Penulisan
  MR/M.R pada Classification.1 telah diseragamkan menjadi MR pada dataset final.
- Dataset publik Indonesia yang memuat EC, SAR, dan ion lengkap hanya berisi
  58 sampel (Semarang PANGAEA 862987; Surabaya-Lamongan Mendeley h9wtdgms8m),
  tidak memenuhi syarat ratusan sampai ribuan sampel. Dataset Indonesia yang
  berisi ratusan sampel (Jawa Timur, 213 baris) tidak mengukur EC maupun ion,
  sehingga lima dari tujuh fitur wajib tidak ada.

Pemetaan CxSy ke target tiga tingkat (pengelompokan buatan kelompok):

    Suitable              C1/C2 dengan S1/S2     -> 238 baris (21,9%)
    Moderately Suitable   C3S1..C3S3, C1/C2S3    -> 742 baris (68,4%)
    Unsuitable            C4 apa pun, S4, C3S4   -> 105 baris ( 9,7%)

Lima baris berlabel kotor (OG, O.G, BELOW THE GRAPH, satu kosong) dibuang.
Dataset final tersimpan di data/kualitas_air_telangana_final.csv dan
data_aquacheck_berlabel.csv; rincian audit ada di docs/07-audit-dataset-telangana.md.
"""
import pandas as pd

from .paths import DATA_DIR

DATA_MENTAH = str(DATA_DIR / "kualitas_air_telangana.csv")
DATA = str(DATA_DIR / "kualitas_air_telangana_final.csv")

# Tujuh fitur wajib yang diminta, plus ion pendukung.
FITUR_WAJIB = ["pH", "E.C", "TDS", "SAR", "Na", "Ca", "Mg"]
FITUR_TAMBAHAN = ["K", "Cl", "HCO3", "CO3", "SO4"]
FITUR = FITUR_WAJIB + FITUR_TAMBAHAN

SATUAN = {"pH": "tanpa satuan", "E.C": "uS/cm", "TDS": "mg/L", "SAR": "tanpa satuan",
          "Na": "mg/L", "Ca": "mg/L", "Mg": "mg/L", "K": "mg/L", "Cl": "mg/L",
          "HCO3": "mg/L", "CO3": "mg/L", "SO4": "mg/L"}

NAMA_AWAM = {
    "pH": "keasaman (pH)",
    "E.C": "salinitas / daya hantar listrik (EC)",
    "TDS": "padatan terlarut (TDS)",
    "SAR": "rasio sodium (SAR)",
    "Na": "natrium",
    "Ca": "kalsium",
    "Mg": "magnesium",
    "K": "kalium",
    "Cl": "klorida",
    "HCO3": "bikarbonat",
    "CO3": "karbonat",
    "SO4": "sulfat",
}

PERTANYAAN = {
    "pH": "Tingkat keasaman air. Air normal berada di sekitar 7.",
    "E.C": "Kemampuan air menghantarkan listrik. Makin tinggi, makin banyak garam terlarut.",
    "TDS": "Jumlah zat terlarut. Pada data ini sekitar 0,64 kali nilai EC.",
    "SAR": "Perbandingan natrium terhadap kalsium dan magnesium. Makin tinggi, makin merusak struktur tanah.",
    "Na": "Natrium, ion yang paling merusak struktur tanah bila berlebih.",
    "Ca": "Kalsium, menjaga struktur tanah tetap gembur.",
    "Mg": "Magnesium.",
    "K": "Kalium. Unsur hara, tetapi berlebih bisa mengganggu penyerapan.",
    "Cl": "Klorida. Nilai tinggi bisa meracuni tanaman sensitif.",
    "HCO3": "Bikarbonat, berpengaruh pada keseimbangan karbonat tanah.",
    "CO3": "Karbonat.",
    "SO4": "Sulfat.",
}

LABEL = {
    "suitable": "Suitable (layak)",
    "moderately_suitable": "Moderately Suitable (cukup layak)",
    "unsuitable": "Unsuitable (tidak layak)",
}
URUTAN_KELAS = ["suitable", "moderately_suitable", "unsuitable"]


def tingkat(c):
    """CxSy ke tiga tingkat. Aturan eksplisit, mengikuti batas kelas USSL."""
    if not isinstance(c, str):
        return None
    c = c.strip().upper()
    if len(c) < 3 or c[0] != "C" or c[2] != "S":
        return None
    cc, sc = c[:2], c[2:]
    if cc == "C4" or sc == "S4":
        return "unsuitable"
    if cc in ("C1", "C2") and sc in ("S1", "S2"):
        return "suitable"
    return "moderately_suitable"


def muat_data(path=DATA):
    """Baca CSV, petakan label, buang baris tanpa label atau tanpa fitur."""
    df = pd.read_csv(path)
    df.columns = [c.strip() for c in df.columns]
    df["target"] = df["Classification"].apply(tingkat)
    df = df[df["target"].notna()].copy()
    for f in FITUR:
        df[f] = pd.to_numeric(df[f], errors="coerce")
    # Baris tanpa fitur dibuang; jumlahnya dilaporkan, bukan diisi diam-diam.
    df = df.dropna(subset=FITUR).reset_index(drop=True)
    return df


def ringkas(df):
    """Ringkasan yang dipakai halaman Eksplorasi Data dan laporan."""
    return {
        "n_baris": int(len(df)),
        "sebaran_target": {k: int((df["target"] == k).sum()) for k in URUTAN_KELAS},
        "sebaran_kelas_cxsy": {str(k): int(v) for k, v in
                               df["Classification"].astype(str).str.strip()
                               .value_counts().items()},
        "median": {f: round(float(df[f].median()), 3) for f in FITUR},
        "min": {f: round(float(df[f].min()), 3) for f in FITUR},
        "max": {f: round(float(df[f].max()), 3) for f in FITUR},
        "p05": {f: round(float(df[f].quantile(0.05)), 3) for f in FITUR},
        "p95": {f: round(float(df[f].quantile(0.95)), 3) for f in FITUR},
    }