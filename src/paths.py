"""Lokasi berkas proyek, dihitung dari posisi berkas ini.

Sebelumnya setiap modul menuliskan /home/ubuntu/pa-ml-id secara langsung. Itu
membuat hasil zip hanya bisa jalan di mesin tempat proyek dibuat. Dengan satu
titik ini, folder proyek bisa dipindah ke mana saja, termasuk ke laptop Windows,
tanpa mengubah kode.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = ROOT / "data"
MODEL_DIR = ROOT / "models"
METRIK = ROOT / "metrics.json"
MODEL = MODEL_DIR / "model.joblib"
LOG_UJI = ROOT / "usertest_log.csv"
DATA_MENTAH = DATA_DIR / "kualitas_air_telangana.csv"