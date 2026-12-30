# Cherry Fase 3 Bagian ECS/Aset/2D — Laporan

Salinan `vue-lang-cherry-fase3-ecs` dari `vue-lang-cherry-fase2`.
Implementasi native `.vu` semua; Node dan curl hanya alat ukur
eksternal di `/tmp` (bukan sumber, bukan paket). Tepat satu
`install.sh` di akar, tidak ada sumber bahasa lain masuk pohon.
Tidak push, tidak package. Angka rinci di `hasil-ecs.csv` folder ini.
Host x86_64 bersama, derau antarwaktu besar.

## Yang dibangun

- `stdlib/cherry/ecs.vu` — ECS native arketipe/SoA: entitas
  berpegangan generasi, komponen bitmask posisi/kecepatan/sprite/
  nyawa/tabrak, arketipe dan kolom hanya dibuat saat pertama dipakai
  (Smart On-Demand), migrasi tambah/hapus komponen, hapus tukar,
  query wajib/tolak, sistem gerak pantul batas, gerak rentang
  sebagian, animasi hanya menulis bingkai berubah, rusak/nyawa,
  tabrak AABB, kemas batch sprite dan kemas rentang kotor saja,
  spawn banyak deterministik. Posisi milli satuan tetap, 0 GC.
- `stdlib/cherry/aset2d.vu` — registri tekstur/atlas/sprite:
  anggaran byte, format RGBA8/RGB8/ALFA8, hitung mip, atlas dengan
  gutter dan UV basis poin, sprite animasi loop/pingpong/sekali,
  tabel UV siap unggah, tekstur atlas prosedural RGBA nyata.
- `cherry-fase0/b-wasm-situs/wasm-situs.vu` — blok sintaks biasa Vue
  `dunia::ecs`, `atlas::dasar`, `sprite::dasar` di dalam
  `adegan::dasar`, API `cherry::ledak()`, `cherry::tambah_sprite(n)`,
  `ecs::hidup()`, Perify batas kapasitas/jumlah/atlas/sprite.
  Ekspor WASM baru `ecs2d_mulai/langkah/langkah_sebagian/jumlah/
  ptr/ledak/tambah/atlas_isi`: arketipe SoA tiga segmen di memori
  linear, batch sprite f32 delapan field, atlas prosedural sama
  pola aset native. Host hasil generate hanya menerbitkan kode
  sprite bila ada dunia ECS: WebGL2 instanced satu draw call,
  fallback kanvas 2D CPU, tier dan resolusi dinamis fase 2 tetap.
- `contoh/game2d_cherry/` — game 2D kecil web full Indo
  `masukan <cherry>`: 3000 sprite, klik ledak, skor/level, tambah
  sprite, profiler, backend situs native + `berries.vue`.
- `uji/tes_cherry_ecs_aset2d.vu`, `benchmark/cherry-fase3/`
  (`bench_ecs.vu` native, `contoh-100k-ecs.vu` WASM).

## Uji

- Native: `tes_cherry_ecs_aset2d` lolos semua (arketipe sesuai
  perlu, query, gerak/pantul, migrasi, generasi pegangan lama
  ditolak, animasi diam tanpa dt, kemas kotor, rusak, tabrak,
  kapasitas penuh, UV atlas, anggaran byte, pola RGBA).
  Regresi `tes_cherry_impor_model` dan `tes_cherry_profiler_overlay`
  lolos semua.
- WASM valid (Node `WebAssembly.validate`) untuk game2d, contoh
  100k ECS, dan contoh 100k fase 2. Ekspor dijalankan alat ukur
  eksternal: mulai 3000, langkah 120 bingkai posisi tetap dalam
  batas, sel atlas sah, sebagian 10% tepat 240 dari 2400 segmen
  bergerak, ledak 25, tambah 500, atlas 37.504 piksel buram dari
  65.536, jepit liar kapasitas/dt tidak trap.
- Perify menolak kapasitas 100001, jumlah melebihi kapasitas,
  atlas tidak habis dibagi, sprite terlalu besar, API asing.
- Tanpa ECS keluaran WASM contoh `game_web` identik byte-per-byte
  dengan baseline fase 2 (3886 byte, valid).
- Server game2d `br bangun` Perify ketat lolos, `/` 200,
  `/utama.wasm` 200 `application/wasm` valid, `/api/skor` dan
  `/api/sehat` 200. Sintaks JS host hasil generate lolos
  `node --check`.
- Belum teruji: browser hidup WebGL2/Canvas2D (tidak ada browser di
  sesi ini), WebGPU untuk sprite 2D belum ada (kubus tetap
  WebGPU), Termux/Android asli.

## Benchmark ECS vs batch fase 2

Modul WASM yang sama (`contoh-100k-ecs.vu`, kapasitas ECS dan kubus
sama-sama 100000), host Node eksternal, median 5 putaran. Kerja
tidak setara persis: batch fase 2 menulis satu float sudut per
instance, langkah ECS menggerakkan 85% entitas dengan pantul batas
lalu mengemas delapan field f32 per sprite untuk semua entitas.

| Skala | ECS langkah | Batch fase 2 | Rasio | ECS kotor 10% | Batch rentang 10% |
|---|---:|---:|---:|---:|---:|
| 5.000 | 0,087 ms | 0,018 ms | 4,8x lebih lambat | 0,004 ms | 0,002 ms |
| 20.000 | 0,295 ms | 0,070 ms | 4,2x | 0,017 ms | 0,005 ms |
| 100.000 | 1,491 ms | 0,326 ms | 4,6x | 0,095 ms | 0,024 ms |

100 ribu sprite update+kemas 1,49 ms jauh di bawah anggaran
bingkai 16,7 ms; unggah batch 32 byte/sprite lawan 4 byte/instance
kubus. Atlas 256x256 prosedural 1,29 ms sekali saat mulai, spawn
100 ribu 1,74 ms. Memori modul bench 116 halaman (7,25 MB) untuk
kapasitas ECS 100k + kubus 100k + atlas.

Native `bench_ecs.vu` median 3 run langkah penuh (gerak+kemas):
5k 0,160 ms, 20k 0,653 ms, 100k 4,166 ms; kotor 10% 100k
0,303 ms. Native lebih lambat dari WASM karena panggilan `mem::`
per field; loop panas sudah di-inline dari 34 ms ke kisaran ini.

## Temuan

Helper compiler dengan variabel lokal `geser` yang dipanggil lewat
`gadai baca` menghasilkan indeks ekspor sampah di WASM; logika
indeks seret/cubit di-inline dan keluaran non-ECS kembali identik
baseline. Layak dicatat sebagai dugaan bug codegen native, belum
diisolasi minimal.
