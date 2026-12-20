"""Pemuatan data kualitas air irigasi, Telangana (India) — pra & pasca-monsun.

Sumber gabungan (2.196 mentah -> 2.186 bersih, 33 distrik identik, CC0 Public Domain):
1. Pra-monsun 2018-2020: Kaggle "Telangana Ground Water Quality Data"
   (sadiyazubair, water_data 1.xlsx), 1.090 mentah -> 1.085 bersih.
2. Pasca-monsun 2018-2020: Kaggle "Water Quality Data [Telangana Groundwater]"
   (sivapriyagarladinne), 1.106 mentah -> 1.101 bersih.

Kedua dataset adalah air tanah (groundwater) Telangana, India (bukan air sungai
Indonesia). Penggabungan menggandakan sampel serta memperluas rentang 11 dari 12
fitur (mis. EC dari maks 5.560 menjadi 9.499 uS/cm; Unsuitable dari 105 menjadi
241 baris). Audit penyeragaman dan hidrokimia (CxSy, RSC, CBE) dilakukan oleh
`src/prepare_gabungan.py` dan tersimpan di `data/audit_gabungan.json`.

Pemetaan CxSy ke target tiga tingkat (pengelompokan buatan kelompok):

    Suitable              C1/C2 dengan S1/S2     ->   489 baris (22,4%)
    Moderately Suitable   C3S1..C3S3, C1/C2S3    -> 1.456 baris (66,6%)
    Unsuitable            C4 apa pun, S4, C3S4   ->   241 baris (11,0%)
"""
import pandas as pd

from .paths import DATA_DIR

DATA_MENTAH = str(DATA_DIR / "kualitas_air_telangana.csv")
DATA_PRA = str(DATA_DIR / "kualitas_air_telangana_final.csv")
DATA_PASCA = str(DATA_DIR / "kualitas_air_telangana_post_final.csv")
DATA = str(DATA_DIR / "kualitas_air_telangana_gabungan_final.csv")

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


def muat_data(path=DATA) -> pd.DataFrame:
    """Baca CSV, petakan label, buang baris tanpa label atau tanpa fitur."""
    df: pd.DataFrame = pd.read_csv(path)
    df.columns = [c.strip() for c in df.columns]
    df["target"] = df["Classification"].apply(tingkat)
    df = pd.DataFrame(df.loc[df["target"].notna()]).copy()
    for f in FITUR:
        df[f] = pd.to_numeric(df[f], errors="coerce")
    # Baris tanpa fitur dibuang; jumlahnya dilaporkan, bukan diisi diam-diam.
    df = df.dropna(subset=FITUR).reset_index(drop=True)
    return df


def ringkas(df: pd.DataFrame):
    """Ringkasan yang dipakai halaman Eksplorasi Data dan laporan."""
    sebaran_target = {k: int((df["target"] == k).to_numpy().sum()) for k in URUTAN_KELAS}
    med = pd.Series(df[FITUR].median())
    mn = pd.Series(df[FITUR].min())
    mx = pd.Series(df[FITUR].max())
    p05 = pd.Series(df[FITUR].quantile(0.05))
    p95 = pd.Series(df[FITUR].quantile(0.95))
    return {
        "n_baris": len(df),
        "sebaran_target": sebaran_target,
        "sebaran_kelas_cxsy": {str(k): int(v) for k, v in
                               df["Classification"].astype(str).str.strip()
                               .value_counts().items()},
        "median": {f: round(float(med[f]), 3) for f in FITUR},
        "min": {f: round(float(mn[f]), 3) for f in FITUR},
        "max": {f: round(float(mx[f]), 3) for f in FITUR},
        "p05": {f: round(float(p05[f]), 3) for f in FITUR},
        "p95": {f: round(float(p95[f]), 3) for f in FITUR},
    }