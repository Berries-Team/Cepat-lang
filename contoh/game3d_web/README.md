# game3d_web — contoh game 3D Cherry di web (fase 4 bagian D)

Pemakai menulis Vue saja (`utama.vu`, sintaks biasa Vue full Indo).
Compiler native `cherry-fase0/b-wasm-situs/wasm-situs.vu`
membangkitkan `hasil-web/utama.wasm` + host `hasil-web/index.html`
(HTML/JS hanya hasil generate, bukan sumber; `index.html` tidak
disimpan di pohon karena Perify paket menolak `.html` mentah).
`server.vu` backend native modul `situs`, `periksa-web.vu`
memeriksa hasil bangun dan gagal berisik bila kosong/rusak.

Isi adegan: kubus PBR (GGX, kasar 0,35 logam 0,15) instancing
2000 kubus dengan culling frustum + LOD, tekstur checker
(WebGL2 `createTexture` 64×64; WebGPU/CPU prosedural), bayangan
kontak (bukan shadow-map), fisika pantul gravitasi (klik =
impuls), animasi rotasi+skala, seret menggeser, cubit zoom,
overlay profiler. Renderer rantai WebGPU → WebGL2 → CPU,
subsistem hanya aktif sesuai tahap (on-demand).

## Hasilkan + uji bertahap

```sh
# dari akar repo
bin/br-x86_64 jalankan cherry-fase0/b-wasm-situs/wasm-situs.vu \
  contoh/game3d_web/utama.vu \
  contoh/game3d_web/hasil-web/utama.wasm \
  contoh/game3d_web/hasil-web/index.html
cd contoh/game3d_web
../../bin/br-x86_64 jalankan periksa-web.vu hasil-web
../../bin/br-x86_64 jalankan server.vu 18092 100
# buka http://127.0.0.1:18092/?tahap=0 .. ?tahap=8
```

Tahap: 0 clearColor, 1 segitiga, 2 kubus PBR, 3 instancing +
culling/LOD, 4 tekstur/model + bayangan, 5 klik/seret/cubit +
fisika/animasi/profiler (bawaan tanpa parameter), 6 tier
otomatis + resolusi dinamis terlihat di lapisan, 7 efek
bloom/HDR/AO/TAA/SSR toggle tombol lapisan, 8 sinar adaptif
ray tracing (WebGPU compute atau fallback CPU berlabel jujur;
fase 5D, demo khusus di `contoh/game_tier_cherry/`).
`periksa-web.vu` kini 35 cek. Hasil di div `#uji` +
`window.__ujiBertahap`/`window.__ujiFase4`/`window.__ujiFase5`,
galat merah di layar lewat div `#galat`. Lihat
`LAPORAN-FASE4-D.md` dan `../game_tier_cherry/LAPORAN-FASE5-D.md`.
