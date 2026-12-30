# Cherry Fase 4 Bagian C — Benchmark + Optimasi Ulang

Salinan `vue-lang-cherry-fase4-c` dari `vue-lang-cherry-fase3`.
Implementasi native `.vu` semua; Three.js, Node, PIL hanya alat
ukur eksternal di `/tmp` (bukan sumber, bukan paket). Tidak push,
tidak package. Angka rinci di `hasil.csv` folder ini.
Host x86_64 bersama berderau besar antarwaktu (agen paralel):
gambar/JSON median 5 putaran A/B selang-seling fase3 vs fase4c
(tiap run terbaik dari 5 putaran internal), Cherry p50 median
2 run, pembanding PIL/Node median 3 run sesi yang sama.
Fixture sama fase 3: gambar RGBA 1024x1024 (PNG 2.512.160 B,
39 IDAT), JSON 2.343.781 B larik 20.000 objek 260.001 simpul.

## Optimasi native `.vu`

- Cherry `cherry-fase0/b-wasm-situs/wasm-situs.vu`: batch SIMD
  WASM v128 empat vektor i32x4 (16 instance per putaran, sisa
  8 vektor lalu skalar), lane a137/r29 berjarak instance,
  koreksi modulo vektor ge_u+and+sub, gather suku tabel s
  skalar per lane, ubah f32x4 dan simpan v128. Sudut maks beda
  5,3e-7 rad dari rumus. Lane independen skalar dan koreksi
  branchless skalar ditoba dan ditolak (lebih lambat, branchless
  2,6x). Catatan: modul kini butuh WASM SIMD di browser/host;
  belum ada fallback non-SIMD dan belum teruji browser hidup.
- JSON `stdlib/data/json_cepat.vu`: hitungan simpul berjalan di
  register (hasil kemas jumlah subpohon+bendera daun), kunci
  anggota ditulis sekali saat simpul dibuat (tanpa tambal RMW
  tape/doc per simpul), daun anggota objek sebaris di gelung
  objek tanpa panggilan rekursif, arena awal n/8 simpul dengan
  tumbuh-ulang kali empat bila tape penuh (JSON padat tetap
  benar, teruji larik 5.000 angka dan wadah kosong berkunci),
  penulis irisan daun <=16 byte sebaris dua muatan u64 dan
  kunci+titik dua kontigu satu muatan. Penulis kontigu penuh
  lewat fungsi bantu ditoba dan ditolak (panggilan+lokal mahal).
- Gambar `stdlib/gambar/gambar_cepat.vu`: inflate kemas empat
  literal sekali tulis u32 (flush parsial 1-3 byte aman
  bantalan), unfilter Sub buka gulung 4 dan Paeth buka gulung
  2, resize setengah buka gulung 2, kabur tegak dua baris
  sekali (jumlah kolom dimuat/disimpan separuh), CRC32 iris
  enam belas (kontrak kerja naik 8192 -> 16384 byte, pemanggil
  dalam pohon memakai arena besar) di encode dan gc_crc32_mem.

## Hasil (median sesi ini, fase3 diukur ulang berdampingan)

| Uji | Fase 3 | Fase 4C | Pembanding | Rasio pembanding | vs Fase 3 |
|---|---:|---:|---:|---:|---:|
| Cherry batch 5k p50 | 0,0084 ms | 0,0065 | Three 0,585 | 90x | 1,29x |
| Cherry batch 20k p50 | 0,0311 | 0,0246 | Three 2,465 | 100x | 1,26x |
| Cherry batch 100k p50 | 0,1451 | 0,1216 | Three 12,404 | 102x | 1,19x |
| PNG decode 1024 | 55,5 ms | 53,7 | PIL 53,0 | 0,99x | 1,03x |
| Blur r8 / r32 | 19,8 / 20,1 | 19,7 / 20,0 | PIL 32,6 / 32,9 | 1,65x / 1,64x | 1,01x / 1,00x derau |
| PNG encode stored | 13,4 | 13,0 | PIL stored 62,2 | 4,80x | 1,03x |
| Resize 640 / 512 | 8,87 / 2,79 | 8,80 / 2,70 | PIL 16,1 / 16,3 | 1,83x / 6,03x | 1,01x derau / 1,03x |
| JSON parse | 20,7 | 19,5 | Node 16,9 | 0,87x | 1,06x |
| JSON parse+tulis | 26,9 | 26,3 | Node 28,0 | 1,06x | 1,02x median, 1,06x min |
| JSON tulis | 5,95 | 5,84 | Node 12,2 | 2,09x | 1,02x median, 1,05x min |
| JSON parse teks | 27,4 | 26,1 | Node 16,9 | 0,65x | 1,05x |

Gerbang Cherry CPU/host 10x lulus jauh (88-102x, bukan waktu
bingkai total: rasterisasi GPU/submit/vsync tidak terukur di
Node) dan lebih cepat fase 3 di semua ukuran. Target 5x
gambar/JSON jujur belum lulus kecuali resize 512 (6,03x) dan
encode stored mendekati (4,80x); decode kini setara PIL
(0,99x, sebelumnya kalah tipis), JSON parse masih kalah Node,
blur/resize 640/tulis menang pembanding 1,64-2,09x bukan 5x.
Blur dan resize 640 median fase 4C dalam derau host (resize 640
tidak diubah kodenya), jadi tidak diklaim lebih cepat. Kesetaraan
kerja tidak persis: tape JSON nol-salin lawan objek JS, kernel
resize titik lawan segitiga PIL, PNG stored lawan deflate PIL
bawaan untuk decode.

## Verifikasi

- `uji_kebenaran_fase1`, `uji_gambar_cepat`, `uji_json_cepat`:
  gagal 0. `tes_cherry_impor_model`, `tes_cherry_ecs_aset2d`:
  lolos semua. WASM contoh 100k dan game_web berhasil
  dihasilkan; sudut Cherry maks beda 5,3e-7 rad dari rumus.
- Tepat satu `install.sh`, pembanding hanya di `/tmp`, tidak ada
  sumber bahasa lain masuk pohon. Berkas berubah hanya tiga
  `.vu` di atas plus folder benchmark ini.
- Belum teruji: browser hidup WebGPU/WebGL2 dan dukungan SIMD
  WASM di browser sasaran, Termux/Android asli, jaringan
  non-loopback, GPU raster 100k kubus.
