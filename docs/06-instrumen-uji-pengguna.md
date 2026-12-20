# Tahap 6. Instrumen uji pengguna (2 peserta) dan catatan revisi

Berkas ini **belum berisi hasil**. Hasil tidak boleh dikarang. Isi angkanya
setelah peserta benar-benar mencoba aplikasi.

## A. Persiapan

1. Pastikan `usertest_log.csv` kosong sebelum uji dimulai (atau klik **Reset log uji** di panel *Mode uji pengguna* pada sidebar).
2. Jalankan aplikasi secara lokal (`streamlit run app.py` di `http://localhost:8501`) atau buka versi daring `https://air.pantaikito.site` di perangkat peserta.
3. Aktifkan **Mode uji pengguna** di sidebar, masukkan ID peserta (`P01`, `P02`), lalu pakai 6 skenario bawaan aplikasi (`S1` sampai `S6`). Jawaban benar sudah tersimpan di dalam aplikasi dan tidak ditampilkan ke peserta.
4. Setelah peserta menyelesaikan skenario, panel *Mode uji pengguna* otomatis menghitung **ringkasan efektivitas awal** (ketepatan keputusan, rata-rata durasi penyelesaian dalam detik) dan menyediakan tombol **Unduh log uji (CSV)** (`usertest_log.csv`) untuk dipindahkan ke Bagian C dan D di bawah ini.

## B. Tugas yang diberikan (jangan dibacakan jawabannya)

| Kode | Tugas | Kriteria berhasil |
|---|---|---|
| T1 | Masukkan hasil ukur satu sampel air dan bacakan hasilnya | Peserta menemukan tombol "Cek kondisi air" dalam 60 detik |
| T2 | Jelaskan arti hasil yang muncul dengan kata sendiri | Peserta menyebut kategori dengan benar (Suitable/Moderately/Unsuitable) |
| T3 | Sebutkan satu parameter yang paling mendorong hasil | Peserta menunjuk bagian "Mengapa hasilnya begini" |
| T4 | Cari tahu dari mana data dan apa batasan aplikasi | Peserta membuka tab Tentang tanpa diarahkan |
| T5 | Unggah 3 baris CSV sekaligus | Peserta berhasil dan mengunduh hasil |

## C. Lembar pencatatan

| Peserta | Tugas | Berhasil (Y/T) | Waktu (detik) | Jumlah langkah | Kesalahan / kebingungan | Kutipan peserta |
|---|---|---|---|---|---|---|
| P1 | T1 |  |  |  |  |  |
| P1 | T2 |  |  |  |  |  |
| P1 | T3 |  |  |  |  |  |
| P1 | T4 |  |  |  |  |  |
| P1 | T5 |  |  |  |  |  |
| P2 | T1 |  |  |  |  |  |
| P2 | T2 |  |  |  |  |  |
| P2 | T3 |  |  |  |  |  |
| P2 | T4 |  |  |  |  |  |
| P2 | T5 |  |  |  |  |  |

## D. Ringkasan yang harus diisi setelah uji

- Tingkat keberhasilan tugas: `... dari 10 percobaan`
- Rata-rata waktu per tugas: `... detik`
- Tugas paling sering gagal: `...`
- Satu indikator tambahan yang dipakai: `waktu` / `jumlah langkah` / `jumlah kesalahan`

## E. Revisi berdasarkan temuan (minimal satu)

| Temuan | Bukti | Perubahan yang dilakukan | Sesudah |
|---|---|---|---|
|  |  |  |  |

Aturan penulisan: kalau suatu temuan belum diperbaiki, tulis "belum diperbaiki"
beserta alasannya. Jangan menulis "sudah diperbaiki" tanpa bukti sebelum-sesudah.

## F. Yang tidak boleh dilakukan

- Mengisi tabel dengan peserta fiktif.
- Menyebut "2 peserta" sebagai bukti dampak. Dua peserta adalah uji kegunaan awal,
  bukan bukti efektivitas.
- Menghapus temuan negatif. Temuan negatif yang diperbaiki justru menaikkan nilai
  bagian "efektivitas dan revisi".

## G. Uji teknis & revisi teknis pra-uji pengguna (bukan uji pengguna)

Ini boleh ditulis di laporan sebagai bukti teknis, dan harus dibedakan dari uji
pengguna nyata pada Bagian C–E:

- `python -m pytest tests/ -v` → **19 tes lulus** (9 di `tests/test_app.py`, 6 di `tests/test_history.py`, 4 di `tests/test_usertest.py` termasuk `AppTest` 6 halaman dan simulasi alur Mode Uji Pengguna).
- **Perbaikan bug kritis Mode Uji Pengguna (`app.py` & `src/usertest.py`)**: sebelumnya tombol *Muat sampel skenario* mengubah `st.session_state["nav"]` setelah widget radio dibuat (memicu galat Streamlit) dan tidak memperbarui kunci input `in_*` sehingga angka formulir tidak ikut berganti; kini memakai callback `muat_skenario_cb` yang memindahkan halaman serta memuat 12 parameter skenario secara langsung.
- **Ringkasan efektivitas otomatis (`src/usertest.py`)**: ditambah fungsi `ringkas()`, `ke_csv()`, dan `hapus_semua()` untuk menghitung ketepatan keputusan, rata-rata/median durasi penyelesaian (detik), rekap per peserta, ekspor CSV, dan reset log dari sidebar (dengan peringatan eksplisit bahwa sampel kecil bukan bukti dampak luas).
- Unggah CSV 3 baris: 2 baris diproses, 1 baris ditolak karena pH 15,5 di luar
  batas wajar 0-14.
- Mode uji pengguna mencatat durasi per skenario ke `usertest_log.csv` tanpa data
  pribadi.