"""Dua tes untuk fungsi validasi dan prediksi.

Yang diuji sengaja yang paling mudah salah: penerimaan nilai di luar batas
fisik, penanganan input bukan angka, dan konsistensi keluaran prediksi.
"""
import pandas as pd
import pytest

from src.predict import muat_model, prediksi
from src.validate import validasi


@pytest.fixture(scope="module")
def art():
    return muat_model()


@pytest.fixture(scope="module")
def contoh(art):
    # Median diambil dari data yang benar-benar dipakai model, bukan berkas lain,
    # supaya tes tidak ikut rusak saat dataset diganti.
    from src.data import muat_data
    df = muat_data()
    return {f: float(df[f].median()) for f in art["fitur"]}


def test_tolak_ph_di_luar_batas(contoh):
    nilai = dict(contoh)
    nilai["pH"] = 15.5
    galat, _ = validasi(nilai)
    assert any("keasaman" in g for g in galat), galat


def test_tolak_input_negatif(contoh):
    nilai = dict(contoh)
    nilai["TDS"] = -10
    galat, _ = validasi(nilai)
    assert any("padatan terlarut" in g for g in galat), galat


def test_tolak_teks(contoh):
    nilai = dict(contoh)
    nilai["SAR"] = "tinggi"
    galat, _ = validasi(nilai)
    assert any("harus berupa angka" in g for g in galat), galat


def test_nilai_normal_lolos(contoh):
    galat, _ = validasi(contoh)
    assert galat == []


def test_prediksi_mengembalikan_struktur_lengkap(contoh):
    h = prediksi(contoh)
    assert h["label"] in ("suitable", "moderately_suitable", "unsuitable")
    assert 0.0 <= h["keyakinan"] <= 1.0
    assert abs(sum(h["peluang"].values()) - 1.0) < 1e-6
    assert isinstance(h["ragu"], bool)


def test_prediksi_konsisten_untuk_input_sama(contoh):
    a, b = prediksi(contoh), prediksi(contoh)
    assert a["label"] == b["label"] and a["keyakinan"] == b["keyakinan"]


def test_fitur_sesuai_dan_tanpa_leakage(art):
    from src.data import FITUR, URUTAN_KELAS
    from src.model import KOLOM_TERLARANG
    assert art["fitur"] == FITUR
    assert not (set(art["fitur"]) & KOLOM_TERLARANG)
    assert list(art["kelas"]) == URUTAN_KELAS


def test_model_selaras_dengan_metrics(art):
    import json
    from src.paths import METRIK
    with open(METRIK, encoding="utf-8") as fh:
        m = json.load(fh)
    assert art["model_nama"] == m["model_dipakai"]["nama"]
    assert abs(art["ambang"] - m["model_dipakai"]["ambang_ragu"]) < 1e-3
    assert art["fitur"] == m["model_dipakai"]["fitur"]
    assert m["dataset"]["jumlah_data_terpakai"] == 2186
    assert "statistik_latih" in art and art["statistik_latih"]["n_baris"] == m["aktif"]["n_latih"]
    assert m["pemeriksaan_leakage"]["median_dan_batas_statistik_dari_data_latih"] is True
    assert m["E3_kronologis_2018_2019_ke_2020"]["n_latih"] + m["E3_kronologis_2018_2019_ke_2020"]["n_uji"] == 2186
    assert m["E4_lintas_musim"]["pra_ke_pasca"]["n_latih"] == 1085
    assert m["E4_lintas_musim"]["pra_ke_pasca"]["n_uji"] == 1101
    assert len(m["aktif"]["cv_contoh_salah"]) == min(10, m["aktif"]["cv_n_salah"])


def test_prediksi_membedakan_sampel_ekstrem(contoh):
    from src.data import URUTAN_KELAS
    rendah = dict(contoh, **{"E.C": 180.0, "TDS": 115.0, "SAR": 0.6, "Na": 14.0})
    tinggi = dict(contoh, **{"E.C": 4200.0, "TDS": 2688.0, "SAR": 18.0, "Na": 480.0})
    h_rendah = prediksi(rendah)
    h_tinggi = prediksi(tinggi)
    assert set(h_rendah["peluang"].keys()) == set(URUTAN_KELAS)
    assert h_rendah["label"] == "suitable"
    assert h_tinggi["label"] == "unsuitable"
    assert h_rendah["pemicu"] and h_tinggi["pemicu"]