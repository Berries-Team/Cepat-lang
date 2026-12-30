# Cherry Fase 1 — Integrasi A–D

Satu compiler WASM kanonis: `cherry-fase1/wasm-situs.vu`
(gabungan A larik/teks/komponen/tautan/bidang/seret/cubit generik,
B orbit/bahan/cahaya/model OBJ-GLB/WebGL2/sesuai-perlu, dan
D batch inkremental kapasitas 100.000 kubus). Salinan compiler
per bagian dan Fase 0 dihapus agar tidak ada tiga kebenaran;
contoh dan laporan per bagian tetap dipertahankan.

Tata letak memori WASM gabungan: kolam teks 1024, buffer batch
8192–408192, tabel kecepatan 408192, larik 409600 bila ada adegan
(16384 tanpa adegan), model 458752. Halaman memori 1 tanpa Cherry,
7 dengan Cherry, 8 hanya bila ada model.

```text
./bin/br-x86_64 jalankan cherry-fase1/wasm-situs.vu \
  cherry-fase1/contoh/utama.vu hasil/utama.wasm hasil/index.html
```

- `a-wasm-situs/contoh/` — contoh A (utama, gpu-mati, gpu-webgpu).
- `b-inti-web/` — contoh/uji/aset B, inti native di `stdlib/cherry/`.
- `c-native/` — satu sumber desktop + APK, alat desugar di `alat/`.
- `benchmark/` — beban JSON A; D di `benchmark/cherry-fase1-d/`.
- Backend situs native: `stdlib/situs/situs.vu`, contoh
  `contoh/situs_biasa/`.

Target Fase 1 hanya web: game di web lewat WASM
WebGPU/WebGL2/CPU + backend native situs. Bagian C native/APK
adalah sampingan, bukan target dan bukan gerbang lulus fase ini.
