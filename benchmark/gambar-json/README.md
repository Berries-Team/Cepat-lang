# Gambar dan JSON cepat native

Implementasi hanya `.vu` native. Pembanding eksternal hanya alat ukur di luar
paket dan tidak menjadi sumber atau paket. Tepat satu `install.sh` di akar.

## Modul baru

- `stdlib/data/json_cepat.vu` — pengurai tape arena simpul 32 byte, anak
  ditambah O(1), pindai teks pendek sebaris dan SWAR untuk teks panjang,
  penulis menyalin irisan mentah sumber dengan muatan u64. API utama memori
  mentah tanpa salin sumber; API teks menyalin sumber sekali.
- `stdlib/gambar/gambar_cepat.vu` — resize bilinear titik tetap SWAR,
  jalur khusus setengah persis, kabur kotak jendela geser terpisah,
  sandi PNG RGBA blok tersimpan CRC32 tabel iris delapan, buka PNG
  delapan bit tanpa selang-seling dengan inflate tabel Huffman 10 bit
  dan buka filter Sub Up Average Paeth.

Perbaikan impor: `stdlib/data/json_penuh.vu` mengimpor
`stdlib/data/unicode.vu` dari dalam `stdlib/data` sehingga graf modul
ditolak fail-closed; diganti `unicode.vu`.

## Audit celah lama

- JSON lama `j3_*`: simpul 80 byte, kapasitas n+2 simpul, pra-pindai UTF-8
  penuh, salin sumber per byte, tambah anak berjalan menyusuri saudara
  sehingga wadah besar O(k kuadrat), penulis mengulang jalan saudara,
  membuka escape kunci dan teks lalu meng-escape lagi dengan alokasi
  penyangga per teks.
- Gambar umum belum ada: komponen gambar hanya fungsi siap, resize umum
  tidak ada, kabur hanya latar Berry Cair resolusi turun naif radius tetap,
  PNG hanya sandi RGB blok tersimpan lewat konkatenasi teks per byte dan
  CRC per bit, buka PNG tidak ada sama sekali.
- `json_buat.vu` membangun teks dengan konkatenasi per byte.

## Beban ukur

- JSON 2.337.781 byte, larik 20.000 objek, 260.001 simpul.
- Gambar RGBA 1024x1024 gradien dan butir hash deterministik.
- Resize ke 512x512 dan 640x640, kabur kotak radius 8 dan 32,
  sandi PNG RGBA, buka PNG hasil sandi bawaan pembanding 2.512.160 byte.
- Angka terbaik dari beberapa putaran di host bersama x86_64. Host dibagi
  pekerjaan lain sehingga angka mutlak berubah besar antarwaktu; rasio
  terhadap pembanding yang diukur berdekatan lebih dapat dipercaya.

## Angka awal host relatif tenang

Satuan ms per operasi.

| Operasi | Lama Vue | Baru Vue | Pembanding |
| --- | ---: | ---: | ---: |
| JSON urai | 2288,8 | 23,3 | Node parse 22,9 |
| JSON urai dan tulis | 7555,3 | 31,5 | Node parse dan stringify 28,6 |
| JSON tulis saja | tidak diukur terpisah | 8,2 | Node stringify 10,7 |
| Resize 1024 ke 512 | 10,6 naif | 3,6 | PIL bilinear 14,2 dan C++ kotak 1,4 |
| Resize 1024 ke 640 | tidak ada | 13,5 | C++ bilinear 7,1 |
| Kabur kotak radius 8 | 287,4 naif | 39,5 | PIL BoxBlur 34,7 dan C++ 15,1 |
| Kabur kotak radius 32 | tidak diukur | 40,1 | biaya tetap per piksel |
| Sandi PNG 1024 | 864,3 RGB teks | 19,9 RGBA | PIL stored 130,4 dan PIL bawaan 641,2 |
| Buka PNG 1024 | tidak ada | 135,0 | PIL 111,7 |

Target 5 kali pembanding tercapai untuk sandi PNG terhadap PIL stored
sekitar 6,5 kali dan terhadap PIL bawaan sekitar 32 kali, tetapi berkas
blok tersimpan 4.195.716 byte jauh lebih besar dari berkas PIL bawaan
2.512.160 byte. Resize setengah sekitar 3,9 kali PIL. JSON tulis sekitar
1,3 kali Node pada pengukuran awal dan sekitar 2,2 kali pada pengukuran
berdekatan berikutnya. JSON urai kira-kira setara Node pada pengukuran
awal dan belum 5 kali. Kabur exact dan buka PNG belum mengalahkan PIL.
Terhadap kode lama, urai JSON sekitar 98 kali, urai dan tulis sekitar
240 kali, kabur sekitar 7,3 kali, sandi PNG sekitar 43 kali.

Catatan kesetaraan: penulis JSON mempertahankan leksem angka dan escape
persis dan pengurai membuat tape nol-salin, sedangkan Node membuat objek
JavaScript dan menormalkan keluaran. Resize Vue bilinear titik sampel;
PIL bilinear memakai kernel segitiga berskala saat mengecilkan. Kabur Vue
dan PIL sama-sama kotak terpisah dengan tepi dijepit dan pembulatan dapat
beda satu tingkat.

## Batas

- JSON maksimum 16 MiB, kedalaman 128, kunci berescape tidak cocok pada
  `jc_ambil` jalur cepat, angka dibaca milli terpotong seperti modul lama.
- Gambar maksimum 16384 per sisi dan 64 megapiksel, kabur radius 1 sampai
  100, PNG buka hanya kedalaman 8 tanpa selang-seling jenis warna
  0 2 3 4 6, sandi PNG hanya RGBA blok tersimpan tanpa deflate.
- Sumber memori JSON dan PNG wajib hidup dan berbantalan baca 64 byte
  selama dipakai. Hasil PNG dibebaskan dengan `gc_png_bebas`.
- Belum teruji di Termux ARM64 asli dan belum dipaketkan atau didorong.

## Uji

Jalankan dari akar salinan dengan biner x86_64:

```text
./bin/br-x86_64 jalankan benchmark/gambar-json/uji_json_cepat.vu
./bin/br-x86_64 jalankan benchmark/gambar-json/uji_gambar_cepat.vu
./bin/br-x86_64 jalankan benchmark/gambar-json/sebelum.vu
./bin/br-x86_64 jalankan benchmark/gambar-json/sesudah_json.vu
./bin/br-x86_64 jalankan benchmark/gambar-json/sesudah_gambar.vu
./bin/br-x86_64 jalankan benchmark/gambar-json/uji_png_buka.vu
```

Berkas beban JSON dan PNG pembanding berada di luar paket pada direktori
sementara host ukur, jadi benchmark sebelum dan sesudah memerlukan berkas
itu dibuat ulang oleh alat ukur eksternal.
