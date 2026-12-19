"""Pencatatan uji pengguna secara anonim ke CSV lokal.

Yang dicatat: ID peserta (bukan nama), kode skenario, waktu mulai dan selesai,
keputusan yang dipilih pengguna, keputusan model, dan apakah benar. Tidak ada
data pribadi. Berkas ini alat bantu pencatatan, bukan penilai efektivitas;
analisis tetap dilakukan kelompok.
"""
import csv
import os
from datetime import datetime, timezone

from .paths import LOG_UJI

LOG = str(LOG_UJI)
KOLOM = ["waktu", "peserta", "skenario", "mulai", "selesai", "detik",
         "pilihan_pengguna", "prediksi_model", "benar", "catatan"]


def catat(peserta, skenario, mulai, pilihan_pengguna, prediksi_model,
          benar, catatan="", path=LOG):
    """Tambahkan satu baris catatan. Berkas dibuat bila belum ada."""
    selesai = datetime.now(timezone.utc)
    baris = {
        "waktu": selesai.isoformat(timespec="seconds"),
        "peserta": str(peserta)[:12],
        "skenario": str(skenario)[:8],
        "mulai": mulai.isoformat(timespec="seconds") if isinstance(mulai, datetime) else str(mulai),
        "selesai": selesai.isoformat(timespec="seconds"),
        "detik": round((selesai - mulai).total_seconds(), 1) if isinstance(mulai, datetime) else "",
        "pilihan_pengguna": pilihan_pengguna,
        "prediksi_model": prediksi_model,
        "benar": "ya" if benar else "tidak",
        "catatan": str(catatan)[:200].replace("\n", " "),
    }
    baru = not os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=KOLOM)
        if baru:
            w.writeheader()
        w.writerow(baris)
    return baris


def baca(path=LOG):
    """Baca kembali catatan sebagai list of dict, kosong bila belum ada."""
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))