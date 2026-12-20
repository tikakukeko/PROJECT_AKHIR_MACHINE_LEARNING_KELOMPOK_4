# DESIGN.md, AquaCheck

## What this is

Aplikasi web Streamlit untuk menilai kesesuaian air irigasi dari 12 parameter
kimia, memakai model aktif hasil seleksi 5-fold StratifiedKFold CV (`Random Forest`,
dibaca dari `models/model.joblib`) yang dilatih dari 1.085 sampel berlabel USSL.
Dipakai petani, penyuluh, dan dosen penguji.

## Audience

Petani dan penyuluh membuka dari ponsel di lapangan, kadang sambil memegang alat
ukur. Mereka butuh tiga hal dalam lima detik: hasilnya apa, seberapa yakin, dan
parameter mana yang memicu. Dosen penguji membuka di laptop untuk memeriksa
metrik, kesalahan model, dan batasan data. Keduanya harus merasa halaman ini
rapi dan bisa dipercaya, bukan ramai.

## Identity

- Personality: tenang, teliti, seperti alat ukur laboratorium yang ramah dipakai.
- Never be: ramai seperti dasbor keuangan, gelap seperti terminal, atau lucu
  sampai mengganggu angka.

## Dials

Dial: ENERGY 2 / RHYTHM 2 / MOTION 1

ENERGY 2 karena ini alat keputusan, bukan kampanye: satu hero tegas di Beranda,
sisanya tenang. RHYTHM 2 karena enam halaman berbeda isi (ringkasan, formulir,
grafik, tabel riwayat, metrik, teks) sehingga komposisinya boleh berbeda tanpa
menjadi tak beraturan. MOTION 1 karena angka dan tabel adalah isi utama; gerak
dibatasi pada gelombang tipis di hero dan perubahan warna saat hover, semuanya
berhenti di bawah `prefers-reduced-motion`.

## Palette

Diukur dengan rumus kontras WCAG, bukan dikira-kira.

- Surface: `#FFFFFF` (halaman)
- Surface alt: `#F4F8FB` (panel, baris selang-seling)
- Ink: `#0B2233` (teks utama), 16,27:1 di atas putih, 15,24:1 di atas surface alt
- Muted: `#48627A` (teks sekunder), 6,36:1 dan 5,95:1
- Navy: `#0E3A5C` (sidebar, hero), teks putih di atasnya 11,81:1
- Accent: `#146C94` (satu aksen: tombol utama, tautan aktif), 5,83:1 dan 5,46:1
- Dekorasi air: `#7FC4DE` di atas navy 6,10:1, `#BFE1EC` di atas ink 11,77:1
- Status: Suitable `#1F7A3D` (5,37:1), Moderately `#8A6D00` (4,92:1),
  Unsuitable `#A3231B` (7,46:1)

Tiga warna inti (navy, biru air, putih) plus satu aksen teal-biru. Tidak ada
warna lain kecuali status, karena status membawa makna, bukan dekorasi.

## Typography

- Display dan body: tumpukan font sistem (`-apple-system`, `Segoe UI`, `Roboto`,
  `Helvetica Neue`). Alasan: tidak ada permintaan merek khusus, dan font sistem
  tidak pernah gagal dimuat di ponsel dengan jaringan lambat.
- Skala: hero 34px (28px di ponsel), judul halaman 24px, subjudul 17px, badan
  15px, keterangan 13px, angka kartu 30px dengan tabular numerals.
- Tanpa huruf monospace besar dan tanpa label huruf kapital bertracking lebar.

## Layout language

- Lebar konten maksimum 1100px, padding 20px di ponsel dan 28px di desktop.
- Navigasi kiri (sidebar) berisi enam halaman dengan urutan kerja: Beranda,
  Prediksi, Analisis, Riwayat, Evaluasi Model, Tentang.
- Ritme halaman: Beranda dibuka hero penuh, halaman lain dibuka kepala halaman
  yang ringkas. Tabel dan grafik diletakkan di panel `#F4F8FB`, bukan di dalam
  kartu berbingkai.
- Kartu hanya dipakai untuk tiga angka ringkasan di Beranda dan satu kotak hasil
  prediksi. Selain itu memakai jarak dan garis tipis, bukan kotak, supaya tidak
  terjadi kartu di dalam kartu.

## Motion

- Gelombang tipis di dasar hero bergerak 14 detik, opasitas rendah, satu elemen
  saja per halaman.
- Hover pada navigasi dan tombol: perubahan warna 120ms, tanpa geser posisi.
- Semua animasi berhenti di bawah `prefers-reduced-motion: reduce`.

## Identity motif

Satu garis gelombang tipis yang berulang di tiga tempat: dasar hero Beranda,
pemisah antar bagian, dan garis bawah kotak hasil. Itu satu-satunya hiasan, dan
ia muncul konsisten, sehingga halaman tidak bisa ditukar dengan dasbor lain
tanpa kehilangan cirinya.

## Language and voice

- Bahasa Indonesia, sapaan "Anda" di antarmuka, tanpa istilah pemasaran.
- Nada: seperti penyuluh yang menjelaskan sambil menunjuk angka. Contoh:
  "Air ini masuk kategori cukup layak. Yang paling mendorong: salinitas (EC) di
  atas nilai biasa."
- Kata yang tidak dipakai: canggih, revolusioner, terbaik, solusi pintar,
  seamless, AI powered.

## Content sources

Semua angka berasal dari `metrics.json` hasil eksekusi nyata dan dari
`history.csv` yang ditulis aplikasi sendiri. Anggota tim: Atikah Putri Utami
(`G1A024027`, Data & Masalah), Aulia Afdal Hafidzah (`G1A024029`, Model &
Evaluasi), dan Ali Akbar Bermano (`G1A024041`, Produk, Sistem & Pengguna). Tidak ada testimoni, tidak ada
angka pengguna, tidak ada logo pihak ketiga.

## Overrides

- 2026-12-18: pemilik produk meminta tampilan lebih modern dan profesional
  dengan warna dominan biru tua, biru air, dan putih, serta enam halaman
  bernavigasi (Beranda, Prediksi, Analisis, Riwayat, Evaluasi Model, Tentang).
  Ini menggantikan versi tab dalam satu halaman. Tidak ada pola yang berbenturan
  dengan antislop: hero navy dengan garis gelombang adalah motif identitas,
  bukan gradasi dekoratif tanpa alasan.
- 2026-12-18: gerak turun dari MOTION 2 ke MOTION 1 karena halaman Riwayat dan
  Evaluasi berisi tabel angka; animasi di situ hanya mengganggu pembacaan.
- 2026-12-18: halaman pembuka terpisah dihapus. Isinya dipindah menjadi halaman
  Beranda di dalam navigasi supaya tidak ada dua pintu masuk ke aplikasi yang
  sama.