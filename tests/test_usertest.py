"""Tes skenario uji pengguna, pencatatan efektivitas, dan alur UI Streamlit."""
from datetime import datetime, timedelta, timezone

import pytest

from src import history, scenarios, usertest


@pytest.fixture
def log_sementara(tmp_path):
    return str(tmp_path / "usertest_log.csv")


def test_skenario_mencakup_tiga_kelas():
    daftar = scenarios.daftar_skenario()
    assert len(daftar) == 6
    jawaban = {s["jawaban"] for s in daftar}
    assert jawaban == {"suitable", "moderately_suitable", "unsuitable"}
    for s in daftar:
        assert len(s["nilai"]) == 12


def test_usertest_kosong_di_awal(log_sementara):
    assert usertest.baca(log_sementara) == []
    r = usertest.ringkas(log_sementara)
    assert r["total"] == 0 and r["n_peserta"] == 0 and r["ketepatan"] == 0.0


def test_usertest_catat_ringkas_ekspor_dan_hapus(log_sementara):
    awal1 = datetime.now(timezone.utc) - timedelta(seconds=12)
    awal2 = datetime.now(timezone.utc) - timedelta(seconds=24)
    usertest.catat("P01", "S1", awal1, "Suitable, layak untuk irigasi",
                   "suitable", True, "cepat paham", path=log_sementara)
    usertest.catat("P02", "S5", awal2, "Moderately Suitable, cukup layak",
                   "unsuitable", False, "ragu di EC", path=log_sementara)

    r = usertest.ringkas(log_sementara)
    assert r["total"] == 2
    assert r["n_peserta"] == 2
    assert r["benar"] == 1
    assert r["ketepatan"] == 0.5
    assert r["rata_detik"] is not None and r["rata_detik"] >= 10.0
    assert r["median_detik"] is not None
    assert len(r["per_peserta"]) == 2
    assert "bukan bukti dampak luas" in r["catatan_sampel"]

    csv_bytes = usertest.ke_csv(path=log_sementara)
    assert b"peserta" in csv_bytes and b"P01" in csv_bytes and b"P02" in csv_bytes

    usertest.hapus_semua(log_sementara)
    assert usertest.baca(log_sementara) == []


def test_streamlit_semua_halaman_dan_mode_uji(tmp_path, monkeypatch):
    """Uji 6 halaman Streamlit + alur muat skenario Mode Uji Pengguna tanpa galat."""
    from streamlit.testing.v1 import AppTest

    monkeypatch.setattr(history, "BERKAS", tmp_path / "history.csv")
    log_tmp = str(tmp_path / "usertest_log.csv")
    monkeypatch.setattr(usertest, "LOG", log_tmp)

    at = AppTest.from_file("app.py", default_timeout=20)
    at.run()
    assert not at.exception, at.exception

    # Kunjungi semua 6 halaman
    for halaman in ["Beranda", "Prediksi", "Analisis", "Riwayat", "Evaluasi Model", "Tentang"]:
        at.sidebar.radio[0].set_value(halaman).run()
        assert not at.exception, f"Galat di halaman {halaman}: {at.exception}"

    # Aktifkan Mode Uji Pengguna dan muat skenario S5 (Unsuitable) dari halaman Tentang
    at.sidebar.toggle[0].set_value(True).run()
    assert not at.exception, at.exception
    daftar = scenarios.daftar_skenario()
    s5_label = f"{daftar[4]['kode']}: {daftar[4]['nama']}"
    at.sidebar.selectbox[0].set_value(s5_label).run()
    at.sidebar.button(key="muat_skenario").click().run()
    assert not at.exception, at.exception
    # Harus otomatis berpindah ke Prediksi dan mengisi input formulir sesuai S5
    assert at.session_state["nav"] == "Prediksi"
    assert abs(at.session_state["in_E.C"] - daftar[4]["nilai"]["E.C"]) < 1e-6

    # Jalankan prediksi lalu simpan catatan uji (ke log sementara)
    at.button[0].click().run()
    assert not at.exception, at.exception
    assert at.session_state["hasil"] is not None
    assert at.session_state["hasil"]["label"] == "unsuitable"
    at.button(key="simpan_catatan_uji").click().run()
    assert not at.exception, at.exception
    assert at.session_state["uji_tersimpan"] is True
    assert usertest.ringkas(log_tmp)["total"] == 1
