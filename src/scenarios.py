"""Skenario uji pengguna dengan jawaban yang sudah diketahui.

Enam sampel diambil dari data nyata Telangana, dipilih agar mencakup ketiga
tingkat target: dua Suitable (C1S1, C2S1), dua Moderately Suitable (C3S1, C3S2),
dan dua Unsuitable (C4S1, C4S3). Jawaban disimpan terpisah dari nilai sehingga
bisa dibandingkan tanpa ditampilkan di antarmuka.
"""
from typing import Any

from .data import FITUR, muat_data

# (kode, nama untuk peserta, awalan kelas CxSy, jawaban sebenarnya)
PINDAI = [
    ("S1", "Air sumur dangkal, dekat sawah", "C1S1", "suitable"),
    ("S2", "Air sumur, wilayah pertanian datar", "C2S1", "suitable"),
    ("S3", "Air sumur dalam, mulai terasa asin", "C3S1", "moderately_suitable"),
    ("S4", "Air sumur dekat pesisir", "C3S2", "moderately_suitable"),
    ("S5", "Air berasa asin, kerak di alat", "C4S1", "unsuitable"),
    ("S6", "Air sangat asin, tanah mengeras", "C4S3", "unsuitable"),
]


def daftar_skenario(path_data=None) -> list[dict[str, Any]]:
    """Kembalikan list skenario: kode, nama, nilai fitur, jawaban sebenarnya."""
    df = muat_data(path_data) if path_data else muat_data()
    df["cls"] = df["Classification"].astype(str).str.strip().str.upper()
    keluaran = []
    for i, (kode, nama, awalan, jawaban) in enumerate(PINDAI):
        calon = df.loc[df["cls"] == awalan]
        if calon.empty:
            continue
        baris = calon.iloc[i % len(calon)].to_dict()
        keluaran.append({
            "kode": kode,
            "nama": nama,
            "nilai": {f: float(baris[f]) for f in FITUR},
            "jawaban": jawaban,
            "kelas_asal": awalan,
        })
    return keluaran