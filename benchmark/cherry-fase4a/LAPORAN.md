# Cherry Fase 4A — 3D PBR + Bayangan + Culling + LOD

Salinan `vue-lang-cherry-fase4-a` dari `vue-lang-cherry-fase3`
(fase3 tidak diubah). Implementasi native `.vu` semua; Node dan
DOM/GPU palsu hanya alat ukur eksternal di `/tmp`, bukan sumber,
bukan paket. Tidak push, tidak package rilis. Angka rinci di
`hasil.csv` folder ini. Host x86_64 bersama 4 CPU berderau:
WASM median 7 putaran A/B selang-seling (500 iterasi per putaran,
100 untuk kemas-semua), native rentang 2 run.

## Yang dibangun

- Sintaks biasa Vue full Indo di `adegan::dasar`: `material::pbr`,
  `cahaya::matahari`, `bayangan::dasar`, `saring::frustum`,
  `lod::dasar`. Contoh `contoh/game3d_cherry/utama.vu`.
- Native `stdlib/cherry/render3d.vu`: PBR Cook-Torrance GGX milli
  (distribusi skala sejuta agar spekular halus tidak hilang),
  PCF bayangan, frustum, oklusi sel kedalaman 64x36 konservatif,
  LOD 12/8/2 segitiga, saring grid berpita dan saring posisi umum,
  konfig tervalidasi Perify native.
- Generator `cherry-fase0/b-wasm-situs/wasm-situs.vu`: blok baru
  kode 17-21, Perify rentang/urutan LOD/oklusi wajib saring/
  render3d wajib adegan+kubus+`cherry::mulai`/larang campur
  `dunia::ecs`, ekspor WASM `cherry3d_saring` (12 param milli)
  dan `cherry3d_ptr`, memori 33 halaman hanya bila render3d.
  Kepala hasil + rekaman 16 byte terkelompok LOD0/1/2 di
  524288, kelas byte 408192, sel 508192. Rumus posisi/kelas sama
  persis native (terbukti kepala identik).
- Host hasil generate hanya bila blok render3d ada (on-demand):
  WebGPU WGSL PBR + peta bayangan `depth32float`
  `textureSampleCompare` PCF, WebGL2 GLSL PBR + `sampler2DShadow`
  PCF, CPU PBR per muka + bayangan elips. Pipeline/program per
  LOD, draw hanya LOD tidak kosong, pass bayangan hanya bila
  aktif + ada pelempar + selang bingkai tercapai. Tanpa blok:
  host/WASM fase 3 utuh (terbukti `game_web` lama 4694 byte,
  nol `R3`/`cherry3d_saring` di host).
- Adegan grid: pusat `(kolom,baris)` jarak 2,5 satuan, lapisan
  kedalaman deterministik `(i*37)%16*1,5`, kamera jarak blok
  `kamera::bebas`, tan setengah sudut tegak 0,6.

## Benchmark 100k instance vs tanpa

Adegan kolom 250, kamera jarak 60, aspek 1600 milli, LOD
30/70/160, ukuran 2, jangkauan bayangan 120.

| Kasus | CPU median | Terlihat | Segitiga | Upload | Draw |
|---|---:|---:|---:|---:|---:|
| Tanpa: batch sudut lama 100k | 0,1665 ms | 100000 | 1.200.000 | 400.000 B | 1 |
| Saring frustum+LOD+bayang | 0,0675 ms (2,5x) | 1.996 | 8.264 (145x turun) | 31.936 B | 2 |
| + oklusi | 0,1226 ms (1,4x) | 1.628 | 7.480 (160x turun) | 26.048 B | 2 |
| Kamera jauh 400, LOD jauh 900 | 3,1572 ms | 49.655 | 99.310 (12x turun) | 794.480 B | 1 |
| Saring bendera 0 kemas semua | 1,4476 ms | 100000 | 1.200.000 | 1.600.000 B | 1 |

Rincian saring+oklusi: LOD0/1/2 = 0/704/924, pelempar 704,
buang frustum 98.004, buang oklusi 368, buang jauh 0.
Tanpa oklusi LOD 0/712/1284, pelempar 712. Pass bayangan
menggambar pelempar LOD1 saja (704 instance, 5.632 segitiga
kedalaman) tiap `selang` bingkai, bukan tiap bingkai.

Jujur soal tukar tambah: CPU saring menang di adegan contoh
karena pita grid melewati 98% instance tanpa menyentuhnya,
tetapi kemas rekaman 16 byte per terlihat mahal bila hampir
semua terlihat (kamera jauh 3,16 ms lawan batch 0,17 ms;
upload naik karena rekaman lebih besar dari sudut 4 byte).
Kemenangan di situ adalah segitiga GPU 12x turun, bukan CPU.
Rasterisasi GPU/submit/vsync tidak terukur di Node; ini bukan
waktu bingkai total. Native x86_64: saring frustum+LOD
0,520 ms, +oklusi 0,618-0,906 ms, posisi umum (sentuh semua)
9,4-13,8 ms, kamera jauh 8,9-21,6 ms (derau host besar).

## Verifikasi

- `uji/tes_cherry_render3d.vu`: gagal 0 (posisi, LOD, konfig
  ditolak, tanpa/frustum/oklusi/posisi umum, rekaman
  terkelompok, PBR terang/bayangan/halus-vs-kasar/logam, PCF
  belakang/terang/tepi/luar/tidak sah).
- WASM contoh 7.696 byte, `WebAssembly.validate` true, ekspor
  `cherry3d_saring`/`cherry3d_ptr`, kepala bendera 0/13/15 dan
  kamera jauh identik native.
- Host di Node DOM/GPU palsu (alat eksternal): CPU, WebGL2,
  WebGPU semua `render3d-pbr` lulus, terlihat 1.693 pada cap
  tier 20.000, draw 2 per bingkai, pass bayangan 3 dari 10
  bingkai (selang 4), galat kosong. Shader WGSL/GLSL hasil
  generate diperiksa teksnya; winding kubus/oktahedron/billboard
  diperbaiki outward untuk cull back-face.
- Perify negatif ditolak exit 1: kasar 10, LOD sedang < dekat,
  oklusi tanpa saring aktif.
- Regresi: `game_web` lama generate bersih tanpa render3d,
  `tes_cherry_ecs_aset2d` lolos semua, `periksa-web` contoh
  baru 18 cek lulus, server lokal curl index/wasm/api 200 dan
  cmp sama.
- Belum teruji: browser/HP asli WebGPU/WebGL2 nyata (kompilasi
  shader GPU sungguhan, PCF visual), Termux/Android asli,
  model GLB/OBJ sebagai instance PBR (masih kubus grid),
  oklusi piksel persis, bayangan dari cahaya titik/spot.
