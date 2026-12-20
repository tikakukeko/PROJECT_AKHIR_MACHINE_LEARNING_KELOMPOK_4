"""Tes riwayat prediksi: simpan, baca, cari, ekspor, dan kosongkan."""
import csv

import pytest

from src import history


@pytest.fixture(autouse=True)
def berkas_sementara(tmp_path, monkeypatch):
    """Arahkan riwayat ke berkas sementara supaya data asli tidak tersentuh."""
    monkeypatch.setattr(history, "BERKAS", tmp_path / "history.csv")
    yield


MEDIAN = {"pH": 7.2, "E.C": 1123.0, "TDS": 716.8, "SAR": 2.2, "Na": 94.0,
          "Ca": 56.0, "Mg": 43.8, "K": 3.3, "Cl": 150.0, "HCO3": 242.1,
          "CO3": 0.0, "SO4": 23.0}
HASIL = {"label": "moderately_suitable", "keyakinan": 0.9948, "ragu": False}


def test_kosong_di_awal():
    assert history.baca() == []
    assert history.ringkas()["total"] == 0


def test_simpan_dan_baca_terbaru_dulu():
    history.simpan(MEDIAN, HASIL)
    history.simpan(MEDIAN, dict(HASIL, label="unsuitable", keyakinan=0.81))
    baris = history.baca()
    assert len(baris) == 2
    assert baris[0]["label"] == "unsuitable", "baris terbaru harus di atas"
    assert baris[0]["sumber"] == "formulir"


def test_kolom_lengkap_dan_tanpa_data_pribadi():
    history.simpan(MEDIAN, HASIL, sumber="csv")
    with open(history.BERKAS, newline="", encoding="utf-8") as fh:
        kepala = next(csv.reader(fh))
    assert kepala == history.KOLOM
    for terlarang in ("ip", "nama", "email", "peserta"):
        assert terlarang not in kepala


def test_cari_menyaring_label_dan_teks():
    history.simpan(MEDIAN, HASIL)
    history.simpan(MEDIAN, dict(HASIL, label="unsuitable"), sumber="csv")
    assert len(history.cari(label=["unsuitable"])) == 1
    assert history.cari(label=[]) == []
    assert len(history.cari("csv")) == 1
    assert len(history.cari("tidak-ada-yang-cocok")) == 0


def test_ringkas_menghitung_sebaran():
    history.simpan(MEDIAN, HASIL)
    history.simpan(MEDIAN, HASIL)
    history.simpan(MEDIAN, dict(HASIL, label="unsuitable"))
    r = history.ringkas()
    assert r["total"] == 3
    assert r["sebaran"]["moderately_suitable"] == 2
    assert r["sebaran"]["unsuitable"] == 1


def test_ekspor_csv_dan_hapus():
    history.simpan(MEDIAN, HASIL)
    keluaran = history.ke_csv()
    assert b"waktu" in keluaran and b"moderately_suitable" in keluaran
    history.hapus_semua()
    assert history.baca() == []
    assert history.ringkas()["total"] == 0