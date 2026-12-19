# Tahap 6. Instrumen uji pengguna (2 peserta) dan catatan revisi

Berkas ini **belum berisi hasil**. Hasil tidak boleh dikarang. Isi angkanya
setelah peserta benar-benar mencoba aplikasi.

## A. Persiapan

1. Pastikan `usertest_log.csv` tidak ada (mode uji pengguna mulai dari nol).
2. Buka `https://air.pantaikito.site` di ponsel peserta, bukan di laptop panitia.
3. Siapkan 6 skenario bawaan aplikasi (S1 sampai S6). Jawaban benar sudah tersimpan
   di dalam aplikasi dan tidak ditampilkan ke peserta.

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

## G. Uji teknis yang sudah dijalankan otomatis (bukan uji pengguna)

Ini boleh ditulis di laporan sebagai bukti teknis, dan harus dibedakan dari uji
pengguna:

- `pytest tests/ -q` → 6 tes lulus (validasi input, prediksi, struktur hasil).
- Unggah CSV 3 baris: 2 baris diproses, 1 baris ditolak karena pH 15,5 di luar
  batas wajar 0-14.
- Mode uji pengguna mencatat durasi per skenario ke `usertest_log.csv` tanpa data
  pribadi.