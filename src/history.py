"""Riwayat prediksi: simpan, baca, cari, dan ekspor.

Disimpan sebagai CSV di folder proyek supaya tidak butuh basis data dan tetap
terbaca saat diperiksa penguji. Tidak ada data pribadi: hanya waktu, sumber
(formulir atau unggahan), hasil, keyakinan, dan 12 nilai parameter.
"""
import csv
from datetime import datetime, timezone
from pathlib import Path

from .paths import ROOT

BERKAS = ROOT / "history.csv"

KOLOM = ["waktu", "sumber", "label", "keyakinan", "ragu"] + [
    "pH", "E.C", "TDS", "SAR", "Na", "Ca", "Mg", "K", "Cl", "HCO3", "CO3", "SO4",
]


def _pastikan_header():
    if not BERKAS.exists():
        with open(BERKAS, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(KOLOM)


def simpan(nilai, hasil, sumber="formulir"):
    """Tambah satu baris riwayat. Mengembalikan waktu pencatatan."""
    _pastikan_header()
    waktu = datetime.now(timezone.utc).isoformat(timespec="seconds")
    baris = {
        "waktu": waktu,
        "sumber": sumber,
        "label": hasil["label"],
        "keyakinan": f"{hasil['keyakinan']:.4f}",
        "ragu": "1" if hasil.get("ragu") else "0",
    }
    for f in KOLOM[5:]:
        baris[f] = nilai.get(f, "")
    with open(BERKAS, "a", newline="", encoding="utf-8") as fh:
        csv.DictWriter(fh, fieldnames=KOLOM).writerow(baris)
    return waktu


def baca():
    """Kembalikan semua baris riwayat sebagai list of dict, terbaru dulu."""
    if not BERKAS.exists():
        return []
    with open(BERKAS, newline="", encoding="utf-8") as fh:
        baris = list(csv.DictReader(fh))
    return list(reversed(baris))


def cari(teks="", label=None):
    """Saring riwayat: teks dicocokkan ke kolom label/sumber/waktu, label persis."""
    hasil = baca()
    if label is not None:
        hasil = [b for b in hasil if b["label"] in label]
    teks = (teks or "").strip().lower()
    if teks:
        hasil = [b for b in hasil
                 if teks in b["waktu"].lower() or teks in b["sumber"].lower()
                 or teks in b["label"].lower()]
    return hasil


def ringkas():
    """Jumlah dan sebaran label, untuk kepala halaman Riwayat."""
    semua = baca()
    sebaran = {}
    for b in semua:
        sebaran[b["label"]] = sebaran.get(b["label"], 0) + 1
    return {"total": len(semua), "sebaran": sebaran,
            "terakhir": semua[0]["waktu"] if semua else None}


def hapus_semua():
    """Kosongkan riwayat. Header tetap ditulis supaya berkas tetap valid."""
    with open(BERKAS, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow(KOLOM)
    return True


def ke_csv(baris=None):
    """Hasilkan CSV (bytes) dari baris riwayat, untuk tombol unduh."""
    baris = baca() if baris is None else baris
    import io
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=KOLOM, extrasaction="ignore")
    w.writeheader()
    for b in baris:
        w.writerow(b)
    return buf.getvalue().encode("utf-8")