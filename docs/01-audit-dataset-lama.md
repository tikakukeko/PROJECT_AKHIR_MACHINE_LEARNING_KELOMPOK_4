# Tahap 1. Audit dataset lama (`kualitas_air_jatim.csv`)

Semua angka di bawah ini dibaca langsung dari berkas, bukan dari halaman Kaggle.

## 1. Alamat sumber asli (yang kamu tanyakan)

Ya, linknya ada, dan ini sumber pertama kali dataset itu diambil:

- Halaman: `https://www.kaggle.com/datasets/prasetyawidiharsa/dataset-8-fitur-kualitas-air-jawa-timur-indonesia`
- Judul: *Dataset 8 Fitur Kualitas Air Jawa Timur, Indonesia*
- Pemilik: **prasetya widiharso** (perorangan)
- Terakhir diperbarui: **31 Oktober 2023**, 08.06 UTC
- Berkas: `8FPP21.csv`, 7.761 byte
- Lisensi pada halaman: **"Other (specified in description)"**, dan deskripsinya **tidak menyebut lisensi apa pun**
- Statistik halaman saat diperiksa: 4.846 dilihat, 854 unduhan
- SHA-256 berkas yang diunduh: `83e394c856a29a9f261b3a443bf824525144f6175cdd05dc7ee331341460714d`

## 2. Apa kata deskripsi pemilik data

Data dikumpulkan dari **tiga titik pengamatan** sepanjang **2021**: Sungai Cangkir
Tambangan, Sungai Muara Kali Tengah, dan Resevoir Sutami Hilir. Tujuh parameter
kimia (pH, BOD, COD, TDS, TSS, DO, Temperatur) ditambah curah hujan dari tiga
stasiun ARR (Kedurus, Karangpilang, Sutami). Pemilik menulis datanya
"dilabeli/klasifikasi sebagai 1, 2, 3, atau 4, berdasarkan baku mutu kualitas air
yang ditetapkan pemerintah Indonesia".

## 3. Apa yang benar-benar ada di berkas

| Pemeriksaan | Hasil terukur |
|---|---|
| Jumlah baris | 213 |
| Jumlah kolom | 9 |
| Nilai kosong | **0** di semua kolom |
| Baris duplikat (penuh) | **0** |
| Baris duplikat (tanpa kolom kelas) | **0** |
| Nilai kolom `kelas` | **2, 3, 4, 5** |
| Sebaran | kelas 2 = 3 baris, 3 = 126, 4 = 71, 5 = 13 |

**Ketidakcocokan pertama dan paling penting**: halaman dataset menyebut label
"1, 2, 3, atau 4", sedangkan berkas berisi 2, 3, 4, dan **5**, tanpa satu pun
nilai 1. Artinya arti "5" tidak pernah dijelaskan pemilik data.

## 4. Rentang nilai (untuk memeriksa kewajaran satuan)

| Kolom | Min | Median | Maks | Satuan yang masuk akal |
|---|---|---|---|---|
| Temperatur | 24,3 | 28,9 | 33,4 | °C |
| TDS | 107 | 299 | 988 | mg/L |
| TSS | 5 | 49 | 965 | mg/L |
| pH | 6,4 | 7,2 | 8,1 | tanpa satuan |
| BOD | 1,6 | 7,8 | 321,8 | mg/L |
| COD | 10,5 | 26,4 | 1.366 | mg/L |
| DO | 0,1 | 3,8 | 6,9 | mg/L |
| CurahHujan | 0 | 2,46 | 37,5 | mm |

Rentangnya wajar untuk pemantauan sungai, dan satuannya bisa disimpulkan dari
besaran nilainya. Tetapi **satuan tidak pernah ditulis** di berkas maupun di
deskripsi; penyimpulan ini adalah inferensi kami, bukan pernyataan pemilik data.

## 5. Apakah label menggambarkan kelayakan air untuk irigasi?

**Tidak.** Tiga alasan, semuanya bisa diperiksa:

1. Deskripsi pemilik menyebut **"baku mutu air pemerintah"**, yaitu kelas
   peruntukan air (PP 22/2021). Kelas peruntukan menilai air untuk banyak
   peruntukan sekaligus (baku mutu, perikanan, irigasi, rekreasi), bukan matriks
   kelayakan irigasi.
2. Parameter yang diukur **tidak memuat satu pun** indikator kelayakan irigasi
   yang diminta: tidak ada **EC/DHL**, tidak ada **SAR**, tidak ada **Na, Ca, Mg**.
   Tanpa ion-ion itu, risiko salinitas dan risiko natrium terhadap tanah tidak bisa
   dinilai sama sekali.
3. Kosakata labelnya sendiri tidak konsisten (kartu bilang 1-4, berkas berisi 2-5),
   sehingga dasar pembuatan kolom target **tidak dapat dipertanggungjawabkan**.

## 6. Seberapa besar label itu hanya mengulang parameternya sendiri

Korelasi tiap parameter dengan nomor kelas:

| Parameter | Korelasi dengan kelas |
|---|---|
| DO | **−0,775** |
| TDS | 0,739 |
| COD | 0,504 |
| BOD | 0,488 |
| Temperatur | 0,228 |
| pH | −0,174 |
| CurahHujan | 0,162 |
| TSS | 0,081 |

DO dan TDS mendominasi. Artinya kelas praktis ditentukan oleh dua parameter itu,
dan model yang memakai keduanya hanya akan mereproduksi aturan baku mutu. Ini
bukan temuan buruk, tetapi harus dinyatakan, bukan disembunyikan.

## 7. Putusan Tahap 1

Dataset lama **layak disimpan sebagai arsip**, tetapi **tidak layak dipertahankan**
sebagai dataset "klasifikasi kelayakan air irigasi" untuk UAS, karena:

- lima dari tujuh parameter irigasi yang diminta tidak ada (EC, SAR, Na, Ca, Mg);
- label tidak punya dasar standar irigasi;
- arti kelas 5 tidak terdokumentasi dan bertentangan dengan halaman dataset;
- lisensi tidak jelas, sehingga tidak boleh diklaim terbuka.

Yang **bisa** dipertahankan dari pekerjaan sebelumnya: seluruh kode, dashboard,
validasi input, zona ragu, dan dokumentasi. Yang berubah hanya dataset dan istilah
labelnya.