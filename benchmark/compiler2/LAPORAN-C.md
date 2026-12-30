# Laporan Cherry Fase 0 Bagian C — Compiler i64/Skalar, f32, Startup, Kecepatan Bangun

Kerja hanya di `~/workspace/vue-lang-cherry-fase0-compiler2`.
Implementasi full `.vu` native. Pembanding C++ hanya alat ukur
eksternal di `/tmp/pembanding.cpp`, tidak masuk pohon/paket/sumber.
Tepat 1 `install.sh`. Tidak push, tidak package, compiler hasil
tidak dipasang ke `bin/`.

## Yang diubah/dibuat

- `arsitek-vu/elf-x86_64.vu` — slot ext caller-saved terverifikasi
  scan keamanan (total 10 slot register fungsi aman), assignment
  fused, mem baca/tulis fused, banding slot lawan slot, alokasi
  lokal panas, desimal f32 penuh.
- `arsitek-vu/elf-arm64.vu` — desimal f32 paritas (literal,
  intrinsik NEON skalar, operator, banding, penandaan tipe).
  Optimasi slot ARM tidak ditambah: sudah 6 slot x21-x26 dan
  scratch encoding sulit diaudit; batas jujur di bawah.
- `stdlib/desimal/desimal.vu` + `README.md` — cetak desimal native.
- `compiler2-kerja/uji/desimal.vu`, `regresi-ext.vu`,
  `bench-desimal.vu`, `matriks.vu`, `transform.vu`.
- Hasil biner di `compiler2-kerja/hasil/` termasuk
  `compiler2-x64-final`, `genB-arm64`, `bench-final-*`.

## Desimal f32

Literal `1.5`, `.5`, `-1.5` maks 15 digit, bit dihitung compiler
i64 native pembulatan terdekat genap. Tipe `desimal`, operator
`+ - * /`, perbandingan, intrinsik `desimal::dari_angka`,
`ke_angka`, `tambah`, `kurang`, `kali`, `bagi`, `akar`, `abs`,
`min`, `maks`, `banding` (-1/0/1/2 NaN), `dari_rasio`, `bit`,
`ke_bit`, `neg`. Campuran angka bulat ditolak VUE011.
`arus::baris(desimal)` ditolak, pakai `desimal_cetak`.
Uji x86 dan ARM emulasi keluaran identik, termasuk bit 0.1
1036831949, 1.5 1069547520, inf, NaN, akar 2, pi.
Batas: belum notasi eksponen, belum f64, NaN pada operator
banding mengikuti flag hardware, pakai `desimal::banding`.

## Benchmark host x86_64 bersama, median 7 interleaved

Host sangat bising dan ter-throttle; rasio lebih berarti dari ms.
Checksum semua sama Vue dan C++ `g++ -O3 -march=native
-ffp-contract=off` alat ukur eksternal.

| Uji | Vue median ms | C++ median ms | Rasio proses | Catatan |
|---|---:|---:|---:|---|
| loop 200jt | 500,23 | 2,99 | 167x | C++ closed-form, tidak adil |
| loopdep 200jt | 1007,25 | 1003,37 | 1,00x | paritas |
| fib 35 | 214,09 | 86,38 | 2,48x | min 201,70 lawan 36,81 |
| hash 100jt | 521,13 | 509,41 | 1,02x | paritas |
| matriks i64 | 102,82 | 72,19 | 1,42x | internal 40,0 lawan 13,4 ms = 3,0x |
| transform i64 | 91,78 | 71,55 | 1,28x | internal 29,6 lawan 12,3 ms = 2,4x |
| desimal loop 100jt | 2993,63 | 719,19 | 4,16x | bit hasil sama persis |
| desimal transform | 233,71 | 200,06 | 1,17x | internal 236,6 lawan 140,2 ms = 1,69x |

Matriks skalar i64 membaik dari sekitar 186 ms baseline satu
jalan ke internal sekitar 40 ms, transform 108 ke sekitar 30 ms,
tetapi gerbang 1,5x lawan C++ teroptimasi belum lulus untuk
matriks/transform internal. Loop tertutup dan fib belum paritas.
Rantai dependensi i64 dan hash sudah paritas.

## Startup dan kecepatan bangun

- Startup proses 200 jalan: Vue median 983 us/proses,
  C++ pembanding 6913 us/proses termasuk overhead harness.
- Compile loop kecil median 3,71 ms, desimal 4,33 ms.
- Compile compiler x86_64 sendiri 384 KB median 460,73 ms,
  sumber ARM64 411 KB median 575,77 ms di host ter-throttle.
- `br bangun` contoh halo-3.1 median 188,25 ms cache incremental,
  Perify ketat lolos; memakai compiler `bin/` lama, bukan hasil
  Bagian C.

## Self-host dan regresi

- x86_64: genB dan genC identik SHA-256
  c5465d8836b06cf2163186c5649605d2b45e06272f9d507eba1aa0184e0d34b8.
- ARM64: compiler lama mengompilasi sumber baru, compiler baru
  mengompilasi dirinya identik SHA-256
  13c66a614676a8c0fccba34ccaa1d04ad076d98398bcc144db1466dac95578a6.
  Emulasi Unicorn, bukan perangkat asli.
- Regresi x86 lulus: tes_codegen_cepat, tes_codegen_opt,
  tes_modul_ekspresi, tes_modul_koleksi, tes_allocator_cache,
  regresi-ext khusus, desimal, stdlib desimal.
- ARM emulasi: desimal identik x86, matriks checksum -7371.
  `mem::tulis` sebagai pernyataan ditolak ARM juga di baseline,
  bukan regresi Bagian C.
- Perify v4 lolos berkas berubah/baru; compiler sumber hanya
  saran komentar lama. Tepat 1 install.sh, tidak ada sumber
  bahasa lain di pohon.

## Batas belum teruji

Belum uji Termux/Android asli Gagahs. ARM baru emulasi Unicorn,
waktu emulasi bukan angka performa. Compiler hasil belum
dipasang ke bin dan belum package. Fib, loop closed-form,
matriks/transform internal, dan desimal loop belum gerbang 1,5x.
