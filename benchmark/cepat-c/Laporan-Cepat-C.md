# Laporan Slice C — Audit + Optimasi Celah Lambat Stdlib Vue-Lang

Tanggal: 2026-12-31. Pohon kerja: `~/workspace/vue-lang-cepat-c`
(salinan utuh `cp -a` dari `~/workspace/vue-lang-mateng`, baseline tidak
diubah). Hanya sandbox x86_64. Tidak ada push, tidak ada uji
Termux/ARM64/HP asli. Semua sumber resmi tetap full `.vu` full Indo,
Perify tetap jalan lewat `br jalankan` untuk semua harness dan uji.

## Ringkasan hasil

Target fokus tercapai jauh di atas 5× pada delapan operasi, diukur A/B
sesi sama (median 9 putaran selang-seling, urutan dibalik tiap putaran,
`taskset` CPU 3, compiler yang sama persis untuk kedua varian, yang
berbeda hanya stdlib):

| Operasi | Mateng µs | Cepat-C µs | Rasio |
|---|---:|---:|---:|
| Cherry batch kemas 10.000 instance (GLB 401.152 B) | 420.449 | 7.899 | **53,2×** |
| WebSocket baca payload masked 64 KiB | 11.370 | 197 | **57,7×** |
| Situs WS payload 64 KiB | 10.856 | 197 | **55,1×** |
| WebSocket frame mask bangun 64 KiB | 10.170 | 198 | **51,4×** |
| Base64 teks 64 KiB | 3.352 | 389 | **8,6×** |
| Gzip buka 64 KiB | 2.744 | 412 | **6,7×** |
| URL encode 64 KiB | 4.461 | 762 | **5,9×** |
| Adler32 256 KiB | 2.035 | 349 | **5,8×** |
| Hex decode 128 KiB hex | 3.230 | 782 | 4,1× |
| HTTP urldecode 64 KiB | 1.036 | 507 | 2,0× |
| Gzip sandi 64 KiB | 1.790 | 1.381 | 1,3× |
| CRC32 256 KiB | 630 | 559 | 1,13× |

Area lain paritas dalam derau host bersama (rasio 0,90–1,12×, kode
jalurnya tidak diubah atau hanya disentuh ringan): JSON urai
mem/pool/teks/tulis dan tulis pool, PNG decode/decode pool/resize
512/640, fluida, audio WAV, SHA-256 intrinsik, SHA-512, SHA-1, FNV,
Murmur, CRC32 4 KiB, base64/hex buf, situs respons 64 KiB, situs ETag.
JSON dan PNG **tidak** diklaim 5×: keduanya sudah memakai jalur
mem/SWAR di baseline dan tidak realistis dikejar 5× hanya dari stdlib
tanpa compiler/intrinsik baru.

Semua 49 nilai non-waktu (checksum, byte keluaran, jumlah simpul,
nilai hash) identik antarvarian pada A/B final.

## Metode A/B jujur

- Fixture: `batch.glb` 401.152 byte, `data.json` 2.850.209 byte,
  `gambar.png` 2.512.160 byte (1024×1024).
- Varian mateng dibuat dengan menyalin stdlib baseline ke
  `sementara/cepat-c/stdlib-mateng/` (di `.gitignore`) lalu mengganti
  awalan `../../stdlib/` pada driver menjadi
  `../../sementara/cepat-c/stdlib-mateng/`; impor bersarang stdlib
  mateng tetap mengarah ke salinan mateng itu. Perify menolak modul di
  luar pohon proyek, jadi cara ini yang dipakai. Salinan sementara itu
  dibersihkan sesudah A/B final; cara membuatnya ulang persis seperti
  kalimat ini.
- Kedua varian dikompilasi+ dijalankan awal lewat
  `./bin/br-x86_64 jalankan`, ELF hasil disalin, lalu dijalankan
  selang-seling 9 putaran dengan urutan dibalik tiap putaran.
  Harness melaporkan waktu terbaik putaran internalnya; angka tabel
  adalah median antarputaran.
- Host sandbox dipakai bersama slice lain (load 1,5–4,1 selama sesi).
  Varian identik pernah berbeda rasio 0,55–1,47× antarwaktu, jadi angka
  mutlak antarwaktu tidak dibandingkan; hanya rasio sesi sama yang
  dipakai. Rasio paritas 0,90–1,12× pada jalur tak diubah adalah
  derau itu, bukan regresi.
- Python hanya alat ukur eksternal di luar pohon untuk pembanding,
  tidak masuk repo.

Pembanding eksternal Python ukuran sama (median µs, alat ukur saja):
`hashlib.sha256` 64 KiB 72, `sha512` 125, `sha1` 69,
`binascii.crc32` 256 KiB 84, `zlib.adler32` 256 KiB 141,
`base64.b64encode` 64 KiB 120, `bytes.fromhex` 128 KiB 87,
`quote_from_bytes` 64 KiB 2.221, `unquote_to_bytes` 1.657, mask XOR
WebSocket via int 165, `zlib.compress` level 6 data repetitif 254
(hasil 276 byte, tidak setara persis gzip Vue 773 byte),
`zlib.decompress` 54. Jadi sesudah perbaikan, WS mask/baca Vue
(197–198 µs) sudah sekelas trik int Python, URL encode Vue (762 µs)
mengalahkan `quote_from_bytes`, tetapi hash/base64/hex/Adler/CRC Vue
masih 3–9× di belakang pustaka C Python; itu batas codegen/intrinsik,
bukan lagi akar stdlib.

## Akar masalah yang ditemukan dan diperbaiki

1. **Konkatenasi teks berantai kuadratik.** Runtime hanya append
   in-place bila buffer kiri masih di ujung arena tanpa alokasi
   menyela. Pola `hasil = hasil + a + b + c`, append per byte, dan
   `out = out + teks::dari_byte(...)` menyalin ulang teks yang tumbuh.
   Ini akar batch Cherry, `pd3_jadi_teks`, base64/hex teks, URL
   encode, mask WebSocket, sebagian gzip. Perbaikan: tulis ke satu
   buffer `mem`, kemas 8 byte menjadi satu `mem::tulis_u64` bila
   bisa, akhiri dengan satu `teks::dari_mem`.
2. **Pencarian kunci GLB memindai chunk BIN.** JSON fixture hanya
   1.080 byte, tetapi kunci opsional yang absen (`byteOffset`,
   `byteStride`, `normalized`, transform/material) dicari sampai akhir
   data 401.152 byte, puluhan kali. Perbaikan: `glb_json_akhir`
   membatasi pencarian ke akhir chunk JSON/objek untuk GLB sah;
   kepala bukan GLB sah kembali ke panjang penuh (perilaku lama).
   Pencarian STL tetap seluruh teks.
3. **XOR WebSocket per byte memakai loop 8 pembagian**, tanpa
   intrinsik `bit::`, plus append teks per byte. Perbaikan: operasi
   `bit::` langsung dan mask bulk 8 byte sekali ke buffer mem.
4. **Adler modulo dua kali per byte.** Perbaikan: modulo ditunda per
   blok 32.768 byte (batas aman `a` ±8,4 juta, `b` ±2,8e11, jauh di
   bawah i64) dan 8 byte sekali dengan rumus bobot.
5. **Salin teks ke mem per byte** (`mem::tulis_u8` berulang) di JSON
   urai teks, inflate, `pd3_tambah_teks`. Tidak ada intrinsik
   teks→mem bulk; solusi stdlib mengemas 8 `teks::byte_di` menjadi
   satu `mem::tulis_u64`.
6. **Deflate menginisialisasi 16.384 entri hash ke -1** tiap panggil.
   Perbaikan: kepala hash menyimpan `posisi + 1`, nol dari
   `mem::alok` berarti kosong; hash3 di-inline.

## Berkas berubah (13 stdlib + harness baru)

- `stdlib/cherry/impor_model.vu` — batas JSON GLB, `model_cari_batas`,
  batch rekaman ditulis ke buffer mem persis `jumlah * 64` dengan
  `tulis_u32/u64` pada offset lama, `model_f32_milli` memakai geser
  bit (parameter `bit` diganti `bit_f32` agar tidak menabrak namespace).
- `stdlib/cherry/multiplayer.vu` — `mp_mem_ke_teks` dan `mp_baca_nama`
  satu `teks::dari_mem`.
- `stdlib/data/json_cepat.vu` — salin sumber teks dikemas 8 byte/u64.
- `stdlib/data/kompresi.vu` — hash deflate `posisi+1`, hash3 inline,
  salin inflate dikemas 8 byte/u64.
- `stdlib/data/peta_konfig.vu`, `stdlib/data/sqlite_dasar.vu` — nilai
  teks mem→teks satu `dari_mem` terjaga panjang.
- `stdlib/jaringan/url.vu` — `url_encode` buffer mem kapasitas `3n`.
- `stdlib/jaringan/websocket.vu` — operasi byte/u32 `bit::`,
  `ws_mask_tulis_mem` bulk, frame dan payload masked satu buffer mem.
- `stdlib/kripto_tier1.vu` — `masukan <mem> <bit>`, hex decode kemas
  u64, `ulang_byte` pola u64, `xor_byte`/`xor_blok` bit+buffer,
  base64 teks dan `biner_encode` buffer mem, `hex_nilai` dua rentang.
- `stdlib/sistem/adler32.vu` — modulo tertunda + 8 byte sekali.
- `stdlib/sistem/crc32_cepat.vu` — slice-by-8 untuk buf ≥16.384 byte
  (tabel 8.192 byte, kapasitas dilacak untuk `mem::bebas` persis),
  slice-by-4 teks besar.
- `stdlib/sistem/penyangga_dinamis.vu` — `pd3_jadi_teks` satu
  `dari_mem`, `pd3_tambah_teks` kemas 8 byte/u64.
- `stdlib/web/http.vu` — `http_urldecode` buffer mem, rentang polos
  kemas 8 byte, `http_hex_nilai` dua rentang.

Harness baru di `benchmark/cepat-c/`: `bench_ws_situs.vu`,
`bench_kripto_hash.vu`, `uji_kebenaran_ws.vu`,
`uji_kebenaran_kripto.vu`, `uji_kebenaran_batch_mp.vu`, laporan ini.
Driver A/B dan CSV mentah ada di luar pohon
(`~/workspace/.scratch-cepat-c/`).

## Uji kebenaran

- Tiga uji tepi baru dijalankan pada kedua varian, keluaran
  **identik persis**: WS mask roundtrip ukuran 0–130 dan 65.536,
  mask nol dan opcode buruk ditolak, URL encode 256 nilai byte,
  urldecode `%41%4a%zz%4%+a+b%%41%2f%2F%` dan putaran encode→decode,
  base64/base64url/biner panjang 0–9 dan 64 KiB, hex rusak/ganjil/
  baik, xor blok, ulang byte, HMAC, Adler/CRC pada panjang
  0,1,7,8,9,511,512,4096,16383,16384,20000,32767,32768,32769,65536,
  gzip sandi/buka 64 KiB, kecil, dan kosong (byte gzip identik),
  batch node/semua/buruk, rekaman i32/u8, `model_f32_milli`,
  jumlah instans, akses sah, `mp_mem_ke_teks`, `mp_baca_nama`.
- Uji lama relevan lolos: `tes_kripto_tier1`,
  `tes_cherry_impor_model`, `tes_cherry_glb_instance_pbr_fase11`,
  `tes_cherry_multiplayer_fase7`, `tes_modul_json`,
  `tes_pool_json_png_fase10`, `uji/batch_net/tes_situs_statis_fase2`,
  `uji/bagian_b/tes_b2_regex_kompresi_sqlite`,
  `benchmark/mateng/uji_kebenaran`.
- `uji/batch_net/tes_net_parser_ketat` gagal kompilasi
  (`argumen panggilan tidak sah`, `nama tidak dikenal: i1`) — kegagalan
  yang sama persis ada di baseline mateng, bukan akibat slice C.

## Batas dan catatan jujur

- Hanya sandbox x86_64; ARM64/Termux/HP asli belum diuji. Angka
  mutlak bergeser mengikuti beban host bersama; yang dipegang rasio
  A/B sesi sama.
- JSON/PNG/gambar/fluida/audio/SHA tidak diklaim 5×. SHA-512/SHA-1
  sudah aritmetika native; mengubah layout K/state berisiko paritas
  pemanggil lain dan tidak dilakukan.
- Builder baru yang alokasinya gagal mengembalikan teks kosong
  (sama seperti frame rusak pada `ws_baca_payload`; pemanggil
  membedakan lewat panjang payload).
- `teks::dari_mem` berbatas panjang 268.435.456 dan memvalidasi
  pointer; pemanggil tetap wajib pointer sah.
- Pencarian GLB sekarang tidak menemukan kunci JSON di dalam BIN.
  Untuk GLB sah ini benar/fail-closed, tetapi berkas rusak yang
  bergantung pada pola kunci di BIN berubah perilakunya.
- `ws_xor_byte` dan sejenisnya memask masukan ke byte rendah;
  perilaku lama untuk masukan di luar 0..255 adalah sampah aritmetika,
  bukan kontrak byte.
- Pola harness `arus::baris((waktu::sekarang_ns() - t0) / 1000)`
  segfault deterministik juga dengan stdlib mateng baseline — bug lama
  compiler/runtime, bukan slice C. Workaround: simpan ke variabel
  `dt` dulu.
- Gzip Vue tidak setara persis zlib Python (level/format/strategi
  berbeda); perbandingan hanya pembanding kasar.
- Pemanggil modul yang diubah wajib `masukan <teks> <mem> <bit>`
  sesuai catatan kepala berkas; intrinsik itu terbukti jalan juga
  tanpa `masukan` eksplisit pada uji kecil sandbox, tetapi kontraknya
  tetap dicatat.
