"""Validasi input pengguna.

Batas fisik dipisahkan dari batas statistik:

- Batas fisik: nilai yang mustahil secara kimia atau fisika. Ini yang menolak
  input (mis. pH 15, TDS negatif, BOD negatif).
- Batas statistik: persentil 5-95 data latih. Nilai di luar ini TIDAK ditolak,
  hanya diberi peringatan, karena sampel air yang benar-benar tercemar bisa
  berada jauh di luar kebiasaan data. Menolaknya justru menghilangkan kasus yang
  paling perlu diperingatkan.

Pesan kesalahan memakai bahasa yang bisa dimengerti petani, bukan nama variabel.
"""
from .data import FITUR, NAMA_AWAM

FISIK = {
    "pH": (0.0, 14.0),
    "E.C": (0.0, 200000.0),
    "TDS": (0.0, 150000.0),
    "SAR": (0.0, 500.0),
    "Na": (0.0, 20000.0),
    "Ca": (0.0, 10000.0),
    "Mg": (0.0, 10000.0),
    "K": (0.0, 5000.0),
    "Cl": (0.0, 20000.0),
    "HCO3": (0.0, 10000.0),
    "CO3": (0.0, 5000.0),
    "SO4": (0.0, 20000.0),
}
from .data import SATUAN  # satuan tunggal, tidak diduplikasi di sini


def _fitur_model():
    """Fitur yang benar-benar dipakai model. Model final membuang DO, jadi DO
    tidak boleh diwajibkan di formulir."""
    from .predict import muat_model
    return muat_model()["fitur"]


def validasi(nilai: dict, statistik=None, fitur=None):
    """Kembalikan (galat, peringatan). Galat menghalangi prediksi.

    `statistik` opsional berisi p05/p95 dari data latih untuk memberi peringatan
    bila nilai jauh di luar kebiasaan.
    """
    galat, peringatan = [], []
    for f in (fitur or _fitur_model()):
        if f not in nilai or nilai[f] is None:
            galat.append(f"{NAMA_AWAM.get(f, f)} belum diisi.")
            continue
        try:
            v = float(nilai[f])
        except (TypeError, ValueError):
            galat.append(f"{NAMA_AWAM.get(f, f)} harus berupa angka, bukan teks.")
            continue
        if v != v:  # NaN
            galat.append(f"{NAMA_AWAM.get(f, f)} kosong.")
            continue
        lo, hi = FISIK[f]
        if v < lo or v > hi:
            galat.append(
                f"{NAMA_AWAM.get(f, f)} = {v:g} {SATUAN[f]} di luar batas wajar "
                f"({lo:g} sampai {hi:g} {SATUAN[f]}). Periksa kembali alat ukur.")
            continue
        if statistik:
            p05, p95 = statistik.get("p05", {}).get(f), statistik.get("p95", {}).get(f)
            if p05 is not None and p95 is not None and (v < p05 or v > p95):
                peringatan.append(
                    f"{NAMA_AWAM.get(f, f)} = {v:g} {SATUAN[f]} berada di luar rentang "
                    f"yang biasa ditemui di data latih ({p05:g} sampai {p95:g}). "
                    f"Hasil sebaiknya dibaca hati-hati.")
    return galat, peringatan


def bersihkan(nilai: dict, fitur=None):
    """Ambil hanya fitur yang dipakai model, sebagai float."""
    return {f: float(nilai[f]) for f in (fitur or _fitur_model())
            if f in nilai and nilai[f] is not None}