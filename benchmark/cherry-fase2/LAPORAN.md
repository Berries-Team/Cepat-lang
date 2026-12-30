# Cherry Fase 2 Bagian B — Benchmark + Optimasi Ulang

Salinan `vue-lang-cherry-fase2-benchmark` dari
`vue-lang-cherry-fase1-perbaikan`. Implementasi native `.vu` semua;
Three.js r188, Node, PIL, dan klien HTTP hanya alat ukur eksternal di
`/tmp/alat-ukur-fase2` (bukan sumber, bukan paket, tidak ada
`node_modules`/`package.json` di pohon). Tepat satu `install.sh`.
Tidak push, tidak package. Angka rinci di `hasil.csv` folder ini.
Host x86_64 bersama (AMD EPYC, 4 CPU terlihat), derau antarwaktu
besar: angka fase 2 gambar/JSON median 3 run (tiap run terbaik dari
5 putaran internal), Cherry p50 median 3 putaran, situs median 3 run.

## Temuan baseline: compiler `bin/` basi

Sumber compiler fase 1 sudah berisi backlog 1024, TCP_NODELAY, slot
register, dan fused assignment/mem, tetapi `bin/vue-elf64-x86_64`
(29 Des) dan `bin/vue-elf64-arm64` belum hasil rebuild sumber itu.
Akibat terukur di salinan ini sebelum optimasi: situs konkurensi 50
keep-alive hanya ~1.523 req/s p99 ~1.064 ms (backlog 16 lagi), bukan
14.959 fase 1. Semua program `.vu` juga dikompilasi codegen lama.

Perbaikan: compiler dibangun ulang dari sumber `.vu` dan dipasang ke
`bin/` sesudah bukti dua arsitektur:

- x86_64: compiler lama mengompilasi `arsitek-vu/elf-x86_64.vu`
  (gabungan token-bersama), gen2 mengompilasi dirinya gen3,
  gen2 = gen3 identik MD5 `32e46e0f6360c8931e31bdbee10aab59`,
  memuat backlog 1024 + setsockopt NODELAY.
- ARM64: compiler ARM lama diemulasi Unicorn (alat ukur luar paket)
  mengompilasi `arsitek-vu/elf-arm64.vu`, gen2 = gen3 identik MD5
  `15cab79ac9a5d965763c9a0586fb4b2e`. Situs ARM hasil gen2 memuat
  `mov x1, #1024` dan setsockopt; program kecil ARM hasil gen2
  jalan di emulasi (`halo arm`, `42`). Belum teruji Termux asli.
- Host-x64 compiler ARM (`elf-arm64.vu` dikompilasi ke x86) segfault
  pra-ada dengan compiler lama maupun baru, jadi jalur ARM lewat
  emulasi compiler ARM seperti fase 1.

Efek compiler baru saja (A/B selang-seling biner lama vs baru,
sumber bench sama): blur 25,2 -> 19,6 ms, PNG decode 61,5 -> 55,5,
resize 512 3,60 -> 2,79, JSON parse 23,7 -> 21,2, situs c50
keep-alive 1.523 -> ~14.186 median (backlog kembali).

## Cherry vs Three.js adegan identik 5k/20k/100k

Adegan identik per skala: kubus ukuran 2, grid 100 kolom, jarak 2,5,
sudut miliradian `(i*137 + floor(t*(50+((i*29)%100))/100)) % 6283`,
rotY sudut, rotX sudut/3+0,42, 12 segitiga/kubus. CPU update =
update sudut/matriks saja. Frame host = CPU update + salin buffer
upload ke staging (simulasi `writeBuffer`/`instanceMatrix` upload);
rasterisasi GPU, submit, dan vsync tidak terukur di Node, jadi ini
bukan waktu bingkai total dan klaim 10x bingkai total tidak dibuat.

Optimasi `cherry-fase0/b-wasm-situs/wasm-situs.vu` native `.vu`:
kapasitas batch 20.000 -> 100.000 (Perify 1..100.000, halaman memori
mengikuti jumlah kubus, 100k = 7 halaman 458.752 B), suku t hanya
bergantung `i*29 mod 100` jadi 100 nilai ditabelkan sekali per
panggilan secara inkremental, lalu a137/r29/ptr maju inkremental
tanpa bagi/modulo per kubus. Selisih sudut vs rumus maks
5,3e-7 rad (kali 0,001 f32). Rentang kotor dan jendela terbukti
hanya menyentuh selnya, jepit liar tidak trap, 100.001 ditolak
Perify. Contoh 100k di `contoh-100k.vu` folder ini.

| Skala | Cherry batch p50 | Three Instanced p50 | Rasio CPU | Cherry frame host | Three frame host | Rasio host |
|---|---:|---:|---:|---:|---:|---:|
| 5.000 | 0,0104 ms | 0,6238 ms | 60x | 0,0107 | 0,6307 | 59x |
| 20.000 | 0,0388 ms | 2,4709 ms | 64x | 0,0403 | 2,5251 | 63x |
| 100.000 | 0,2022 ms | 12,2595 ms | 61x | 0,2173 | 12,4007 | 57x |

Batch fase 2 2,2-2,4x lebih cepat dari fase 1 pada 5k/20k; 100k
baru bisa (fase 1 gagal kapasitas). Jendela terlihat 18-52x
pembanding adilnya, kotor 10% 33-56x. Upload per bingkai penuh
19,5/78,1/390,6 KB lawan Three 312,5/1.250/6.250 KB, draw 1 lawan 1
(naive 100k: 28,17 ms, 100.000 draw). Gerbang CPU/host 10x lulus
jauh; GPU/browser hidup belum teruji di bagian ini.

## Gambar dan JSON target 5x

Beban sama fase 1: gambar RGBA 1024x1024 gradien butir hash, PNG
PIL bawaan 2.512.160 B; JSON 2.337.781 B larik 20.000 objek
260.001 simpul (fixture dibuat ulang alat ukur eksternal).

Optimasi native `.vu` sesudah compiler baru: resize unroll 4 +
topeng/bias lokal + buang cabang `sw==1` per piksel (redundan,
bobotnya nol); encode PNG basis tabel CRC lokal + buang mask CRC
redundan; JSON buang cek kapasitas per simpul (kapasitas n/2+2
terbukti cukup: simpul non-akar makan >= 2 byte sumber), angka
bulat simpul sebaris tanpa dua panggilan, cek cepat kunci/teks
pendek polos, salin teks unroll 8; situs jalur cepat header tanpa
body, negosiasi keep-alive eksak, filter byte pertama pencarian
case-insensitive. Bentuk yang dicoba dan ditolak karena A/B lebih
lambat: topeng lokal blur/unfilter, unroll literal inflate 4.

| Operasi | Fase 1 | Fase 2 | Pembanding | Rasio | Verdict |
|---|---:|---:|---:|---:|---|
| PNG decode | 61,0 | 55,3 | PIL 52,2 | 0,94x | belum 5x, kalah PIL tipis |
| Blur r8 | 25,3 | 19,8 | PIL 32,1 | 1,62x | belum 5x |
| Blur r32 | 25,6 | 20,2 | PIL 31,6 | 1,57x | belum 5x |
| PNG encode stored | 14,5 | 12,9 | PIL stored 64,2 | 4,95x | mendekati 5x, berkas jauh lebih besar dari PNG bawaan |
| Resize 640 | 9,1 | 8,87 | PIL 15,9 | 1,79x | belum 5x, kernel beda |
| Resize 512 | 3,6 | 2,77 | PIL 13,9 | 5,01x | lulus 5x |
| JSON parse | 23,3 | 19,5 | Node 19,1 | 0,98x | belum 5x, hampir setara Node |
| JSON parse+tulis | 31,5 | 25,1 | Node 30,3 | 1,21x | belum 5x |
| JSON tulis | 8,2 | 5,52 | Node 11,0 | 1,99x | belum 5x |

Semua operasi wajib fase 1 lebih cepat: decode 61 -> 55,3, blur
25,3 -> 19,8, encode 14,5 -> 12,9, resize 640 9,1 -> 8,87 (tipis,
dalam derau bisa berbalik), konkurensi 14.959 -> 15.519.
Target 5x gambar/JSON jujur belum lulus kecuali resize 512 dan
encode stored mendekati; pembandingnya kode C/Node teroptimasi dan
kesetaraan kerja tidak persis (tape nol-salin lawan objek JS,
kernel resize beda, PNG stored lawan deflate).

## Situs konkurensi

`contoh/situs_biasa` di-`br bangun` Perify ketat, loopback,
`GET /api/sehat` 2.000 request konkurensi 50 keep-alive median
15.519 req/s (15.230/15.933/15.519), p50 0,054 ms, p95 22,5,
p99 30,6, 0 eror: lebih cepat dari 14.959 fase 1. Koneksi baru c50
median 4.887 req/s (fase 1 5.032, dalam derau host), c1 keep-alive
15.205, c10 keep-alive 18.351, beranda c50 5.209. Server tetap
sekuensial satu utas; latensi antrean c50 itu batas arsitekturnya.

## Verifikasi

- `uji_kebenaran_fase1`, `uji_gambar_cepat`, `uji_json_cepat`:
  gagal 0. `tes_situs_keepalive`: ok. `tes_cherry_impor_model`:
  lolos semua. `tes_codegen_cepat/opt`: jalan.
- `tes_modul_json` keluaran tidak cocok expected, identik dengan
  compiler lama dan baru: pra-ada, bukan regresi fase 2.
- Cherry WASM valid, sudut/rentang/jendela/jepit teruji alat ukur
  eksternal di 100k. Perify menolak 100.001 kubus.
- Tepat satu `install.sh`, tidak ada sumber bahasa lain masuk pohon,
  pembanding hanya di `/tmp`.
- Belum teruji: browser hidup WebGPU/WebGL2, Termux/Android asli,
  jaringan non-loopback, GPU raster 100k kubus.
