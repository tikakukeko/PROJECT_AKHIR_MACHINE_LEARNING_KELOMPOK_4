"""Pelatihan, seleksi berbasis CV, dan evaluasi model kualitas air irigasi.

Target: tiga tingkat (`suitable`, `moderately_suitable`, `unsuitable`) adalah
pengelompokan buatan kelompok yang diturunkan secara deterministik dari label
bawaan USDA/USSL (`CxSy`) dataset, dengan aturan eksplisit di `src/data.py`.

Prinsip anti-leakage & seleksi model:
1. Data dibagi stratified 80/20 (latih/uji) di awal sebelum preprocessing.
2. Seluruh preprocessing (`SimpleImputer`, `StandardScaler`) berada di dalam
   `Pipeline` dan hanya dipelajari dari data latih (atau fold latih pada CV).
3. Seluruh kandidat (Dummy Classifier, Logistic Regression, Random Forest,
   Gradient Boosting) dievaluasi pada pembagian 5-fold StratifiedKFold yang sama
   pada data latih.
4. Seleksi model terbaik HANYA memakai metrik CV pada data latih:
   prioritas utama `cv_macro_f1`, lalu `cv_recall_unsuitable`, lalu tie-breaker
   konsisten `(cv_precision_unsuitable, cv_accuracy, skor_kesederhanaan)`.
   Urutan ini dipilih berbasis bukti setelah audit trade-off pada 2.186 baris
   menunjukkan recall-first memilih LR (selisih +1 sampel Unsuitable di CV, tetapi
   total error melonjak 12x lipat dari 8 menjadi 96 dengan 50 alarm palsu).
5. Data uji (`Xte, yte`) TIDAK pernah dipakai untuk memilih model, menghitung
   ambang zona ragu, ataupun menghitung feature importance.
6. Model yang terpilih oleh CV pada E1 dilatih ulang pada seluruh data latih
   (`Xtr, ytr`), dievaluasi sekali pada data uji (`Xte, yte`), dan disimpan ke
   `models/model.joblib`.

Empat eksperimen dibandingkan terbuka:
- E1 (dipakai aplikasi): seluruh 12 fitur input website (`pH`, `E.C`, `TDS`,
  `SAR`, `Na`, `Ca`, `Mg`, `K`, `Cl`, `HCO3`, `CO3`, `SO4`), split stratified 80/20
  pada dataset gabungan (pra + pasca-monsun 2018-2020, 2.186 baris).
- E2 (tanpa `E.C` dan `SAR`): mengukur ketergantungan label `CxSy` terhadap
  kedua parameter penyusunnya.
- E3 (validasi kronologis): latih pada data 2018–2019 dan uji pada 2020 untuk
  menguji kestabilan lintas tahun.
- E4 (validasi lintas musim): latih pada pra-monsun lalu uji pada pasca-monsun
  (serta arah sebaliknya) untuk menguji kestabilan model antar musim.

Semua angka di `metrics.json` berasal dari eksekusi nyata.
"""
import json
import sys

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.base import clone
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, classification_report,
                             confusion_matrix, f1_score)
from sklearn.model_selection import (StratifiedKFold, cross_val_predict,
                                     train_test_split)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from .data import DATA_MENTAH, FITUR, URUTAN_KELAS, muat_data, ringkas
from .paths import DATA_DIR, METRIK as _METRIK, MODEL as _MODEL

RANDOM = 42
# Fitur yang dipakai aplikasi: seluruh fitur input website.
FITUR_UTAMA = FITUR
# Pembanding: tanpa EC dan SAR, dua parameter yang menjadi bahan kelas CxSy.
BOCOR = ["E.C", "SAR"]
FITUR_TANPA_BOCOR = [f for f in FITUR if f not in BOCOR]

# Guard eksplisit agar kolom label / turunan target / musim tidak pernah masuk ke fitur.
KOLOM_TERLARANG = {
    "Classification", "Classification.1", "Classification_RSC",
    "target", "RSC  meq  / L", "RSC_meq_L", "T.H", "tahun", "season",
    "musim", "sumber_data",
}

# Tie-breaker konsisten jika metrik CV seri penuh: utamakan model lebih sederhana/interpretatif.
SKOR_KESEDERHANAAN = {
    "logistic_regression": 3,
    "random_forest": 2,
    "gradient_boosting": 1,
}

CATATAN_KONFIGURASI_KANDIDAT = {
    "baseline_mayoritas": "DummyClassifier(strategy='most_frequent'), tanpa class_weight; baseline pembanding (tidak ikut seleksi deploy).",
    "logistic_regression": "SimpleImputer(median) + StandardScaler + LogisticRegression(max_iter=5000, class_weight='balanced', random_state=42).",
    "random_forest": "SimpleImputer(median) + RandomForestClassifier(n_estimators=500, min_samples_leaf=2, class_weight='balanced_subsample', random_state=42).",
    "gradient_boosting": "SimpleImputer(median) + HistGradientBoostingClassifier(max_iter=300, learning_rate=0.08, random_state=42); tanpa pembobotan kelas (berbeda dari LR dan RF yang memakai class_weight).",
}


def _kandidat():
    prep = [("isi", SimpleImputer(strategy="median")), ("skala", StandardScaler())]
    return {
        "baseline_mayoritas": Pipeline([
            ("isi", SimpleImputer(strategy="median")),
            ("model", DummyClassifier(strategy="most_frequent")),
        ]),
        "logistic_regression": Pipeline(prep + [
            ("model", LogisticRegression(max_iter=5000, class_weight="balanced",
                                         random_state=RANDOM)),
        ]),
        "random_forest": Pipeline([
            ("isi", SimpleImputer(strategy="median")),
            ("model", RandomForestClassifier(n_estimators=500, min_samples_leaf=2,
                                             class_weight="balanced_subsample",
                                             random_state=RANDOM)),
        ]),
        "gradient_boosting": Pipeline([
            ("isi", SimpleImputer(strategy="median")),
            ("model", HistGradientBoostingClassifier(max_iter=300, learning_rate=0.08,
                                                     random_state=RANDOM)),
        ]),
    }


def _ringkas_laporan(rep):
    return {
        k: {
            "precision": round(float(v["precision"]), 4),
            "recall": round(float(v["recall"]), 4),
            "f1": round(float(v["f1-score"]), 4),
            "support": int(v["support"]),
        }
        for k, v in rep.items() if k in URUTAN_KELAS
    }


def _kriteria_seleksi(h):
    """Kunci seleksi murni dari CV data latih (tanpa menyentuh data uji)."""
    return (
        h["cv_macro_f1"],
        h["cv_recall_unsuitable"],
        h["cv_precision_unsuitable"],
        h["cv_accuracy"],
        SKOR_KESEDERHANAAN.get(h["model"], 0),
    )


def _evaluasi(nama, pipe, Xtr, ytr, Xte, yte, skf):
    """Evaluasi CV pada data latih untuk seleksi, lalu sekali pada data uji."""
    oof = cross_val_predict(pipe, Xtr, ytr, cv=skf)
    cv_rep = classification_report(ytr, oof, labels=URUTAN_KELAS, output_dict=True,
                                   zero_division=0)
    assert isinstance(cv_rep, dict)
    cv_kritis = cv_rep.get("unsuitable", {})

    # Latih pada seluruh data latih (Xtr, ytr), lalu evaluasi akhir pada data uji.
    pipe.fit(Xtr, ytr)
    pred = pipe.predict(Xte)
    rep = classification_report(yte, pred, labels=URUTAN_KELAS, output_dict=True,
                                zero_division=0)
    assert isinstance(rep, dict)
    kritis = rep.get("unsuitable", {})

    cv_salah = Xtr.copy()
    cv_salah["sebenarnya"], cv_salah["prediksi"] = ytr.values, oof
    cv_salah = cv_salah[cv_salah["sebenarnya"] != cv_salah["prediksi"]]
    cv_contoh = [{k: (round(v, 1) if isinstance(v, (int, float, np.floating)) else v)
                  for k, v in r.items()} for r in cv_salah.head(10).to_dict(orient="records")]

    salah = Xte.copy()
    salah["sebenarnya"], salah["prediksi"] = yte.values, pred
    salah = salah[salah["sebenarnya"] != salah["prediksi"]]
    contoh = [{k: (round(v, 1) if isinstance(v, (int, float, np.floating)) else v)
               for k, v in r.items()} for r in salah.head(6).to_dict(orient="records")]

    return {
        "model": nama,
        "cv_accuracy": round(float(accuracy_score(ytr, oof)), 4),
        "cv_macro_f1": round(float(f1_score(ytr, oof, average="macro")), 4),
        "cv_recall_unsuitable": round(float(cv_kritis.get("recall", 0.0)), 4),
        "cv_precision_unsuitable": round(float(cv_kritis.get("precision", 0.0)), 4),
        "cv_per_kelas": _ringkas_laporan(cv_rep),
        "cv_confusion": confusion_matrix(ytr, oof, labels=URUTAN_KELAS).tolist(),
        "cv_n_salah": len(cv_salah),
        "cv_contoh_salah": cv_contoh,
        "test_accuracy": round(float(accuracy_score(yte, pred)), 4),
        "test_macro_f1": round(float(f1_score(yte, pred, average="macro")), 4),
        "test_recall_unsuitable": round(float(kritis.get("recall", 0.0)), 4),
        "test_precision_unsuitable": round(float(kritis.get("precision", 0.0)), 4),
        "per_kelas": _ringkas_laporan(rep),
        "confusion": confusion_matrix(yte, pred, labels=URUTAN_KELAS).tolist(),
        "n_latih": len(Xtr),
        "n_uji": len(Xte),
        "n_unsuitable_uji": int((yte == "unsuitable").sum()),
        "n_salah": len(salah),
        "contoh_salah": contoh,
    }


def _pentingnya_fitur_cv(pipe, Xtr, ytr, fitur, skf):
    """Hitung permutation importance pada fold validasi CV (tanpa menyentuh data uji)."""
    skor_fold = []
    for tr_idx, val_idx in skf.split(Xtr, ytr):
        fold_pipe = clone(pipe)
        fold_pipe.fit(Xtr.iloc[tr_idx], ytr.iloc[tr_idx])
        imp = permutation_importance(
            fold_pipe,
            Xtr.iloc[val_idx],
            ytr.iloc[val_idx],
            n_repeats=10,
            random_state=RANDOM,
            scoring="f1_macro",
        )
        skor_fold.append(np.asarray(imp["importances_mean"], dtype=float))
    rata = np.mean(skor_fold, axis=0)
    return sorted(
        [{"fitur": f, "turun_f1": round(float(v), 4)} for f, v in zip(fitur, rata)],
        key=lambda d: -d["turun_f1"],
    )


def _jalankan(fitur, judul):
    if KOLOM_TERLARANG & set(fitur):
        raise ValueError(f"Potensi data leakage pada fitur: {KOLOM_TERLARANG & set(fitur)}")

    df = muat_data()
    X, y = df[fitur], df["target"]
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, stratify=y,
                                          random_state=RANDOM)
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM)

    hasil, terbaik, pipe_terbaik = [], None, None
    terlatih = {}
    for nama, pipe in _kandidat().items():
        h = _evaluasi(nama, pipe, Xtr, ytr, Xte, yte, skf)
        terlatih[nama] = pipe
        hasil.append(h)
        if nama != "baseline_mayoritas" and (
                terbaik is None or _kriteria_seleksi(h) > _kriteria_seleksi(terbaik)):
            terbaik, pipe_terbaik = h, pipe

    assert terbaik is not None and pipe_terbaik is not None

    print(f"[{judul}] fitur={len(fitur)} latih={len(Xtr)} uji={len(Xte)} "
          f"terpilih_cv={terbaik['model']}")
    for h in hasil:
        print(f"   {h['model']:22} CV-recU {h['cv_recall_unsuitable']:.3f} "
              f"| CV-F1 {h['cv_macro_f1']:.3f} "
              f"| uji-F1 {h['test_macro_f1']:.3f} | akurasi {h['test_accuracy']:.3f} "
              f"| recall 'Unsuitable' {h['test_recall_unsuitable']:.3f}")

    # Hitung feature importance pada fold validasi CV untuk model terpilih (tanpa data uji).
    penting = _pentingnya_fitur_cv(pipe_terbaik, Xtr, ytr, fitur, skf)
    return ({"fitur": fitur, "hasil": hasil, "terpilih": terbaik["model"],
             "n_salah": terbaik["n_salah"], "n_uji": len(Xte),
             "contoh_salah": terbaik["contoh_salah"],
             "cv_n_salah": terbaik["cv_n_salah"],
             "cv_contoh_salah": terbaik["cv_contoh_salah"],
             "pentingnya_fitur": penting},
            terlatih, Xtr, ytr, skf)


def _jalankan_kronologis(fitur):
    """Validasi kronologis: latih 2018-2019, uji pada 2020 (tanpa menyentuh 2020 saat fit)."""
    if KOLOM_TERLARANG & set(fitur):
        raise ValueError(f"Potensi data leakage pada fitur: {KOLOM_TERLARANG & set(fitur)}")

    df = muat_data()
    if "tahun" not in df.columns:
        return None
    df_tr = df.loc[df["tahun"].isin([2018, 2019])]
    df_te = df.loc[df["tahun"] == 2020]
    Xtr, ytr = df_tr[fitur], df_tr["target"]
    Xte, yte = df_te[fitur], df_te["target"]
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM)

    hasil = []
    for nama, pipe in _kandidat().items():
        hasil.append(_evaluasi(nama, pipe, Xtr, ytr, Xte, yte, skf))

    print(f"[E3 kronologis 2018-2019 -> 2020] latih={len(Xtr)} uji={len(Xte)}")
    for h in hasil:
        print(f"   {h['model']:22} uji2020-acc {h['test_accuracy']:.4f} "
              f"| uji2020-F1 {h['test_macro_f1']:.4f} "
              f"| recall 'Unsuitable' {h['test_recall_unsuitable']:.4f} "
              f"| salah {h['n_salah']}")

    return {
        "metode": "Pembagian kronologis: latih 2018-2019, uji 2020 (gabungan pra + pasca-monsun)",
        "tahun_latih": [2018, 2019],
        "tahun_uji": [2020],
        "n_latih": len(Xtr),
        "n_uji": len(Xte),
        "fitur": fitur,
        "hasil": hasil,
    }


def _jalankan_lintas_musim(fitur):
    """Validasi lintas musim: pra-monsun -> pasca-monsun (utama) & arah sebaliknya."""
    if KOLOM_TERLARANG & set(fitur):
        raise ValueError(f"Potensi data leakage pada fitur: {KOLOM_TERLARANG & set(fitur)}")

    df = muat_data()
    if "musim" not in df.columns:
        return None
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM)

    def _satu_arah(m_latih: str, m_uji: str, label: str):
        df_tr = df.loc[df["musim"] == m_latih]
        df_te = df.loc[df["musim"] == m_uji]
        Xtr, ytr = df_tr[fitur], df_tr["target"]
        Xte, yte = df_te[fitur], df_te["target"]
        hasil = [_evaluasi(nama, pipe, Xtr, ytr, Xte, yte, skf) for nama, pipe in _kandidat().items()]
        print(f"[E4 lintas musim {label}] latih={len(Xtr)} uji={len(Xte)}")
        for h in hasil:
            print(f"   {h['model']:22} uji-acc {h['test_accuracy']:.4f} "
                  f"| uji-F1 {h['test_macro_f1']:.4f} "
                  f"| recall 'Unsuitable' {h['test_recall_unsuitable']:.4f} "
                  f"| salah {h['n_salah']}")
        return {
            "arah": label,
            "musim_latih": m_latih,
            "musim_uji": m_uji,
            "n_latih": len(Xtr),
            "n_uji": len(Xte),
            "hasil": hasil,
        }

    return {
        "metode": "Validasi lintas musim pada 33 distrik yang sama (2018-2020)",
        "pra_ke_pasca": _satu_arah("pra", "pasca", "pra-monsun -> pasca-monsun"),
        "pasca_ke_pra": _satu_arah("pasca", "pra", "pasca-monsun -> pra-monsun"),
    }


def baris(eksperimen, nama):
    """Baris hasil satu model dari satu eksperimen, dicari lewat nama."""
    return next(h for h in eksperimen["hasil"] if h["model"] == nama)


def _data_mentah_path():
    return DATA_MENTAH


def _alasan_terpilih(e1, nama_terpilih):
    terpilih = baris(e1, nama_terpilih)
    kandidat_lain = [h for h in e1["hasil"] if h["model"] not in ("baseline_mayoritas", nama_terpilih)]
    ringkas_lain = "; ".join(
        f"{h['model'].replace('_', ' ')} (CV recall Unsuitable {h['cv_recall_unsuitable']:.4f}, "
        f"CV macro-F1 {h['cv_macro_f1']:.4f})"
        for h in kandidat_lain
    )
    return (
        f"Model {nama_terpilih.replace('_', ' ')} terpilih secara otomatis berdasarkan "
        f"5-fold StratifiedKFold Cross-Validation pada data latih ({terpilih['n_latih']} sampel), tanpa "
        f"menggunakan data uji: cv_recall_unsuitable = {terpilih['cv_recall_unsuitable']:.4f}, "
        f"cv_macro_f1 = {terpilih['cv_macro_f1']:.4f}, cv_precision_unsuitable = "
        f"{terpilih['cv_precision_unsuitable']:.4f}, cv_accuracy = {terpilih['cv_accuracy']:.4f}. "
        f"Pembanding pada CV yang sama: {ringkas_lain}. Catatan terbuka: label CxSy diturunkan "
        f"dari EC dan SAR, sehingga E2 (tanpa EC dan SAR), E3 (kronologis 2018-2019 -> 2020), "
        f"dan E4 (lintas musim pra <-> pasca) turut dilaporkan untuk mengukur kestabilan model."
    )


def latih():
    e1, terlatih, Xtr, ytr, skf = _jalankan(FITUR_UTAMA, "E1 semua fitur (dipakai)")
    e2, _, _, _, _ = _jalankan(FITUR_TANPA_BOCOR, "E2 tanpa EC, SAR")
    e3 = _jalankan_kronologis(FITUR_UTAMA)
    e4 = _jalankan_lintas_musim(FITUR_UTAMA)

    # Gunakan model hasil seleksi CV pada E1 (bukan pemilihan manual).
    nama_terpilih = e1["terpilih"]
    pipe = terlatih[nama_terpilih]

    # Ambang zona ragu dari keyakinan out-of-fold CV di DATA LATIH, bukan data uji.
    oof_proba = cross_val_predict(pipe, Xtr, ytr, cv=skf, method="predict_proba")
    ambang = float(np.quantile(oof_proba.max(axis=1), 0.15))

    # Median dan batas statistik p05-p95 dihitung HANYA dari data latih (Xtr)
    # agar tidak ada kebocoran distribusi data uji ke artefak maupun peringatan UI.
    statistik_latih = {
        "n_baris": len(Xtr),
        "median": {k: round(float(v), 3) for k, v in Xtr[FITUR_UTAMA].median().items()},
        "p05": {k: round(float(v), 3) for k, v in Xtr[FITUR_UTAMA].quantile(0.05).items()},
        "p95": {k: round(float(v), 3) for k, v in Xtr[FITUR_UTAMA].quantile(0.95).items()},
    }

    df = muat_data()
    joblib.dump(
        {
            "pipeline": pipe,
            "model_nama": nama_terpilih,
            "fitur": FITUR_UTAMA,
            "ambang": ambang,
            "kelas": URUTAN_KELAS,
            "median": {k: float(v) for k, v in Xtr[FITUR_UTAMA].median().items()},
            "statistik_latih": statistik_latih,
        },
        str(_MODEL),
    )

    aktif = baris(e1, nama_terpilih)
    df_mentah = pd.read_csv(_data_mentah_path())
    audit_path = DATA_DIR / "audit_gabungan.json"
    audit_gab = json.loads(audit_path.read_text(encoding="utf-8")) if audit_path.exists() else None
    n_mentah_total = (
        len(df_mentah) + int(audit_gab["pasca_monsun"]["baris_mentah_total"])
        if audit_gab
        else len(df_mentah)
    )
    n_latih_e1 = aktif["n_latih"]
    n_uji_e1 = aktif["n_uji"]

    metrik = {
        "kualitas_data": {
            "baris_mentah": n_mentah_total,
            "baris_mentah_pra": len(df_mentah),
            "baris_mentah_pasca": int(audit_gab["pasca_monsun"]["baris_mentah_total"]) if audit_gab else 0,
            "baris_terpakai": len(df),
            "duplikat_baris": int(audit_gab["gabungan"]["duplikat_lintas_dataset"]) if audit_gab else int(df_mentah.duplicated().sum()),
            "kosong_per_kolom_pra_mentah": {k: int(v) for k, v in df_mentah.isna().sum().items()},
        },
        "dataset": {
            "nama": "Telangana Ground Water Quality Gabungan (air tanah pra & pasca-monsun 2018-2020, klasifikasi USDA/USSL)",
            "sumber": (
                "Pra-monsun: https://www.kaggle.com/datasets/sadiyazubair/telangana-ground-water-classification | "
                "Pasca-monsun: https://www.kaggle.com/datasets/sivapriyagarladinne/telangana-post-monsoon-ground-water-quality-data"
            ),
            "berkas": "data/kualitas_air_telangana_gabungan_final.csv (pra 1.085 + pasca 1.101)",
            "lisensi": "CC0 Public Domain",
            "periode": ["2018", "2019", "2020"],
            "musim": ["pra", "pasca"],
            "asal_air": "Air tanah (groundwater) Telangana, India (bukan air sungai Indonesia)",
            "jumlah_data_mentah": n_mentah_total,
            "jumlah_data_terpakai": len(df),
            "jumlah_fitur": len(FITUR_UTAMA),
            "ringkas": ringkas(df),
        },
        "target": {
            "definisi": ("pengelompokan buatan kelompok menjadi tiga tingkat dari kelas "
                         "USSL CxSy bawaan dataset: Suitable, Moderately Suitable, Unsuitable"),
            "catatan_asal_target": ("Bukan label asli dataset; diturunkan oleh kelompok dari "
                                    "kolom Classification (CxSy) lewat fungsi tingkat() di src/data.py."),
            "aturan": ("Suitable = C1/C2 dengan S1/S2; Unsuitable = C4 atau S4 atau C3S4; "
                       "sisanya Moderately Suitable"),
            "sebaran": {k: int(np.sum(df["target"] == k)) for k in URUTAN_KELAS},
        },
        "aturan_seleksi": {
            "metode": f"5-fold StratifiedKFold Cross-Validation pada data latih ({n_latih_e1} sampel), tanpa data uji.",
            "kriteria_urut": [
                "cv_macro_f1",
                "cv_recall_unsuitable",
                "cv_precision_unsuitable",
                "cv_accuracy",
                "kesederhanaan_model (logistic_regression=3, random_forest=2, gradient_boosting=1)",
            ],
            "kandidat_dikecualikan": ["baseline_mayoritas"],
            "catatan_revisi_kriteria": (
                "Revisi berbasis bukti: pada 2.186 baris, urutan recall-first sempat memilih "
                "logistic_regression (unggul 1 sampel Unsuitable: 189/193 vs 188/193) dengan "
                "konsekuensi 96 vs 8 kesalahan CV dan 50 alarm palsu; macro-F1-first memilih "
                "random_forest yang jauh lebih seimbang di E1, E3, dan E4."
            ),
        },
        "catatan_konfigurasi_kandidat": CATATAN_KONFIGURASI_KANDIDAT,
        "pemeriksaan_leakage": {
            "kolom_label_dikecualikan": sorted(KOLOM_TERLARANG),
            "fitur_training_sama_dengan_website": True,
            "preprocessing_dalam_pipeline": True,
            "median_dan_batas_statistik_dari_data_latih": True,
            "pemisahan_data": (
                f"Stratified 80/20 sebelum preprocessing ({n_latih_e1} latih, {n_uji_e1} uji); "
                "data uji hanya dipakai untuk evaluasi akhir. Validasi kronologis (2018-2019 -> 2020) "
                "dilaporkan di E3 dan validasi lintas musim (pra <-> pasca) dilaporkan di E4."
            ),
            "catatan_leakage_domain": ("Label CxSy dataset diturunkan dari E.C dan SAR, sehingga pada E1 model mereproduksi aturan standar; E2 membuang E.C dan SAR untuk mengukur kontribusi parameter lain (TDS dan ion Na/Ca/Mg)."),
        },
        "statistik_latih": statistik_latih,
        "E1_semua_fitur": e1,
        "E2_tanpa_ec_sar": e2,
        "E3_kronologis_2018_2019_ke_2020": e3,
        "E4_lintas_musim": e4,
        "aktif": aktif,
        "model_dipakai": {
            "nama": nama_terpilih,
            "fitur": FITUR_UTAMA,
            "ambang_ragu": round(ambang, 4),
            "alasan": _alasan_terpilih(e1, nama_terpilih),
        },
        "versi_library": {
            "python": sys.version.split()[0],
            "pandas": pd.__version__,
            "numpy": np.__version__,
            "scikit_learn": sklearn.__version__,
            "joblib": joblib.__version__,
        },
        "dibuat": pd.Timestamp.now("UTC").isoformat(),
    }
    with open(str(_METRIK), "w", encoding="utf-8") as fh:
        json.dump(metrik, fh, indent=1, ensure_ascii=False)

    f1 = aktif["test_macro_f1"]
    f2 = baris(e2, nama_terpilih)["test_macro_f1"] if any(
        h["model"] == nama_terpilih for h in e2["hasil"]
    ) else baris(e2, e2["terpilih"])["test_macro_f1"]
    r1 = aktif["test_recall_unsuitable"]
    r2 = baris(e2, nama_terpilih)["test_recall_unsuitable"]
    print(f"\nmodel terpilih (CV E1): {nama_terpilih}")
    print(f"ambang zona ragu (kuantil 15% OOF latih): {ambang:.3f}")
    print(f"TEMUAN ({nama_terpilih}): test macro-F1 dengan EC+SAR {f1:.3f} vs tanpa {f2:.3f} "
          f"(selisih {f1 - f2:+.3f}); recall Unsuitable {r1:.3f} vs {r2:.3f}")
    print("tersimpan: models/model.joblib, metrics.json")
    return metrik


if __name__ == "__main__":
    latih()
