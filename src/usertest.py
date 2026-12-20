"""Pencatatan uji pengguna dan ringkasan efektivitas sederhana ke CSV lokal.

Yang dicatat: ID peserta (bukan nama), kode skenario, waktu mulai dan selesai,
durasi penyelesaian (detik), keputusan yang dipilih pengguna, keputusan model,
dan apakah sesuai jawaban skenario. Tidak ada data pribadi.

Ringkasan efektivitas (ketepatan keputusan, rata-rata/median durasi) dipakai
untuk uji kegunaan awal, bukan bukti dampak luas dari sampel kecil.
"""
import csv
import io
import os
from datetime import datetime, timezone
from statistics import median
from typing import Any

from .paths import LOG_UJI

LOG = str(LOG_UJI)
KOLOM = ["waktu", "peserta", "skenario", "mulai", "selesai", "detik",
         "pilihan_pengguna", "prediksi_model", "benar", "catatan"]


def catat(peserta, skenario, mulai, pilihan_pengguna, prediksi_model,
          benar, catatan="", path=None):
    """Tambahkan satu baris catatan. Berkas dibuat bila belum ada."""
    path = LOG if path is None else path
    selesai = datetime.now(timezone.utc)
    detik = ""
    if isinstance(mulai, datetime):
        detik = round(max(0.0, (selesai - mulai).total_seconds()), 1)
    baris = {
        "waktu": selesai.isoformat(timespec="seconds"),
        "peserta": str(peserta).strip()[:12] or "P00",
        "skenario": str(skenario).strip()[:8],
        "mulai": mulai.isoformat(timespec="seconds") if isinstance(mulai, datetime) else str(mulai),
        "selesai": selesai.isoformat(timespec="seconds"),
        "detik": detik,
        "pilihan_pengguna": pilihan_pengguna,
        "prediksi_model": prediksi_model,
        "benar": "ya" if benar else "tidak",
        "catatan": str(catatan)[:200].replace("\n", " "),
    }
    baru = not os.path.exists(path) or os.path.getsize(path) == 0
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=KOLOM)
        if baru:
            w.writeheader()
        w.writerow(baris)
    return baris


def baca(path=None):
    """Baca kembali catatan sebagai list of dict, kosong bila belum ada."""
    path = LOG if path is None else path
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def ringkas(path=None):
    """Hitung ringkasan efektivitas sederhana dari log uji pengguna.

    Mengembalikan jumlah percobaan, jumlah peserta unik, ketepatan keputusan,
    rata-rata & median durasi penyelesaian (detik), serta rekap per peserta.
    """
    baris = baca(path)
    if not baris:
        return {
            "total": 0,
            "n_peserta": 0,
            "benar": 0,
            "ketepatan": 0.0,
            "rata_detik": None,
            "median_detik": None,
            "per_peserta": [],
            "catatan_sampel": "Belum ada catatan uji pengguna.",
        }

    benar = sum(1 for b in baris if str(b.get("benar", "")).strip().lower() == "ya")
    durasi = []
    for b in baris:
        try:
            d = float(b.get("detik", ""))
            if d >= 0:
                durasi.append(d)
        except (TypeError, ValueError):
            pass

    kelompok: dict[str, dict[str, Any]] = {}
    for b in baris:
        p = b.get("peserta", "-") or "-"
        item = kelompok.setdefault(p, {"peserta": p, "percobaan": 0, "benar": 0, "durasi": []})
        item["percobaan"] += 1
        if str(b.get("benar", "")).strip().lower() == "ya":
            item["benar"] += 1
        try:
            d = float(b.get("detik", ""))
            if d >= 0:
                item["durasi"].append(d)
        except (TypeError, ValueError):
            pass

    per_peserta = []
    for p, item in sorted(kelompok.items()):
        per_peserta.append({
            "peserta": p,
            "percobaan": item["percobaan"],
            "benar": item["benar"],
            "ketepatan": round(item["benar"] / item["percobaan"], 4),
            "rata_detik": round(sum(item["durasi"]) / len(item["durasi"]), 1) if item["durasi"] else None,
        })

    return {
        "total": len(baris),
        "n_peserta": len(kelompok),
        "benar": benar,
        "ketepatan": round(benar / len(baris), 4),
        "rata_detik": round(sum(durasi) / len(durasi), 1) if durasi else None,
        "median_detik": round(float(median(durasi)), 1) if durasi else None,
        "per_peserta": per_peserta,
        "catatan_sampel": (
            f"Rekap dari {len(kelompok)} peserta ({len(baris)} percobaan). "
            "Sampel kecil hanya untuk uji kegunaan awal, bukan bukti dampak luas."
        ),
    }


def ke_csv(baris=None, path=None):
    """Hasilkan CSV (bytes) dari log uji pengguna untuk diunduh."""
    baris = baca(path) if baris is None else baris
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=KOLOM, extrasaction="ignore")
    w.writeheader()
    for b in baris:
        w.writerow(b)
    return buf.getvalue().encode("utf-8")


def hapus_semua(path=None):
    """Hapus berkas log uji pengguna agar pengujian bisa dimulai dari nol."""
    path = LOG if path is None else path
    if os.path.exists(path):
        os.remove(path)
    return True