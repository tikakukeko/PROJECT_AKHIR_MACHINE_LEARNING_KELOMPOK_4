"""Penyeragaman, audit hidrokimia (CxSy, RSC, CBE), dan penggabungan dataset
Telangana pra-monsun (2018-2020) + pasca-monsun (2018-2020).

Berkas masukan (mentah, tidak diubah):
- data/kualitas_air_telangana_final.csv          (1.085 baris pra-monsun teraudit)
- data/telangana_post_monsoon/
    ground_water_quality_2018_post.csv           (374 baris)
    ground_water_quality_2019_post.csv           (364 baris)
    ground_water_quality_2020_post.csv           (368 baris)

Keluaran:
- data/kualitas_air_telangana_post_final.csv     (pasca-monsun bersih & teraudit)
- data/kualitas_air_telangana_gabungan_final.csv (gabungan pra + pasca-monsun)
- data_aquacheck_berlabel.csv                    (versi ringkas berlabel gabungan)
- data/audit_gabungan.json                       (ringkasan audit terukur)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from .data import FITUR, URUTAN_KELAS, tingkat
from .paths import DATA_DIR, ROOT

PRE_FINAL = DATA_DIR / "kualitas_air_telangana_final.csv"
POST_DIR = DATA_DIR / "telangana_post_monsoon"
POST_FILES = [
    ("ground_water_quality_2018_post.csv", 2018),
    ("ground_water_quality_2019_post.csv", 2019),
    ("ground_water_quality_2020_post.csv", 2020),
]

OUT_POST = DATA_DIR / "kualitas_air_telangana_post_final.csv"
OUT_GABUNGAN = DATA_DIR / "kualitas_air_telangana_gabungan_final.csv"
OUT_RINGKAS = ROOT / "data_aquacheck_berlabel.csv"
OUT_AUDIT = DATA_DIR / "audit_gabungan.json"

RENAME_POST = {
    "EC": "E.C",
    "CO_-2": "CO3",
    "HCO_ -": "HCO3",
    "Cl -": "Cl",
    "F -": "F",
    "NO3-": "NO3",
    "SO4-2": "SO4",
    "Na+": "Na",
    "K+": "K",
    "Ca+2": "Ca",
    "Mg+2": "Mg",
}


def _kelas_c_ec(ec: float) -> str:
    if ec < 250:
        return "C1"
    if ec < 750:
        return "C2"
    if ec <= 2250:
        return "C3"
    return "C4"


def _kelas_s_sar(sar: float) -> str:
    if sar < 10:
        return "S1"
    if sar < 18:
        return "S2"
    if sar <= 26:
        return "S3"
    return "S4"


def _valid_cxsy(val: Any) -> bool:
    if not isinstance(val, str):
        return False
    c = val.strip().upper()
    return len(c) == 4 and c[0] == "C" and c[2] == "S" and c[1] in "1234" and c[3] in "1234"


def _seragamkan_rsc_cls(val: Any) -> str:
    if pd.isna(val):
        return ""
    s = str(val).strip()
    if s.upper() in ("M.R", "MR", "M.R."):
        return "MR"
    if s.upper() in ("P.S", "P.S."):
        return "P.S."
    if s.upper() in ("U.S", "U.S."):
        return "U.S."
    return s


def _muat_dan_seragamkan_post() -> tuple[pd.DataFrame, dict[str, Any]]:
    frames: list[pd.DataFrame] = []
    info_file: list[dict[str, Any]] = []
    for fname, tahun in POST_FILES:
        path = POST_DIR / fname
        df = pd.read_csv(path)
        df = df.drop(columns=[c for c in df.columns if c.startswith("Unnamed:")])
        df.columns = [c.strip() for c in df.columns]
        kol_asli = list(df.columns)
        df = df.rename(columns=RENAME_POST)
        df.columns = [c.strip() for c in df.columns]
        df["tahun"] = tahun
        df["season"] = f"postmonsoon {tahun}"
        df["musim"] = "pasca"
        df["sumber_data"] = "telangana_post_monsoon"
        df["temp_id"] = np.nan
        frames.append(df)
        info_file.append({
            "berkas": fname,
            "tahun": tahun,
            "baris_mentah": len(df),
            "kolom_asli": kol_asli,
            "kolom_kosong_gt0": {k: int(v) for k, v in df.isna().sum().items() if v > 0 and k != "temp_id"},
        })

    post = pd.concat(frames, ignore_index=True)

    # Konversi numerik untuk seluruh kolom kimia
    kol_num = FITUR + ["F", "NO3", "T.H", "RSC  meq  / L", "gwl", "lat_gis", "long_gis"]
    non_num: dict[str, list[str]] = {}
    for col in kol_num:
        if col not in post.columns:
            continue
        coerced = pd.to_numeric(post[col], errors="coerce")
        bad_mask = post[col].notna() & coerced.isna()
        if int(bad_mask.to_numpy().sum()) > 0:
            non_num[col] = [str(x) for x in pd.Series(post.loc[bad_mask, col]).drop_duplicates().tolist()[:10]]
        post[col] = coerced

    # Audit CO3 kosong pada 2019 menggunakan RSC sumber (/50 CaCO3)
    p19 = post.loc[post["tahun"] == 2019].copy()
    co3_na = p19["CO3"].isna()
    rsc_na_as_0 = (0.0 + p19["HCO3"]) / 50.0 - (p19["Ca"] / 20.0 + p19["Mg"] / 12.16)
    diff_na_0 = (p19["RSC  meq  / L"] - rsc_na_as_0).abs()
    co3_na_count = int(co3_na.to_numpy().sum())
    diff_na_vals = diff_na_0.loc[co3_na].to_numpy(dtype=float)
    co3_na_match = int((diff_na_vals < 1e-4).sum()) if co3_na_count else 0
    co3_na_median_diff = float(np.nanmedian(diff_na_vals)) if co3_na_count else 0.0
    co3_na_max_diff = float(np.nanmax(diff_na_vals)) if co3_na_count else 0.0

    # Hanya isi CO3 NaN -> 0.0 jika terbukti secara hidrokimia lewat RSC sumber
    if co3_na_count > 0 and co3_na_median_diff < 1e-3:
        post["CO3"] = post["CO3"].fillna(0.0)
        co3_diisi_nol = co3_na_count
    else:
        co3_diisi_nol = 0

    # Catat nilai Classification.1 asli & seragamkan M.R -> MR
    cls1_asli = {str(k): int(v) for k, v in post["Classification.1"].astype(str).str.strip().value_counts().items()}
    post["Classification.1"] = post["Classification.1"].apply(_seragamkan_rsc_cls)

    # Identifikasi baris kotor label CxSy atau fitur wajib kosong
    post["cls_norm"] = post["Classification"].astype(str).str.strip().str.upper()
    valid_cls = post["Classification"].notna() & post["cls_norm"].apply(_valid_cxsy)
    dibuang_cls = pd.DataFrame(post.loc[~valid_cls, ["tahun", "sno", "district", "E.C", "SAR", "Classification", "Classification.1"]]).copy()

    post_valid = pd.DataFrame(post.loc[valid_cls]).copy()
    post_valid["Classification"] = post_valid["cls_norm"]
    post_valid = post_valid.drop(columns=["cls_norm"])
    post_valid["target"] = post_valid["Classification"].apply(tingkat)

    fitur_na_mask = post_valid[FITUR].isna().any(axis=1)
    n_dibuang_fitur_na = int(fitur_na_mask.to_numpy().sum())
    dibuang_fitur_na = pd.DataFrame(post_valid.loc[fitur_na_mask, ["tahun", "sno", "district", "Classification"]]).copy()
    post_valid = pd.DataFrame(post_valid.loc[~fitur_na_mask]).copy()

    # Audit duplikat (abaikan sno dan indeks)
    kol_cek_dup = ["tahun", "district", "mandal", "village"] + FITUR + ["Classification"]
    n_dup_post = int(post_valid.duplicated(subset=kol_cek_dup).to_numpy().sum())

    # Audit kecocokan C, S, RSC, dan CBE
    c_match = post_valid["Classification"].str[:2] == post_valid["E.C"].apply(_kelas_c_ec)
    s_match = post_valid["Classification"].str[2:] == post_valid["SAR"].apply(_kelas_s_sar)
    c_mismatch_rows = pd.DataFrame(post_valid.loc[~c_match, ["tahun", "sno", "district", "E.C", "SAR", "Classification"]])
    s_mis_df = pd.DataFrame(post_valid.loc[~s_match, ["Classification", "SAR"]])
    s_mismatch_counts = (
        s_mis_df["Classification"].astype(str).str[2:]
        + "->"
        + s_mis_df["SAR"].apply(_kelas_s_sar)
    ).value_counts().to_dict()

    rsc_sumber_calc = (post_valid["CO3"] + post_valid["HCO3"]) / 50.0 - (
        post_valid["Ca"] / 20.0 + post_valid["Mg"] / 12.16
    )
    rsc_diff_50 = (post_valid["RSC  meq  / L"] - rsc_sumber_calc).abs()
    rsc_ion_calc = (post_valid["CO3"] / 30.0 + post_valid["HCO3"] / 61.0) - (
        post_valid["Ca"] / 20.0 + post_valid["Mg"] / 12.16
    )
    rsc_diff_ion = (post_valid["RSC  meq  / L"] - rsc_ion_calc).abs()

    no3 = post_valid["NO3"].fillna(0.0) if "NO3" in post_valid.columns else 0.0
    fluor = post_valid["F"].fillna(0.0) if "F" in post_valid.columns else 0.0
    kation = post_valid["Na"] / 22.99 + post_valid["K"] / 39.10 + post_valid["Ca"] / 20.04 + post_valid["Mg"] / 12.15
    anion_50 = (post_valid["CO3"] + post_valid["HCO3"]) / 50.0 + post_valid["Cl"] / 35.45 + post_valid["SO4"] / 48.03 + no3 / 62.0 + fluor / 19.0
    anion_ion = post_valid["CO3"] / 30.0 + post_valid["HCO3"] / 61.0 + post_valid["Cl"] / 35.45 + post_valid["SO4"] / 48.03 + no3 / 62.0 + fluor / 19.0
    cbe_50 = ((kation - anion_50) / (kation + anion_50)).abs() * 100.0
    cbe_ion = ((kation - anion_ion) / (kation + anion_ion)).abs() * 100.0

    # Rapikan spasi nama distrik untuk pengecekan irisan
    post_valid["district"] = post_valid["district"].astype(str).str.strip().str.upper()

    audit_post: dict[str, Any] = {
        "berkas": info_file,
        "baris_mentah_total": len(post),
        "non_numerik_dikonversi_nan": non_num,
        "audit_co3_kosong_2019": {
            "jumlah_nan": co3_na_count,
            "cocok_rsc_per50_bila_nol_lt_1e4": co3_na_match,
            "median_selisih_rsc": round(co3_na_median_diff, 6),
            "maks_selisih_rsc": round(co3_na_max_diff, 6),
            "diisi_nol": co3_diisi_nol,
        },
        "classification_1_asli": cls1_asli,
        "classification_1_final": {str(k): v for k, v in post_valid["Classification.1"].value_counts().items()},
        "baris_dibuang_label_kotor": {
            "jumlah": len(dibuang_cls),
            "detail": [
                {k: (None if pd.isna(v) else (round(float(v), 2) if isinstance(v, (float, np.floating)) else v))
                 for k, v in r.items()}
                for r in dibuang_cls.to_dict(orient="records")
            ],
        },
        "baris_dibuang_fitur_kosong": {
            "jumlah": n_dibuang_fitur_na,
            "detail": dibuang_fitur_na.to_dict(orient="records"),
        },
        "baris_final": len(post_valid),
        "duplikat_internal": n_dup_post,
        "kecocokan_kelas_C": {
            "cocok": int(c_match.to_numpy().sum()),
            "total": len(post_valid),
            "persen": round(100.0 * float(c_match.to_numpy().mean()), 2),
            "jumlah_tidak_cocok": int((~c_match).to_numpy().sum()),
            "detail_tidak_cocok": [
                {k: (None if pd.isna(v) else v) for k, v in r.items()}
                for r in c_mismatch_rows.to_dict(orient="records")
            ],
        },
        "kecocokan_kelas_S_ambang_tetap": {
            "cocok": int(s_match.to_numpy().sum()),
            "total": len(post_valid),
            "persen": round(100.0 * float(s_match.to_numpy().mean()), 2),
            "jumlah_tidak_cocok": int((~s_match).to_numpy().sum()),
            "rincian": {str(k): int(v) for k, v in s_mismatch_counts.items()},
        },
        "audit_rsc": {
            "cocok_per50_lt_1e4": int((rsc_diff_50 < 1e-4).to_numpy().sum()),
            "beda_per50_ge_001": int((rsc_diff_50 >= 0.01).to_numpy().sum()),
            "median_beda_per50": round(float(np.nanmedian(rsc_diff_50.to_numpy(dtype=float))), 6),
            "beda_ion_bebas_ge_001": int((rsc_diff_ion >= 0.01).to_numpy().sum()),
            "median_beda_ion_bebas": round(float(np.nanmedian(rsc_diff_ion.to_numpy(dtype=float))), 4),
        },
        "audit_cbe": {
            "median_cbe_per50_persen": round(float(np.nanmedian(cbe_50.to_numpy(dtype=float))), 2),
            "lolos_5persen_per50": int((cbe_50 <= 5.0).to_numpy().sum()),
            "median_cbe_ion_bebas_persen": round(float(np.nanmedian(cbe_ion.to_numpy(dtype=float))), 2),
            "lolos_5persen_ion_bebas": int((cbe_ion <= 5.0).to_numpy().sum()),
        },
        "per_tahun": {str(k): v for k, v in post_valid["tahun"].value_counts().sort_index().items()},
        "sebaran_target": {k: int((post_valid["target"] == k).to_numpy().sum()) for k in URUTAN_KELAS},
        "sebaran_cxsy": {str(k): v for k, v in post_valid["Classification"].value_counts().items()},
    }
    return post_valid.reset_index(drop=True), audit_post


def jalankan() -> dict[str, Any]:
    pre = pd.read_csv(PRE_FINAL)
    pre.columns = [c.strip() for c in pre.columns]
    if "Unnamed: 0" in pre.columns:
        pre = pre.drop(columns=["Unnamed: 0"])
    pre["district"] = pre["district"].astype(str).str.strip().str.upper()
    pre["musim"] = "pra"
    pre["sumber_data"] = "telangana_pre_monsoon"
    pre["Classification"] = pre["Classification"].astype(str).str.strip().str.upper()
    pre["Classification.1"] = pre["Classification.1"].apply(_seragamkan_rsc_cls)
    pre["target"] = pre["Classification"].apply(tingkat)

    post, audit_post = _muat_dan_seragamkan_post()

    # Urutan kolom standar untuk seluruh keluaran
    kol_standar = [
        "sno", "district", "mandal", "village", "temp_id", "long_gis", "lat_gis",
        "gwl", "season", "musim", "tahun", "sumber_data",
    ] + FITUR + [
        "F", "NO3", "T.H", "Classification", "RSC  meq  / L", "Classification.1", "target",
    ]
    pre_std = pd.DataFrame(pre[[c for c in kol_standar if c in pre.columns]]).copy()
    post_std = pd.DataFrame(post[[c for c in kol_standar if c in post.columns]]).copy()

    gab = pd.concat([pre_std, post_std], ignore_index=True)

    # Pemeriksaan duplikat lintas dataset & irisan distrik
    kol_dup_gab = ["musim", "tahun", "district", "mandal", "village"] + FITUR + ["Classification"]
    n_dup_gab = int(gab.duplicated(subset=kol_dup_gab).to_numpy().sum())
    d_pre = set(pd.Series(pre_std["district"]).dropna().tolist())
    d_post = set(pd.Series(post_std["district"]).dropna().tolist())

    # Simpan dataset final pasca-monsun, gabungan, dan ringkas berlabel
    post_std.to_csv(OUT_POST, index=False)
    gab.to_csv(OUT_GABUNGAN, index=False)

    ringkas_df = pd.DataFrame({
        "tahun": gab["tahun"],
        "musim": gab["musim"],
        "season": gab["season"],
        **{f: gab[f] for f in FITUR},
        "RSC_meq_L": gab["RSC  meq  / L"],
        "Classification": gab["Classification"],
        "Classification_RSC": gab["Classification.1"],
        "target": gab["target"],
    })
    ringkas_df.to_csv(OUT_RINGKAS, index=False)

    # Bandingkan rentang fitur sebelum (pra) vs sesudah (gabungan)
    rentang: dict[str, dict[str, float]] = {}
    for f in FITUR:
        rentang[f] = {
            "pra_min": round(float(pd.to_numeric(pre_std[f]).min()), 3),
            "pra_max": round(float(pd.to_numeric(pre_std[f]).max()), 3),
            "gab_min": round(float(pd.to_numeric(gab[f]).min()), 3),
            "gab_max": round(float(pd.to_numeric(gab[f]).max()), 3),
        }

    audit: dict[str, Any] = {
        "pra_monsun": {
            "baris_final": len(pre_std),
            "distrik": len(d_pre),
            "sebaran_target": {k: int((pre_std["target"] == k).to_numpy().sum()) for k in URUTAN_KELAS},
            "sebaran_cxsy": {str(k): v for k, v in pre_std["Classification"].value_counts().items()},
        },
        "pasca_monsun": audit_post,
        "gabungan": {
            "baris_final": len(gab),
            "duplikat_lintas_dataset": n_dup_gab,
            "irisan_distrik": len(d_pre & d_post),
            "hanya_di_pra": sorted(str(x) for x in (d_pre - d_post)),
            "hanya_di_pasca": sorted(str(x) for x in (d_post - d_pre)),
            "sebaran_musim": {str(k): v for k, v in gab["musim"].value_counts().items()},
            "sebaran_tahun": {str(k): v for k, v in gab["tahun"].value_counts().sort_index().items()},
            "sebaran_target": {k: int((gab["target"] == k).to_numpy().sum()) for k in URUTAN_KELAS},
            "sebaran_cxsy": {str(k): v for k, v in gab["Classification"].value_counts().items()},
            "classification_1_final": {str(k): v for k, v in gab["Classification.1"].value_counts().items()},
            "perbandingan_rentang": rentang,
        },
    }
    OUT_AUDIT.write_text(json.dumps(audit, indent=2, ensure_ascii=False), encoding="utf-8")

    print("=== RINGKASAN AUDIT PASCA-MONSUN ===")
    print(f"Mentah: {audit_post['baris_mentah_total']} | Dibuang label kotor: {audit_post['baris_dibuang_label_kotor']['jumlah']} | Dibuang fitur NaN: {audit_post['baris_dibuang_fitur_kosong']['jumlah']} | Final: {audit_post['baris_final']}")
    print("Non-numerik:", audit_post["non_numerik_dikonversi_nan"])
    print("Audit CO3 kosong 2019:", audit_post["audit_co3_kosong_2019"])
    print("Classification.1 asli -> final:", audit_post["classification_1_asli"], "->", audit_post["classification_1_final"])
    print("Kecocokan C:", audit_post["kecocokan_kelas_C"]["cocok"], "/", audit_post["kecocokan_kelas_C"]["total"], f"({audit_post['kecocokan_kelas_C']['persen']}%)")
    print("Kecocokan S (ambang tetap):", audit_post["kecocokan_kelas_S_ambang_tetap"]["cocok"], "/", audit_post["kecocokan_kelas_S_ambang_tetap"]["total"], f"({audit_post['kecocokan_kelas_S_ambang_tetap']['persen']}%)")
    print("Audit RSC:", audit_post["audit_rsc"])
    print("Audit CBE:", audit_post["audit_cbe"])
    print("Baris dibuang (label kotor):", audit_post["baris_dibuang_label_kotor"]["detail"])
    print("Detail C tidak cocok:", audit_post["kecocokan_kelas_C"]["detail_tidak_cocok"])
    print("Duplikat internal post:", audit_post["duplikat_internal"])
    print("\n=== RINGKASAN GABUNGAN (PRA + PASCA) ===")
    print(f"Total: {len(gab)} (Pra: {len(pre_std)} + Pasca: {len(post_std)}) | Duplikat: {n_dup_gab}")
    print(f"Distrik: pra={len(d_pre)}, pasca={len(d_post)}, irisan={len(d_pre & d_post)}, hanya_pra={d_pre - d_post}, hanya_pasca={d_post - d_pre}")
    print("Target pra   :", audit["pra_monsun"]["sebaran_target"])
    print("Target pasca :", audit_post["sebaran_target"])
    print("Target gab   :", audit["gabungan"]["sebaran_target"])
    print("CxSy gab     :", audit["gabungan"]["sebaran_cxsy"])
    print("\nPerbandingan rentang (pra vs gabungan):")
    for f, r in rentang.items():
        if r["gab_min"] < r["pra_min"] or r["gab_max"] > r["pra_max"]:
            print(f"  {f:5s}: [{r['pra_min']} .. {r['pra_max']}] -> [{r['gab_min']} .. {r['gab_max']}]  (MELEBAR!)")
        else:
            print(f"  {f:5s}: [{r['pra_min']} .. {r['pra_max']}] (tetap)")
    print(f"\nTersimpan: {OUT_POST.name}, {OUT_GABUNGAN.name}, {OUT_RINGKAS.name}, {OUT_AUDIT.name}")
    return audit


if __name__ == "__main__":
    jalankan()
