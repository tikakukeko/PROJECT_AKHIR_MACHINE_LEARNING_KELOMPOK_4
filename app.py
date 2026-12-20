"""AquaCheck: aplikasi klasifikasi kesesuaian air irigasi.

Enam halaman: Beranda, Prediksi, Analisis, Riwayat, Evaluasi Model, Tentang.
Logika prediksi, validasi, riwayat, dan penjelasan ada di src/ supaya bisa diuji
tanpa Streamlit. Semua angka performa dibaca dari metrics.json; tidak ada angka
yang ditulis di kode ini.
"""
import json
import os
from datetime import datetime, timezone
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, MaxNLocator
import pandas as pd
import streamlit as st

from src.data import (LABEL, NAMA_AWAM, PERTANYAAN, SATUAN, URUTAN_KELAS,
                      muat_data, ringkas)
from src.predict import muat_model, prediksi
from src.scenarios import daftar_skenario
from src import history, ui
from src.usertest import (catat, baca as baca_uji, ringkas as ringkas_uji,
                          ke_csv as ke_csv_uji, hapus_semua as hapus_uji)
from src.validate import validasi
from src.paths import METRIK as _METRIK, ROOT

METRIK_PATH = str(_METRIK)
BASE = str(ROOT)

WARNA = {"suitable": "#1F7A3D", "moderately_suitable": "#8A6D00",
         "unsuitable": "#A3231B"}
JUDUL_HASIL = {
    "suitable": "Suitable, layak untuk irigasi",
    "moderately_suitable": "Moderately Suitable, cukup layak",
    "unsuitable": "Unsuitable, tidak layak untuk irigasi",
}
LABEL_PENDEK = {"suitable": "Suitable", "moderately_suitable": "Moderately Suitable",
                "unsuitable": "Unsuitable"}
IKON = {"suitable": "✅", "moderately_suitable": "⚠️", "unsuitable": "⛔"}

NAV = ["Beranda", "Prediksi", "Analisis", "Riwayat", "Evaluasi Model", "Tentang"]

st.set_page_config(page_title="AquaCheck", page_icon="💧", layout="wide")

plt.rcParams.update({
    "figure.facecolor": "#FFFFFF", "axes.facecolor": "#FFFFFF",
    "axes.edgecolor": "#DCEAF3", "axes.labelcolor": "#48627A",
    "xtick.color": "#48627A", "ytick.color": "#48627A",
    "text.color": "#0B2233", "font.size": 9,
    "axes.grid": False, "figure.dpi": 110,
})


BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt",
         "Nov", "Des"]


def waktu_id(iso):
    """ISO UTC dari riwayat ke bentuk yang enak dibaca: 18 Des 2026, 07.47 UTC."""
    try:
        d = datetime.fromisoformat(iso)
    except ValueError:
        return iso
    return f"{d.day} {BULAN[d.month - 1]} {d.year}, {d.hour:02d}.{d.minute:02d} UTC"


def angka_id(nilai, desimal=2):
    """Format angka dengan koma desimal, sesuai penulisan Indonesia."""
    return f"{nilai:.{desimal}f}".replace(".", ",")


@st.cache_data
def data_latih():
    return muat_data()


@st.cache_data
def statistik_data():
    return ringkas(data_latih())


@st.cache_data
def _metrik_cached(_mtime):
    with open(METRIK_PATH, encoding="utf-8") as fh:
        return json.load(fh)


def metrik():
    if not os.path.exists(METRIK_PATH):
        return None
    return _metrik_cached(os.path.getmtime(METRIK_PATH))


def baris_aktif(m):
    """Satu-satunya sumber metrik untuk model yang dipakai aplikasi."""
    return next(h for h in m["E1_semua_fitur"]["hasil"]
                if h["model"] == m["model_dipakai"]["nama"])


def _muat_artefak() -> dict[str, Any]:
    try:
        return muat_model()
    except FileNotFoundError:
        st.error("Model belum tersedia. Jalankan `python -m src.model` lalu muat ulang halaman.")
        st.stop()
    except (TypeError, ValueError, OSError) as err:
        st.error(f"Model tidak kompatibel dengan versi library lokal ({err}). "
                 "Jalankan `python -m src.model` lalu muat ulang halaman.")
        st.stop()
    raise SystemExit(1)


art: dict[str, Any] = _muat_artefak()

M = metrik()
AKTIF = baris_aktif(M) if M else None

ui.suntik_css()


def pergi(nama):
    """Pindah halaman lewat callback, bukan menulis state setelah widget dibuat."""
    st.session_state["nav"] = nama


def muat_skenario_cb(skenario):
    """Muat sampel skenario ke state formulir dan pindah ke Prediksi lewat callback."""
    st.session_state["nilai"] = dict(skenario["nilai"])
    for f, v in skenario["nilai"].items():
        st.session_state[f"in_{f}"] = float(v)
    st.session_state["kode_skenario"] = skenario["kode"]
    st.session_state["jawaban"] = skenario["jawaban"]
    st.session_state["mulai"] = datetime.now(timezone.utc)
    st.session_state["hasil"] = None
    st.session_state["uji_tersimpan"] = False
    st.session_state["nav"] = "Prediksi"


# ------------------------------------------------------------------ rel kiri
with st.sidebar:
    st.markdown(
        "<div style='font-size:20px;font-weight:700;color:#0E3A5C;letter-spacing:-.01em'>"
        "AquaCheck</div>"
        "<div style='font-size:12.5px;color:#48627A;margin-bottom:14px'>"
        "Water Quality ML</div>", unsafe_allow_html=True)
    halaman = st.radio("Navigasi", NAV, key="nav", label_visibility="collapsed")
    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
    if M and AKTIF:
        st.caption(f"Model aktif: {M['model_dipakai']['nama'].replace('_', ' ')} · "
                   f"{M['dataset']['ringkas']['n_baris']} sampel")
    st.divider()
    with st.expander("Mode uji pengguna"):
        st.caption("Mencatat pilihan peserta & durasi ke CSV lokal, tanpa data pribadi.")
        mode_uji = st.toggle("Aktifkan mode uji", key="mode_uji")
        if mode_uji:
            st.text_input("ID peserta", value="P01", max_chars=8, key="uji_peserta")
            skenario_uji = daftar_skenario()
            pilihan_skenario = [f"{s['kode']}: {s['nama']}" for s in skenario_uji]
            pilih = st.selectbox("Skenario", pilihan_skenario, key="uji_pilih_skenario")
            aktif_skenario = skenario_uji[pilihan_skenario.index(pilih)]
            st.button("Muat sampel skenario", key="muat_skenario",
                      on_click=muat_skenario_cb, args=(aktif_skenario,),
                      use_container_width=True)
            if st.session_state.get("kode_skenario"):
                st.caption(f"Skenario {st.session_state['kode_skenario']} termuat. "
                           "Jawaban sebenarnya tidak ditampilkan.")
            ru = ringkas_uji()
            st.caption(f"Catatan tersimpan: {ru['total']} baris ({ru['n_peserta']} peserta).")
            if ru["total"] > 0:
                rata_teks = f"{angka_id(ru['rata_detik'], 1)} dtk" if ru["rata_detik"] is not None else "-"
                st.caption(
                    f"Efektivitas awal: ketepatan {ru['benar']}/{ru['total']} "
                    f"({angka_id(ru['ketepatan'] * 100, 1)}%), rata-rata {rata_teks}."
                )
                st.caption("Sampel kecil hanya untuk uji kegunaan awal, bukan bukti dampak luas.")
                st.download_button("Unduh log uji (CSV)", ke_csv_uji(),
                                   file_name="usertest_log.csv", mime="text/csv",
                                   use_container_width=True)
                yakin_uji = st.checkbox("Konfirmasi reset log uji", key="yakin_reset_uji")
                if st.button("Reset log uji", disabled=not yakin_uji, use_container_width=True):
                    hapus_uji()
                    st.session_state["uji_tersimpan"] = False
                    st.rerun()
    st.caption("Perkiraan berbasis data, bukan sertifikasi. Keputusan penting "
               "tetap perlu uji laboratorium.")


# ------------------------------------------------------------------- beranda
def halaman_beranda():
    if not M or not AKTIF:
        st.error("Berkas metrik belum ada. Jalankan `python -m src.model` lebih dulu.")
        return
    s = statistik_data()
    ui.hero("Water Quality ML",
            "Kenali kualitas air untuk irigasi",
            "Analisis 12 parameter air dengan machine learning untuk menilai kesesuaian "
            "air irigasi, lengkap dengan alasan dan tingkat keyakinan.",
            [
                {"angka": f"{s['n_baris']:,}".replace(",", "."), "label": "Data sampel",
                 "ket": "air tanah berlabel USSL"},
                {"angka": str(len(art["fitur"])), "label": "Parameter",
                 "ket": "pH, EC, TDS, SAR, ion"},
                {"angka": str(len(URUTAN_KELAS)), "label": "Kategori",
                 "ket": "Suitable, Moderately, Unsuitable"},
            ])

    kiri, kanan = st.columns([1.15, 1], gap="large")
    with kiri:
        st.markdown("### Mulai dari mana")
        st.write("**Prediksi** untuk menilai satu sampel air. Isi 12 parameter, "
                 "dapatkan kategori, probabilitas, dan parameter yang paling memicu.")
        st.write("**Analisis** untuk melihat sebaran data latih. **Riwayat** menyimpan "
                 "hasil prediksi Anda. **Evaluasi Model** memuat akurasi dan kesalahan model.")
        c1, c2 = st.columns(2)
        c1.button("Isi data air", type="primary", use_container_width=True,
                  on_click=pergi, args=("Prediksi",))
        c2.button("Lihat analisis data", use_container_width=True,
                  on_click=pergi, args=("Analisis",))
    with kanan:
        ui.panel("Ringkasan dataset",
                 f"{M['dataset']['nama']}. Lisensi {M['dataset'].get('lisensi', 'CC0')}. "
                 f"Target: {M['target']['definisi']}.")
        ui.panel("Model aktif",
                 f"{M['model_dipakai']['nama'].replace('_', ' ')} dengan "
                 f"{len(M['model_dipakai']['fitur'])} fitur. Akurasi data uji "
                 f"{angka_id(AKTIF['test_accuracy'], 3)}, recall Unsuitable "
                 f"{angka_id(AKTIF['test_recall_unsuitable'], 3)}.")

    ui.pemisah()
    st.markdown("### Sebaran kategori pada dataset")
    kol = st.columns(len(URUTAN_KELAS))
    for i, k in enumerate(URUTAN_KELAS):
        n = s["sebaran_target"].get(k, 0)
        pct = 100 * n / s["n_baris"]
        kol[i].markdown(
            f"<div class='aq-stat'><div class='n' style='color:{WARNA[k]}'>{n}</div>"
            f"<div class='l'>{LABEL_PENDEK[k]}</div>"
            f"<div class='k'>{angka_id(pct, 1)}% dari total dataset</div></div>",
            unsafe_allow_html=True)
    st.caption("Angka di atas dibaca dari dataset final & metrics.json, bukan ditulis di kode.")


# ------------------------------------------------------------------ prediksi
def halaman_prediksi():
    ui.kepala("Prediksi", "Masukkan hasil pengukuran air. Hasil muncul lengkap dengan "
                          "alasan dan tingkat keyakinan.")
    st.caption("Parameter ini tidak bisa dikira-kira. EC diukur dengan EC meter, pH dengan "
               "pH meter, sedangkan Na, Ca, Mg, Cl, HCO3, CO3, dan SO4 memerlukan uji "
               "laboratorium air.")

    nilai_awal = st.session_state.get("nilai", {})
    nilai = {}
    # Satu baris tiga kolom, bukan tiga kolom panjang. Di ponsel Streamlit
    # menumpuk isi kolom dari atas ke bawah, jadi kolom panjang membuat urutan
    # parameter melompat (pH, SAR, Mg, ...). Dengan baris, urutannya tetap.
    for mulai in range(0, len(art["fitur"]), 3):
        kolom = st.columns(3, gap="large")
        for j, f in enumerate(art["fitur"][mulai:mulai + 3]):
            bawaan = float(nilai_awal.get(f, art["median"].get(f, 0.0)))
            satuan = SATUAN.get(f, "")
            teks_satuan = "" if satuan in ("", "tanpa satuan") else f" ({satuan})"
            nilai[f] = kolom[j].number_input(
                f"{NAMA_AWAM.get(f, f)}{teks_satuan}", value=bawaan, step=0.1,
                format="%.2f", help=PERTANYAAN.get(f, ""), key=f"in_{f}")
    st.caption("Nilai bawaan adalah nilai tengah data latih. Kolom angka memakai titik "
               "sebagai desimal, sedangkan hasil dan tabel memakai koma.")

    if st.button("Cek kondisi air", type="primary"):
        stat_latih = art.get("statistik_latih") or statistik_data()
        galat, peringatan = validasi(nilai, stat_latih, art["fitur"])
        for g in galat:
            st.error(g)
        for p in peringatan:
            st.warning(p)
        if not galat:
            hasil = prediksi(nilai)
            st.session_state["hasil"] = hasil
            st.session_state["nilai_terakhir"] = nilai
            history.simpan(nilai, hasil, sumber="formulir")

    hasil = st.session_state.get("hasil")
    if not hasil:
        ui.panel("Belum ada hasil",
                 "Isi parameter di atas lalu tekan Cek kondisi air. Kalau belum punya hasil "
                 "ukur, nilai bawaan bisa dipakai untuk mencoba alur aplikasi.")
    else:
        ui.pemisah()
        st.markdown("### Hasil prediksi")
        if hasil["ragu"]:
            ui.kotak_hasil(
                "Belum bisa disimpulkan",
                "Perlu uji laboratorium",
                f"Keyakinan model {angka_id(hasil['keyakinan']*100, 1)}%, di bawah ambang "
                f"{angka_id(hasil['ambang']*100, 1)}%. Dua hasil terdekat: "
                f"{JUDUL_HASIL[hasil['label']].split(',')[0]} "
                f"({angka_id(hasil['peluang'][hasil['label']]*100, 1)}%) dan "
                f"{JUDUL_HASIL[hasil['label_kedua']].split(',')[0]} "
                f"({angka_id(hasil['peluang'][hasil['label_kedua']]*100, 1)}%).",
                warna="#8A6D00")
        else:
            ui.kotak_hasil(
                f"Keyakinan model {angka_id(hasil['keyakinan']*100, 1)}%",
                f"{IKON[hasil['label']]} {JUDUL_HASIL[hasil['label']]}",
                "Hasil ini dihitung dari nilai yang sedang tampil di formulir. "
                "Tersimpan di halaman Riwayat.",
                warna=WARNA[hasil["label"]])

        st.markdown("#### Peluang tiap kategori")
        peluang = pd.DataFrame({
            "kategori": [LABEL_PENDEK[k] for k in hasil["peluang"]],
            "peluang": [f"{angka_id(p*100, 1)}%" for p in hasil["peluang"].values()],
        })
        st.dataframe(peluang, hide_index=True, use_container_width=True)
        st.caption("Peluang dibulatkan ke satu desimal, jadi jumlahnya bisa sedikit di atas "
                   "atau di bawah 100%.")

        st.markdown("#### Mengapa hasilnya begini")
        pemicu = hasil["pemicu"]
        if pemicu:
            for p in pemicu:
                med = p["median"] if p["median"] is not None else p["nilai"]
                selisih = (p["nilai"] - med) / med if med else 0.0
                if abs(selisih) <= 0.02:
                    posisi = "sama dengan nilai biasa"
                elif selisih > 0:
                    posisi = "di atas nilai biasa"
                else:
                    posisi = "di bawah nilai biasa"
                satuan = SATUAN.get(p["fitur"], "")
                satuan = "" if satuan in ("", "tanpa satuan") else f" {satuan}"
                if p.get("arah") == "kecil":
                    kalimat = ("Nilai ini berada di kisaran biasa, jadi pengaruhnya kecil "
                               "terhadap hasil.")
                else:
                    kalimat = ("Parameter ini mendorong hasil ke arah "
                               f"**{LABEL_PENDEK[hasil['label']]}**.")
                st.write(f"- **{NAMA_AWAM.get(p['fitur'], p['fitur'])}** = "
                         f"{angka_id(p['nilai'])}{satuan}, {posisi} "
                         f"({angka_id(med)}). {kalimat}")
            fig, ax = plt.subplots(figsize=(6, 0.42 * len(pemicu) + 0.9))
            nama_f = [NAMA_AWAM.get(p["fitur"], p["fitur"]) for p in pemicu][::-1]
            besar = [abs(p["kontribusi"]) for p in pemicu][::-1]
            batang = ax.barh(nama_f, besar, color="#146C94")
            for b, v in zip(batang, besar):
                ax.text(v + max(besar) * 0.02, b.get_y() + b.get_height() / 2,
                        angka_id(v), va="center", fontsize=7.5, color="#48627A")
            ax.set_xlabel("besar pengaruh terhadap hasil (nilai mutlak)")
            ax.set_xlim(0, max(besar) * 1.18 if max(besar) > 0 else 1)
            # Locator eksplisit: tanpa ini matplotlib mengulang label 0,1 dua kali
            # karena jarak tick jatuh di antara dua desimal.
            ax.xaxis.set_major_locator(MaxNLocator(nbins=5, steps=[1, 2, 2.5, 5, 10]))
            ax.xaxis.set_major_formatter(
                FuncFormatter(lambda v, p: f"{v:.2f}".replace(".", ",")))
            ax.tick_params(labelsize=8)
            for s in ("top", "right"):
                ax.spines[s].set_visible(False)
            st.pyplot(fig)
            plt.close(fig)
            st.caption("Pengaruh ini pola dari data, bukan bukti sebab-akibat, dan bukan "
                       "pengganti uji laboratorium.")
        else:
            st.write("Tidak ada satu parameter pun yang menonjol. Hasil ini mengikuti pola "
                     "umum data latih.")

        if st.session_state.get("mode_uji") and st.session_state.get("kode_skenario"):
            st.divider()
            st.markdown(f"#### Pencatatan uji pengguna — Skenario {st.session_state['kode_skenario']}")
            opsi_uji = list(JUDUL_HASIL.values()) + ["Perlu uji laboratorium (zona ragu)"]
            pilihan = st.radio("Catat keputusan peserta:", opsi_uji, horizontal=True,
                               key="uji_pilihan_keputusan")
            catatan = st.text_input("Catatan pengamat (opsional)", max_chars=120,
                                    key="uji_catatan_pengamat")
            if st.session_state.get("uji_tersimpan"):
                st.info("Catatan untuk skenario ini sudah tersimpan. Pilih skenario berikutnya "
                        "di Mode uji pengguna (sidebar) untuk melanjutkan.")
            elif st.button("Simpan catatan uji", key="simpan_catatan_uji"):
                kode = st.session_state["kode_skenario"]
                jawaban = st.session_state.get("jawaban")
                id_peserta = st.session_state.get("uji_peserta", "P01")
                kunci = next((k for k, v in JUDUL_HASIL.items() if v == pilihan), "ragu")
                tersimpan = catat(
                    id_peserta,
                    kode,
                    st.session_state.get("mulai", datetime.now(timezone.utc)),
                    pilihan,
                    hasil["label"],
                    kunci == jawaban,
                    catatan,
                )
                st.session_state["uji_tersimpan"] = True
                st.success(f"Catatan peserta {id_peserta} ({kode}) tersimpan "
                           f"(durasi {tersimpan['detik']} detik).")

    st.divider()
    with st.expander("Unggah CSV untuk banyak sampel sekaligus"):
        st.write("Kolom yang dibutuhkan: " + ", ".join(art["fitur"]) +
                 ". Kolom lain diabaikan.")
        contoh = data_latih()[art["fitur"]].head(5)
        st.download_button("Unduh contoh CSV", contoh.to_csv(index=False).encode(),
                           file_name="contoh_input.csv", mime="text/csv")
        simpan_batch = st.checkbox("Simpan setiap baris ke Riwayat", value=False)
        berkas = st.file_uploader("Pilih berkas CSV", type=["csv"])
        if berkas:
            try:
                masuk = pd.read_csv(berkas)
                masuk.columns = [c.strip() for c in masuk.columns]
                kurang = [c for c in art["fitur"] if c not in masuk.columns]
                if kurang:
                    st.error("Kolom berikut tidak ditemukan: " + ", ".join(kurang))
                elif masuk.empty:
                    st.error("Berkas kosong, tidak ada baris untuk diproses.")
                else:
                    baris_hasil = []
                    for nomor, (_, r) in enumerate(masuk.iterrows(), start=1):
                        isi = {f: r.get(f) for f in art["fitur"]}
                        galat, _ = validasi(isi, fitur=art["fitur"])
                        if galat:
                            baris_hasil.append({"baris": nomor, "hasil": "tidak dihitung",
                                                "keyakinan": "", "alasan": "; ".join(galat)[:160]})
                        else:
                            bersih = {f: float(r[f]) for f in art["fitur"]}
                            h = prediksi(bersih)
                            if simpan_batch:
                                history.simpan(bersih, h, sumber="csv")
                            baris_hasil.append({
                                "baris": nomor,
                                "hasil": "perlu uji lab" if h["ragu"]
                                         else LABEL_PENDEK[h["label"]],
                                "keyakinan": f"{h['keyakinan']*100:.0f}%",
                                "alasan": ", ".join(
                                    NAMA_AWAM.get(str(p["fitur"]), str(p["fitur"]))
                                    for p in h["pemicu"]
                                ) or "-",
                            })
                    keluaran = pd.DataFrame(baris_hasil)
                    st.dataframe(keluaran, hide_index=True, use_container_width=True)
                    st.download_button("Unduh hasil CSV", keluaran.to_csv(index=False).encode(),
                                       file_name="hasil_prediksi.csv", mime="text/csv")
            except (ValueError, KeyError, TypeError):
                st.error("Berkas tidak bisa dibaca sebagai CSV. Periksa pemisah kolom dan "
                         "judul kolomnya.")
    st.info("Ini perkiraan berbasis data, bukan sertifikasi. Untuk keputusan penting, "
            "lakukan uji laboratorium.")


# ------------------------------------------------------------------ analisis
def halaman_analisis():
    ui.kepala("Analisis data", "Tiga grafik dari dataset final, masing-masing menjawab satu "
                               "pertanyaan.")
    df = data_latih()
    s = statistik_data()
    stat_latih: dict[str, Any] = art.get("statistik_latih") or s
    st.caption(f"{s['n_baris']} sampel air tanah Telangana, India (pra & pasca-monsun 2018, 2019, "
               f"dan 2020; bukan air sungai Indonesia). Sebaran: " +
               ", ".join(f"{LABEL_PENDEK[k]} {v}" for k, v in s["sebaran_target"].items()) + ".")

    kiri, kanan = st.columns(2, gap="large")
    with kiri:
        fig, ax = plt.subplots(figsize=(5, 3.2))
        urut = [k for k in URUTAN_KELAS if k in s["sebaran_target"]]
        ax.bar([LABEL_PENDEK[k] for k in urut], [s["sebaran_target"][k] for k in urut],
               color=[WARNA[k] for k in urut])
        ax.set_ylabel("jumlah sampel")
        ax.tick_params(labelsize=8)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        st.pyplot(fig)
        plt.close(fig)
        st.caption("Menjawab: seberapa seimbang kelasnya. Moderately Suitable mendominasi, "
                   "Unsuitable hanya sekitar sepersepuluh data.")
    with kanan:
        fig, ax = plt.subplots(figsize=(5, 3.2))
        for k in URUTAN_KELAS:
            sub = df[df["target"] == k]
            if len(sub):
                ax.scatter(sub["E.C"], sub["SAR"], s=12, alpha=.65, label=LABEL_PENDEK[k],
                           color=WARNA[k])
        ax.set_xlabel("EC, salinitas (uS/cm)")
        ax.set_ylabel("SAR, rasio sodium")
        ax.legend(fontsize=7)
        ax.tick_params(labelsize=8)
        st.pyplot(fig)
        plt.close(fig)
        st.caption("Menjawab: apakah EC dan SAR memisahkan kelas. Sampel Unsuitable bergerak "
                   "ke kanan atas, ke salinitas dan sodium tinggi.")

    fig, ax = plt.subplots(figsize=(8, 3.2))
    kol = ["E.C", "SAR", "TDS", "Na", "Cl", "pH", "HCO3", "SO4"]
    kor = df[kol].corrwith((df["target"] == "unsuitable").astype(int))
    kor_vals = kor.to_numpy(dtype=float)
    ax.bar([NAMA_AWAM.get(k, k) for k in kol], kor_vals,
           color=["#A3231B" if v > 0 else "#146C94" for v in kor_vals])
    ax.axhline(0, color="#0B2233", lw=.8)
    ax.tick_params(axis="x", labelrotation=18, labelsize=7.5)
    ax.set_ylabel("korelasi dengan Unsuitable")
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    st.pyplot(fig)
    plt.close(fig)
    st.caption("Menjawab: parameter mana yang bergerak searah dengan status tidak layak. "
               "Ini korelasi, bukan sebab-akibat.")

    if st.session_state.get("nilai_terakhir"):
        st.markdown("### Posisi pengukuran terakhir Anda")
        banding = [{"parameter": NAMA_AWAM.get(f, f),
                    "nilai Anda": round(st.session_state["nilai_terakhir"][f], 2),
                    "median data latih": round(stat_latih["median"][f], 2),
                    "persentil 5-95 latih": f"{stat_latih['p05'][f]:g} - {stat_latih['p95'][f]:g}"}
                   for f in art["fitur"]]
        st.dataframe(pd.DataFrame(banding), hide_index=True, use_container_width=True)
    else:
        ui.panel("Belum ada pengukuran",
                 "Lakukan satu prediksi lebih dulu, lalu tabel perbandingan nilai Anda "
                 "terhadap data latih muncul di sini.")


# ------------------------------------------------------------------- riwayat
def halaman_riwayat():
    ui.kepala("Riwayat", "Semua prediksi yang Anda jalankan, tersimpan lokal di perangkat "
                         "server ini. Tidak ada data pribadi yang dicatat.")
    r = history.ringkas()
    if r["total"] == 0:
        ui.panel("Riwayat masih kosong",
                 "Setiap prediksi yang berhasil akan tersimpan otomatis. Coba satu sampel "
                 "dulu di halaman Prediksi.")
        st.button("Buka halaman Prediksi", type="primary", on_click=pergi, args=("Prediksi",))
        return

    kol = st.columns(4)
    kol[0].metric("Total prediksi", r["total"])
    for i, k in enumerate(URUTAN_KELAS):
        kol[i + 1].metric(LABEL_PENDEK[k], r["sebaran"].get(k, 0))
    st.caption(f"Catatan terakhir: {waktu_id(r['terakhir'])}")

    st.markdown("### Cari dan saring")
    c1, c2 = st.columns([2, 2])
    teks = c1.text_input("Cari (tanggal, sumber, atau kategori)", "")
    pilih_kategori = c2.multiselect("Kategori", [LABEL_PENDEK[k] for k in URUTAN_KELAS],
                                    default=[LABEL_PENDEK[k] for k in URUTAN_KELAS])
    balik = {v: k for k, v in LABEL_PENDEK.items()}
    label_saring = [balik[x] for x in pilih_kategori]
    baris = history.cari(teks, label_saring)

    if not baris:
        st.warning("Tidak ada baris yang cocok dengan saringan itu. Ubah kata kunci atau "
                   "kategori.")
    else:
        tabel = pd.DataFrame([{
            "waktu": waktu_id(b["waktu"]),
            "sumber": b["sumber"],
            "kategori": LABEL_PENDEK.get(b["label"], b["label"]),
            "keyakinan": f"{angka_id(float(b['keyakinan'])*100, 1)}%",
            "ragu": "ya" if b["ragu"] == "1" else "tidak",
            "EC": b["E.C"], "SAR": round(float(b["SAR"]), 2) if b["SAR"] else "",
            "pH": b["pH"],
        } for b in baris])
        st.dataframe(tabel, hide_index=True, use_container_width=True)
        st.caption(f"Menampilkan {len(baris)} dari {r['total']} baris, terbaru di atas.")

    d1, d2 = st.columns([1, 1])
    d1.download_button("Unduh riwayat (CSV)", history.ke_csv(baris),
                       file_name="riwayat_aquacheck.csv", mime="text/csv",
                       use_container_width=True)
    with d2:
        yakin = st.checkbox("Saya yakin ingin menghapus semua riwayat")
        if st.button("Hapus semua riwayat", disabled=not yakin, use_container_width=True):
            history.hapus_semua()
            st.success("Riwayat dikosongkan.")
            st.rerun()


# ------------------------------------------------------------ evaluasi model
def halaman_evaluasi():
    ui.kepala("Evaluasi model", "Angka di halaman ini hanya untuk model yang dipakai "
                                 "aplikasi. Model pembanding ditandai terpisah.")
    if not M or not AKTIF:
        st.error("Berkas metrik belum ada. Jalankan `python -m src.model` lebih dulu. "
                 "Halaman ini tidak menampilkan angka apa pun sebelum itu.")
        return

    nama_aktif = M["model_dipakai"]["nama"]
    st.caption(f"Model aktif: **{nama_aktif.replace('_', ' ')}**, dilatih dari "
               f"{AKTIF['n_latih']} sampel latih (dari {M['dataset']['ringkas']['n_baris']} "
               f"total sampel), diuji pada {AKTIF['n_uji']} sampel yang tidak dipakai saat latihan.")

    kol = st.columns(4)
    for i, (label, nilai) in enumerate([
            ("Akurasi", AKTIF["test_accuracy"]),
            ("Macro-F1", AKTIF["test_macro_f1"]),
            ("Presisi Unsuitable", AKTIF["test_precision_unsuitable"]),
            ("Recall Unsuitable", AKTIF["test_recall_unsuitable"])]):
        kol[i].markdown(
            f"<div class='aq-stat'><div class='n'>{angka_id(nilai, 3)}</div>"
            f"<div class='l'>{label}</div><div class='k'>data uji</div></div>",
            unsafe_allow_html=True)

    st.markdown("#### Perbandingan algoritma")
    baris = []
    daftar_eksp = [("E1_semua_fitur", "E1 (12 fitur)"),
                   ("E2_tanpa_ec_sar", "E2 (tanpa EC dan SAR)")]
    if M.get("E3_kronologis_2018_2019_ke_2020"):
        daftar_eksp.append(("E3_kronologis_2018_2019_ke_2020", "E3 (kronologis 2018-2019 → 2020)"))
    for kunci, nama_eksperimen in daftar_eksp:
        for h in M[kunci]["hasil"]:
            baris.append({
                "status": "AKTIF" if (kunci == "E1_semua_fitur" and h["model"] == nama_aktif)
                          else "pembanding",
                "eksperimen": nama_eksperimen,
                "model": h["model"].replace("_", " "),
                "CV recall Unsuitable": angka_id(h.get("cv_recall_unsuitable", 0.0), 3),
                "CV macro-F1": angka_id(h["cv_macro_f1"], 3),
                "akurasi": angka_id(h["test_accuracy"], 3),
                "macro-F1 uji": angka_id(h["test_macro_f1"], 3),
                "recall Unsuitable": angka_id(h["test_recall_unsuitable"], 3),
            })
    if M.get("E4_lintas_musim"):
        for sub_key, label_e4 in [
            ("pra_ke_pasca", "E4 (pra → pasca-monsun)"),
            ("pasca_ke_pra", "E4 (pasca → pra-monsun)"),
        ]:
            sub = M["E4_lintas_musim"].get(sub_key)
            if not sub:
                continue
            for h in sub["hasil"]:
                baris.append({
                    "status": "pembanding",
                    "eksperimen": label_e4,
                    "model": h["model"].replace("_", " "),
                    "CV recall Unsuitable": angka_id(h.get("cv_recall_unsuitable", 0.0), 3),
                    "CV macro-F1": angka_id(h["cv_macro_f1"], 3),
                    "akurasi": angka_id(h["test_accuracy"], 3),
                    "macro-F1 uji": angka_id(h["test_macro_f1"], 3),
                    "recall Unsuitable": angka_id(h["test_recall_unsuitable"], 3),
                })
    st.dataframe(pd.DataFrame(baris), hide_index=True, use_container_width=True)
    st.caption("Baris bertanda AKTIF adalah model yang memprediksi di halaman Prediksi. "
               "E3 menguji pembagian kronologis (2018–2019 → 2020) dan E4 menguji lintas musim "
               "(pra-monsun ↔ pasca-monsun).")

    kiri, kanan = st.columns([1, 1.1], gap="large")
    with kiri:
        st.markdown("#### Confusion matrix model aktif")
        pendek = [LABEL_PENDEK[k] for k in URUTAN_KELAS]
        st.caption(f"Data uji ({AKTIF['n_uji']} sampel):")
        st.dataframe(pd.DataFrame(AKTIF["confusion"], index=pendek, columns=pendek),
                     use_container_width=True)
        if AKTIF.get("cv_confusion"):
            st.caption(f"Validasi silang 5-fold OOF ({AKTIF['n_latih']} data latih):")
            st.dataframe(pd.DataFrame(AKTIF["cv_confusion"], index=pendek, columns=pendek),
                         use_container_width=True)
        st.caption("Baris sebenarnya, kolom hasil tebakan.")
    with kanan:
        st.markdown("#### Analisis kesalahan")
        cv_n_salah = AKTIF.get("cv_n_salah", 0)
        st.write(f"Data uji: **{AKTIF['n_salah']} dari {AKTIF['n_uji']}** sampel salah. "
                 f"Validasi silang 5-fold (OOF latih): **{cv_n_salah} dari {AKTIF['n_latih']}** sampel salah.")
        contoh = AKTIF["contoh_salah"]
        cv_contoh = AKTIF.get("cv_contoh_salah", [])
        if contoh:
            kolom = ["sebenarnya", "prediksi"] + [f for f in art["fitur"]
                                                  if f in ("E.C", "SAR", "pH", "TDS")]
            tabel = pd.DataFrame(contoh).head(5)
            st.dataframe(tabel[[c for c in kolom if c in tabel.columns]],
                         hide_index=True, use_container_width=True)
            st.caption(f"Menampilkan {min(5, len(contoh))} dari {AKTIF['n_salah']} sampel salah uji.")
            if cv_contoh:
                with st.expander(f"Lihat contoh kesalahan 5-fold CV OOF ({cv_n_salah} dari {AKTIF['n_latih']})"):
                    tabel_cv = pd.DataFrame(cv_contoh).head(10)
                    st.dataframe(tabel_cv[[c for c in kolom if c in tabel_cv.columns]],
                                 hide_index=True, use_container_width=True)
                    st.caption("Mayoritas kesalahan berada di batas ambang C2/C3 (EC ≈ 750), C3/C4 "
                               "(EC ≈ 2250), atau anomali pelabelan pada dataset sumber.")
        else:
            st.caption(f"Tidak ada kesalahan pada {AKTIF['n_uji']} data uji karena label CxSy diturunkan "
                       "dari EC dan SAR, bukan bukti bahwa model menemukan pola baru di luar aturan standar.")
            if cv_contoh:
                kolom = ["sebenarnya", "prediksi"] + [f for f in art["fitur"]
                                                      if f in ("E.C", "SAR", "pH", "TDS")]
                tabel_cv = pd.DataFrame(cv_contoh).head(7)
                st.dataframe(tabel_cv[[c for c in kolom if c in tabel_cv.columns]],
                             hide_index=True, use_container_width=True)
                st.caption("Contoh kesalahan pada 5-fold CV OOF data latih: mayoritas berada di "
                           "sekitar batas ambang C2/C3 (EC ≈ 750) atau C3/C4 (EC ≈ 2250) serta "
                           "anomali pelabelan pada dataset sumber.")

    st.markdown("#### Mengapa model ini yang dipakai")
    st.write(M["model_dipakai"]["alasan"])
    st.caption(f"Ambang zona ragu {angka_id(M['model_dipakai']['ambang_ragu'], 3)}, diambil "
               f"dari kuantil 15% keyakinan out-of-fold data latih, bukan data uji.")

    st.markdown("#### Pentingnya fitur")
    imp = M["E1_semua_fitur"]["pentingnya_fitur"][:6]
    fig, ax = plt.subplots(figsize=(6.4, 2.8))
    ax.barh([NAMA_AWAM.get(d["fitur"], d["fitur"]) for d in imp][::-1],
            [d["turun_f1"] for d in imp][::-1], color="#146C94")
    ax.tick_params(labelsize=8)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    st.pyplot(fig)
    plt.close(fig)
    st.caption("Turunnya macro-F1 pada fold validasi CV bila satu fitur diacak untuk "
               f"model aktif ({nama_aktif.replace('_', ' ')}): makin panjang, makin penting. "
               "Ini pola dari data, bukan sebab-akibat.")


# ------------------------------------------------------------------- tentang
def halaman_tentang():
    ui.kepala("Tentang", "Sumber data, metode, dan batasan yang harus disebut saat "
                          "presentasi.")
    st.markdown("#### Sumber data")
    st.write("Gabungan dua dataset publik Kaggle (lisensi CC0 Public Domain) dari 33 distrik "
             "Telangana, India periode **2018, 2019, dan 2020** (**bukan air sungai Indonesia**): "
             "(1) **Pra-monsun** (*Telangana Ground Water Quality Data*, Sadiya Zubair): 1.090 "
             "mentah → 1.085 bersih; dan (2) **Pasca-monsun** (*Water Quality Data [Telangana "
             "Groundwater]*, Siva Priya Garladinne): 1.106 mentah → 1.101 bersih. Total **2.186 "
             "baris bersih** tanpa duplikat (`data/kualitas_air_telangana_gabungan_final.csv`). "
             "Satuan: EC dalam uS/cm, TDS dan kation/anion utama dalam mg/L, CO3 dan HCO3 dalam "
             "mg/L sebagai CaCO3 (ekivalen 50, terverifikasi audit RSC & CBE), RSC dalam meq/L.")
    st.markdown("#### Definisi label")
    st.write("Target tiga kategori (Suitable, Moderately Suitable, Unsuitable) adalah "
             "**pengelompokan buatan kelompok** yang diturunkan dari kelas bawaan USDA/USSL "
             "(CxSy): salinitas C1 sampai C4 dan sodium S1 sampai S4. Suitable = C1/C2 dengan "
             "S1/S2. Unsuitable = C4, atau S4, atau C3S4. Sisanya Moderately Suitable. "
             "Penulisan M.R dan MR pada Classification.1 di dataset final telah diseragamkan "
             "menjadi MR.")
    st.markdown("#### Metode")
    nama_aktif_tentang = M["model_dipakai"]["nama"].replace("_", " ") if M else "belum tersedia"
    n_l = AKTIF["n_latih"] if AKTIF else 0
    n_u = AKTIF["n_uji"] if AKTIF else 0
    st.write(f"Pembagian stratified 80/20 sebelum preprocessing ({n_l} data latih, {n_u} data uji). "
             "Imputasi median, scaling, dan batas statistik referensi (p05–p95) dipelajari hanya dari "
             f"data latih. Seleksi model memakai 5-fold StratifiedKFold CV pada data latih dengan "
             f"prioritas macro-F1 lalu recall Unsuitable. Model terpilih: **{nama_aktif_tentang}**. "
             "Dilengkapi uji E2 (tanpa EC/SAR), E3 kronologis (2018–2019 → 2020), dan E4 lintas musim "
             "(pra ↔ pasca-monsun).")
    st.markdown("#### Keterbatasan")
    st.write("- Data berasal dari **air tanah Telangana, India** (pra & pasca-monsun 2018–2020), "
             "**bukan air sungai Indonesia**; belum tentu mewakili air irigasi di Indonesia. "
             "Dataset publik Indonesia yang memuat EC dan SAR hanya 58 sampel.\n"
             "- Target tiga kategori adalah **pengelompokan buatan kelompok** atas kelas "
             "CxSy bawaan, sedangkan CxSy sendiri diturunkan dari EC (pra 99,45%; pasca 99,64%) "
             "dan SAR terhadap ambang tetap (pra 91,80%; pasca 94,28%). "
             "Selisih E1 dan E2 mengukur seberapa besar model mereproduksi aturan standar.\n"
             "- Kelas Unsuitable hanya 241 baris (11,0%), lebih kecil dari kelas lain.\n"
             "- Aplikasi tidak mengukur apa pun. Ia hanya menafsirkan angka yang Anda "
             "masukkan.\n"
             "- Ini bukan sertifikasi kelayakan.")
    st.markdown("#### Versi dan tim")
    st.write(f"Model dilatih: {M['dibuat'] if M else 'belum ada'}.")
    st.write("Fitur: " + ", ".join(art["fitur"]) + ".")
    st.write("Anggota tim: Atikah Putri Utami (G1A024027 — Data & Masalah), "
             "Aulia Afdal Hafidzah (G1A024029 — Model & Evaluasi), "
             "Ali Akbar Bermano (G1A024041 — Produk, Sistem & Pengguna).")
    st.markdown("#### Catatan penggunaan AI")
    st.write("Bantuan AI dicatat terpisah oleh kelompok pada tabel dokumentasi: tahap, "
             "prompt ringkas, keluaran yang dipakai, dan verifikasi yang dilakukan.")


HALAMAN = {
    "Beranda": halaman_beranda,
    "Prediksi": halaman_prediksi,
    "Analisis": halaman_analisis,
    "Riwayat": halaman_riwayat,
    "Evaluasi Model": halaman_evaluasi,
    "Tentang": halaman_tentang,
}
HALAMAN[halaman]()