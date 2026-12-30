# Cherry fase 5A — tier otomatis + efek lanjutan web

Baseline `vue-lang-cherry-fase4` disalin ke `vue-lang-cherry-fase5-a`,
baseline tidak diubah. Target web saja WASM + WebGPU utama /
WebGL2 / CPU, bukan APK. Tepat 1 `install.sh`, 0 bahasa lain
ditambah di pohon (alat ukur Node di luar pohon), `.md`
dipertahankan, tidak ada berkas sementara/hasil sampah baru.

## Yang dibangun

- `stdlib/cherry/tier_otomatis.vu` — skor kemampuan (renderer
  WebGPU/WebGL2/CPU, SIMD, memori, DPR, inti, pointer kasar,
  layar), plafon renderer (CPU ≤ menengah, WebGL2 ≤ kuat, ultra
  wajib WebGPU), preset lemah/menengah/kuat/ultra (DPR, skala
  awal/min/maks, FPS, maks gambar, ukuran bayangan, masker efek,
  sampel AO, langkah SSR, radius bloom), ring frame 256 +
  p50/p95/p99 cache, hysteresis resolusi dinamis (turun 50‰
  sesudah 3 jendela berat, naik 25‰ sesudah 10 ringan) dan tier
  (turun sesudah 3 jendela p95 > 115% / p99 > 160% target, naik
  sesudah 8 jendela p95 < 70% + p99 < 95%, jeda 120), termal dan
  renderer-turun memangkas seketika, gerbang capability efek.
- `stdlib/cherry/efek_lanjutan.vu` — kernel milli ACES/Reinhard/
  gamma sRGB, IBL iradiansi gradien + mip prefilter + BRDF
  split-sum, bloom lolos-terang lutut lunak + bobot blur, TAA
  jitter Halton + campur clamp tetangga, AO sampel + gabung,
  SSR pantul/langkah/kena/pudar, biaya relatif, pipa satu kanal.
  Masukan luar rentang ditolak −1 (fail-closed).
- `cherry-fase0/b-wasm-situs/wasm-situs.vu` — blok sintaks biasa
  `lingkungan::ibl`, `hdr::dasar`, `taa::dasar`, `bloom::dasar`,
  `ao::dasar`, `ssr::dasar` di dalam `adegan::dasar` +
  `kualitas::lemah/menengah/kuat` (alias lama tetap jalan).
  Perify memvalidasi semua rentang, warna `#rrggbb`, wajib
  adegan/kubus/`cherry::mulai`, tolak bersama `dunia::ecs`.
  Tiap blok aktif menerbitkan tepat satu fungsi WASM
  (`efek_ibl/hdr/taa/bloom/ao/ssr`) dan kode host-nya; tanpa blok
  tidak diterbitkan. Host: deteksi kemampuan + skor sama rumus
  native, tier awal + hysteresis frame p50/p95/p99 + resolusi
  dinamis (`window.__tier`), IBL di shader utama WGSL/GLSL/CPU,
  adegan linear ke target HDR (`rgba16float` WebGPU, `RGBA16F`
  WebGL2 bila `EXT_color_buffer_float` selain itu `rgba8`
  dicatat), TAA jitter proyeksi + riwayat ping-pong clamp 3×3,
  bloom bright+blur 9-tap dua arah setengah resolusi, AO SSAO
  dari kedalaman, SSR ray-march ruang layar, komposit ACES+gamma
  (Reinhard bila tanpa HDR). Efek di luar preset/capability
  diturunkan jujur: pass tidak jalan, tercatat
  `window.__efek.diturunkan`. CPU: IBL/bloom/HDR perkiraan per
  muka + overlay, TAA/AO/SSR nonaktif dan dinyatakan.
- `contoh/game_efek_cherry/` — contoh sintaks biasa semua blok +
  profiler, `periksa-web.vu`, `server.vu`, README,
  `hasil-web/utama.wasm` (9826 byte; `index.html` hasil generate
  tidak disimpan di pohon, sama seperti fase 4).
- `uji/tes_cherry_tier_efek.vu`, `benchmark/cherry-fase5a/`.

Catatan compiler: `((a / b) % 2 == 0)` salah dinilai compiler
saat ini (terbukti probe: nilai 1 tetapi cabang ==0 diambil);
kernel fase 5A menyimpan uji bit ke variabel dulu. Ini workaround
di kode baru, logika dasar bahasa tidak diubah.

## Bukti uji lokal (x86_64, bukan perangkat asli)

- Native: `tes_cherry_tier_efek` lulus semua (skor/plafon/preset/
  gerbang, hysteresis turun 3 jendela + jeda, naik 8 jendela,
  termal, renderer turun, dynres, semua kernel efek),
  `tes_cherry_render3d` dan `tes_cherry_profiler_overlay`
  regresi lulus, gagal total 0.
- Generate contoh efek: WASM 9826 byte, magic `0061736d`,
  `WebAssembly.validate` true (Node eksternal), ekspor
  `efek_ibl/hdr/taa/bloom/ao/ssr` dan nilainya cocok native
  (ibl 800/200, hdr ACES 803, taa 1180, bloom 1200/0/50,
  ao 666/0, ssr 810/0), `cherry3d_saring` kepala sama fase 4.
  `periksa-web.vu` 37/37 lulus. Sintaks JS host lulus parse.
- On-demand: host `game3d_cherry` tanpa blok efek tidak mengandung
  `efekPostGpu/Gl/Cpu`, `iblIrad`, `uJitter`, fragmen AO/SSR;
  WASM-nya 8477 byte sama ukuran baseline tanpa ekspor efek.
  Contoh bloom-saja: WASM hanya mengekspor `efek_bloom`, host
  tanpa IBL/jitter (nama rujukan fungsi TAA dan deklarasi fragmen
  kosong masih ada sebagai lem, badan kodenya tidak diterbitkan).
- Perify negatif: paparan 99999 + langkah SSR 500 ditolak,
  keluaran tidak ditulis, kode keluar 1.

## Benchmark CPU native (`bench_tier_efek.vu`, 2 run)

262144 piksel satu kanal per iterasi. CPU bersama berisik,
rentang dua run dilaporkan apa adanya; ini biaya kernel CPU
native, bukan GPU — post GPU jalan paralel per piksel di shader
dan belum terukur di browser/HP asli. Mahalnya AO/SSR/TAA di CPU
adalah alasan gerbang capability menurunkannya di renderer CPU.

| ukuran | run1 | run2 |
|---|---:|---:|
| tanpa efek | 18,3 ms | 24,0 ms |
| HDR saja | 184 ms | 203 ms |
| IBL+HDR | 264 ms | 253 ms |
| bloom+HDR | 290 ms | 210 ms |
| semua efek pipa | 295 ms | 428 ms |
| TAA campur | 50,0 ms | 52,1 ms |
| AO 12 sampel | 682 ms | 960 ms |
| SSR maks 24 langkah | 84,5 ms | 130 ms |
| tier catat 1 juta bingkai | 33 ms | 102 ms |
| tier persentil kotor 10 ribu query | 134 ms | 176 ms |
| tier switching 2000 jendela (60 ribu bingkai) | 28 ms | 30 ms |

Simulasi switching beban berganti tiap 50 jendela: 16 perubahan
tier + 37 perubahan skala dalam 60 ribu bingkai — hysteresis
bergerak mengikuti beban tanpa osilasi tiap jendela. Rasio semua
efek lawan tanpa efek di CPU ±16–18× per piksel satu kanal;
di GPU biaya ini terbagi paralel dan dipangkas preset tier +
resolusi dinamis, tetapi angka GPU belum terbukti.

## Cara uji

```sh
bin/br-x86_64 jalankan uji/tes_cherry_tier_efek.vu
bin/br-x86_64 jalankan benchmark/cherry-fase5a/bench_tier_efek.vu
bin/br-x86_64 jalankan cherry-fase0/b-wasm-situs/wasm-situs.vu \
  contoh/game_efek_cherry/utama.vu \
  contoh/game_efek_cherry/hasil-web/utama.wasm \
  contoh/game_efek_cherry/hasil-web/index.html
cd contoh/game_efek_cherry
../../bin/br-x86_64 jalankan periksa-web.vu hasil-web
../../bin/br-x86_64 jalankan server.vu 18093 100
```

## Batas jujur

- Belum teruji browser hidup WebGPU/WebGL2 maupun HP/Termux asli
  Gagahs: shader WGSL/GLSL post, target HDR, riwayat TAA, dan
  tier di perangkat nyata belum terbukti jalan, baru sintaks JS,
  validasi WASM, kernel native/WASM, dan periksa-web statis.
- IBL lingkungan gradien prosedural langit/tanah, bukan peta
  lingkungan HDR hasil prefilter konvolusi; mip hanya tingkat
  kasar di kernel native.
- SSR normal dari turunan kedalaman (bukan G-buffer), AO tanpa
  normal G-buffer; keduanya pendekatan ruang layar.
- Bind group post WebGPU dibuat per pass per bingkai (belum
  di-cache); target dibuat ulang saat ukuran berubah.
- Generate wasm-situs di mesin ini 20–45 detik per contoh
  (CPU bersama ter-throttle), bukan angka perangkat asli.
- Tidak push, tidak Zip final, sesuai tugas.
