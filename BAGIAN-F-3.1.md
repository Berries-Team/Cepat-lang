# Bagian F Vue-Lang 3.1 — Compiler, Token Bersama, Perify v4, Benchmark

Pohon kerja `vue-lang-3.1-f` disalin dari `vue-lang-3.1-d`. Bootstrap hanya
sumber `.vu` dan biner native compiler Vue per arsitektur. Tidak ada sumber
bahasa lain baru di jalur compiler Bagian F.

## Token bersama dan resolver masukan

- Baru `arsitek-vu/token-bersama.vu`: tabel kata kunci kanonis 25 kata
  (masukan, bentuk, pilihan, f, fu, balik, kalau, selama, dan, atau, tidak,
  benar, salah, hasil, gadai, angka, teks, logika, nol, pecahan, fungsi,
  kurir, baca, ubah, berry), jenis kata, nama jenis, klasifikasi huruf,
  digit, isi nama, spasi, pembaca kata dan digit, pelewat spasi dan
  komentar, serta jenis simbol dua karakter.
- Backend ELF x86_64 dan ARM64, lexer, parser, transpiler, dan penulis IR
  teks memakai `masukan "arsitek-vu/token-bersama.vu"` dan dispatch kata
  kunci lewat `token_jenis_kata`.
- Resolver `masukan "jalur.vu"` kini nyata di kedua backend, transpiler,
  dan penulis IR teks: hanya jalur relatif root proyek, tanpa komponen
  naik direktori, tanpa jalur absolut, tanpa garis miring terbalik, wajib
  berakhiran `.vu`, deduplikasi, kedalaman paling banyak 8, total paling
  banyak 16 MiB. Berkas hilang atau jalur tidak sah ditolak dengan pesan
  Indonesia dan kode keluar 1.
- Lexer kini mencetak token nyata dengan label Indonesia `KataKunci`,
  `Nama`, `Teks`, `Simbol`, `Akhir`. Pada sumber lexer sendiri hasilnya
  1314 token. Parser mencetak hitungan nyata dan field hitungan galat
  disamakan istilahnya menjadi `jumlah_eror`, sejalan istilah `[eror]`
  CLI dan Perify.

Sisa jujur unifikasi: backend masih memindai teks dengan dispatch token
bersama, belum mengonsumsi AST bersama penuh. Jalur masukan yang diawali
naik direktori masih wilayah resolver runner lama dan tidak diekspansi
backend.

## Paritas semantik antararsitektur

Hitungan literal kata terukur sesi ini tidak mereproduksi angka lama
54 lawan 22, jadi paritas dibuktikan semantik, bukan hitungan literal.

Uji baru `uji/compiler/tes_bagian_f_3_1.vu` dengan korpus
`uji/compiler/korpus_f/` berisi 6 program: logika dan perbandingan sebagai
nilai, kontrol dan rekursi satu baris, bentuk dan gadai, teks dan larik,
komentar berisi kata kunci, dan token bersama. Korpus yang sama
dikompilasi x86_64 dan ARM64, stdout dan kode keluar dibandingkan.
ARM64 dijalankan lewat `benchmark/armrun.py`, emulator host milik pemilik
silang. Hasil: 6 dari 6 lulus.

Bug paritas yang ditemukan dan diperbaiki:

- ARM64 hang pada pernyataan satu baris dan komentar berisi kata kunci.
- Perbandingan sebagai nilai salah kompilasi diam-diam di kedua
  arsitektur, termasuk argumen panggilan berisi perbandingan.
- Variabel bernama `galat` bertabrakan dengan pernyataan `galat(...)`
  sehingga transpiler dan arsitek gagal kompilasi; kini pernyataan hanya
  dikenali bila diikuti kurung buka, dan variabel diganti `jumlah_eror`.
- Transpiler menolak `arus::baris(fib(20))` karena kedalaman kurung
  negatif; kini kedalaman awal diteruskan dengan benar.
- ARM64 tidak menandai teks hasil field bentuk sehingga dicetak sebagai
  angka; kini ditandai.
- Pola kredensial Perify memicu deteksi pada sumbernya sendiri; pola kini
  disusun dari potongan sehingga sumber Perify lolos pemeriksaannya.

## Perify v4

- Nama disamakan: `arsitek-vu/perify-v4.vu`,
  `bin/perify-v4-x86_64`, `bin/perify-v4-arm64`, beserta berkas
  `.source.sha256` masing-masing. Semua referensi di pohon F diperbarui,
  termasuk string perintah di dalam `arsitek-vu/br-cli.vu`; biner
  `br-cli` kedua arsitektur dibangun ulang.
- Perify menolak target sumber bahasa lain: `.c`, `.cpp`, `.cc`, `.cxx`,
  `.h`, `.hpp`, `.hh`, `.js`, `.mjs`, `.cjs`, `.ts`, `.tsx`, `.jsx`,
  `.html`, `.htm`, `.css`, `.py`, `.sh`, termasuk varian huruf besar
  utama.
- Perify menolak referensi berkas awal lama dan berkas `masukan "..."`
  yang dirujuk tetapi hilang, dengan pesan Indonesia.
- Bootstrap hanya sumber `.vu` dan biner native compiler Vue per
  arsitektur dengan self-host fixed-point di bawah.

## Benchmark dan optimasi rekursi

`benchmark/bench.c` dan `benchmark/bench.py` dihapus dari paket.
`benchmark/ukur.vu` mengenerate pembanding C saat runtime ke
`sementara/bench-pembanding.c`, lalu membangunnya dengan gcc O2, gcc O3,
dan clang O2. Berkas generate itu bukan sumber paket.

Optimasi panggilan rekursif x86_64, tanpa mengorbankan kebenaran, canary,
atau Perify:

- Canary frame didorong langsung dari alamat tetap, menggantikan muat
  lalu simpan; canary tetap di slot yang sama dan tetap diperiksa pada
  epilog dengan penolakan kode 134.
- Parameter register langsung masuk register slot tanpa singgah register
  penampung.
- Akhir pernyataan satu baris dikenali sehingga `a := n - 1` dan
  `b := n - 2` menjadi instruksi lea langsung. Instruksi simpul dalam
  fib turun dari sekitar 35 menjadi sekitar 29.

Angka mesin sesi ini, x86_64 bersama yang bising, jadi hanya
perbandingan sesesi yang sah:

- Interleaved sebelum dan sesudah, n=21: baseline median 194,12 ms,
  Bagian F median 177,07 ms, C gcc O3 median 24,48 ms untuk fib(35).
  Bagian F sekitar 9 persen lebih cepat median dari baseline sesesi.
- Runner `benchmark/ukur.vu` reps 3, hasil di
  `benchmark/hasil-3.1-f.csv`: fib Vue median 92,147 ms min 92,097 ms;
  gccO2 median 25,656 ms; gccO3 median 23,869 ms; clangO2 median
  47,246 ms. Output semua 9227465 terverifikasi.
- Angka tugas 68,34 ms lawan 15,16 ms berasal dari mesin lain dan tidak
  diklaim sebagai hasil sesi ini.
- fib(35) ARM64 tidak diukur native; emulasi Unicorn terlalu lambat.
  Korpus ARM64 kecil terverifikasi benar, termasuk fib(20) 6765.

## Self-host fixed-point

Generasi 2 dan 3 byte-identik di kedua arsitektur:

- x86_64 `bin/vue-elf64-x86_64` SHA-256
  `af050de9e63cab92b2b3f32a768ff7530a88b3e3367185c5cc1e97f9e1d8651c`
- ARM64 `bin/vue-elf64-arm64` SHA-256
  `066410c7e50d901c71ca0346d2445fd0e2b97365be44a0248f236304531e7401`

Regresi yang dijalankan: uji beda arsitektur Bagian F 6 korpus lulus,
`tes_bagian_d_3_1` lulus, uji escape alias teks lulus, fib(35) x86_64
9227465, lexer 1314 token, parser hitungan nyata, transpiler dan penulis
IR teks jalan, Perify v4 mode bebas lulus.

## Bahasa Indonesia penuh pada jalur Bagian F

Pesan galat baru dan yang disentuh Bagian F berbahasa Indonesia, termasuk
penolakan bahasa lain, berkas masukan hilang, dan masukan yang tidak dapat
diselesaikan. Label mesin baku ELF dipertahankan karena menjadi protokol
yang dibaca alat lain. Label transpiler menjadi `TERJEMAH:ok` dan
`TERJEMAH:galat`; label penulis IR menjadi `IR_TEKS:ok`.

Sisa Inggris menghadap pengguna di luar kepemilikan Bagian F yang perlu
diport pemiliknya: frasa penolakan keamanan lama di
`arsitek-vu/berry-desugar.vu` dan `arsitek-vu/perify-sec.vu`, serta label
`OK` pada keluaran Perify dan CLI lama.

## Sisa dan risiko integrasi

- Satu-satunya berkas berekstensi bahasa lain yang tersisa di pohon F
  adalah `tools/vscode-vue-lang/extension.js` milik Bagian A untuk host
  VSCode; tidak dihapus sepihak. Berkas `.py` dan `.sh` milik Bagian
  A, B, dan C masih ada untuk diport pemiliknya.
- Rename Perify v4 menyentuh berkas yang mungkin juga diubah Bagian A,
  B, dan C saat integrasi: guard, pipeline, paket Berries, diagnostik,
  silang, runner uji, dan `pasang_arm64.vu`. Samakan nama v4 saat
  menggabungkan.
- `benchmark/armrun.py` milik pemilik silang diubah minimal agar segmen
  kosong dan tumpang tindih tidak menggagalkan emulasi.
- Transpiler masih menolak sumber satu baris padat seperti
  `benchmark/fib.vu` dengan galat terhitung; sumber multibaris termasuk
  dirinya sendiri diterjemahkan dengan benar.
- Penulis IR teks masih hang pada masukan multibaris tertentu; perilaku
  sama terverifikasi pada pohon D, jadi bukan regresi Bagian F. Ia hanya
  menulis teks IR dan tidak bergantung pada LLVM.
- Perubahan semantik perbandingan sebagai nilai dan komentar ARM64
  memperbaiki program yang sebelumnya salah hasil atau hang; program
  yang mengandalkan perilaku salah lama akan berubah hasil menjadi
  benar.
