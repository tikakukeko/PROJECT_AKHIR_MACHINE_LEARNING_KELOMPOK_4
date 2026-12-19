"""Pemuatan model sekali, prediksi, dan penjelasan pemicu.

Semua logika di sini terpisah dari tampilan supaya bisa diuji tanpa Streamlit.
Preprocessing memakai pipeline yang sama dengan pelatihan; tidak ada penskalaan
yang ditulis ulang secara manual di aplikasi.
"""
import os

import joblib
import numpy as np
import pandas as pd

from .paths import MODEL as _MODEL

MODEL_PATH = str(_MODEL)
_cache = {}


def muat_model(path=MODEL_PATH):
    """Muat artefak model sekali saja (cache di memori), otomatis muat ulang jika berkas berubah."""
    if not os.path.exists(path):
        raise FileNotFoundError("Berkas model tidak ditemukan")
    mtime = os.path.getmtime(path)
    entri = _cache.get(path)
    if entri is None or entri["mtime"] != mtime:
        _cache[path] = {"mtime": mtime, "art": joblib.load(path)}
    return _cache[path]["art"]


def _kontribusi(art, baris, kelas_idx):
    """Kontribusi tiap fitur terhadap keputusan model untuk satu sampel.

    - Untuk model linear (memiliki `coef_`): koefisien x nilai terskala.
    - Untuk model non-linear (mis. Random Forest / Gradient Boosting): sensitivitas
      peluang kelas terpilih ketika satu fitur digeser dari nilai tengah data latih
      ke nilai sampel, memakai pipeline model yang sama.

    Nilainya bukan sebab-akibat, hanya besar dorongan relatif terhadap keputusan model.
    """
    pipe = art["pipeline"]
    model = pipe.named_steps["model"]
    fitur = art["fitur"]
    x = pd.DataFrame([baris])[fitur]

    if hasattr(model, "coef_"):
        xs = pipe.named_steps["skala"].transform(pipe.named_steps["isi"].transform(x))[0]
        if model.coef_.shape[0] == 1:
            koef = model.coef_[0] if kelas_idx == 1 else -model.coef_[0]
        else:
            koef = model.coef_[kelas_idx]
        return {f: float(k * v) for f, k, v in zip(fitur, koef, xs)}

    # Fallback model non-linear: perubahan peluang kelas saat fitur diset ke median latih.
    p_asli = float(pipe.predict_proba(x)[0][kelas_idx])
    median = art.get("median", {})
    hasil = {}
    for f in fitur:
        x_med = x.copy()
        x_med[f] = float(median.get(f, baris[f]))
        p_med = float(pipe.predict_proba(x_med)[0][kelas_idx])
        hasil[f] = p_asli - p_med
    return hasil


def prediksi(nilai: dict):
    """Kembalikan hasil lengkap: label, keyakinan, status ragu, peluang, pemicu.

    `nilai` harus memuat seluruh fitur model. Validasi input dilakukan terpisah
    di modul validate supaya pesan kesalahannya bisa diatur tampilan.
    """
    art = muat_model()
    fitur = art["fitur"]
    baris = {f: float(nilai[f]) for f in fitur}
    x = pd.DataFrame([baris])[fitur]

    pipe = art["pipeline"]
    proba = pipe.predict_proba(x)[0]
    kelas = list(pipe.named_steps["model"].classes_)
    urut = np.argsort(proba)[::-1]
    utama, kedua = kelas[urut[0]], kelas[urut[1]]
    yakin = float(proba[urut[0]])
    ragu = yakin < art["ambang"]

    k_idx = kelas.index(utama)
    kontrib = _kontribusi(art, baris, k_idx)
    pemicu = []
    if kontrib:
        # arah positif berarti mendorong ke arah kelas yang diprediksi
        urut_f = sorted(kontrib.items(), key=lambda kv: -kv[1])
        for f, v in urut_f:
            if v <= 0:
                break
            pemicu.append({"fitur": f, "kontribusi": round(v, 4), "arah": "dorong",
                           "nilai": baris[f], "median": art["median"].get(f)})
            if len(pemicu) == 3:
                break
        if not pemicu:
            # Jika tidak ada fitur dengan kontribusi positif (mis. input dekat median),
            # tampilkan tiga fitur dengan perubahan absolut terbesar atau deviasi terjauh.
            urut_abs = sorted(kontrib.items(), key=lambda kv: -abs(kv[1]))[:3]
            for f, v in urut_abs:
                if abs(v) < 1e-9:
                    continue
                pemicu.append({"fitur": f, "kontribusi": round(v, 4), "arah": "kecil",
                               "nilai": baris[f], "median": art["median"].get(f)})

    return {
        "label": utama,
        "label_kedua": kedua,
        "keyakinan": round(yakin, 4),
        # Peluang tidak dibulatkan: pembulatan 4 desimal membuat jumlahnya 0,9999
        # dan itu melanggar pemeriksaan "jumlah peluang = 1". UI yang membulatkan.
        "peluang": {k: float(p) for k, p in zip(kelas, proba)},
        "ragu": bool(ragu),
        "ambang": art["ambang"],
        "pemicu": pemicu,
    }
