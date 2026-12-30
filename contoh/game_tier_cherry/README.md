# game_tier_cherry — demo tier/efek/sinar Cherry di web (fase 5 bagian D)

Pemakai menulis Vue saja (`utama.vu`, sintaks biasa Vue full Indo).
Blok baru di dalam `adegan::dasar`: `tier::otomatis`
(`aktif`, `target_fps`), `efek::dasar` (`bloom`, `hdr`, `ao`,
`taa`, `ssr` nilai `benar`/`salah`), `sinar::dasar` (`aktif`,
`pantulan` 0–4, `sampel` 1–8), plus `tahap = 8` di
`halaman::dasar` sebagai tahap bawaan (tanpa blok itu bawaan
tetap tahap 5 seperti fase 4). Compiler native
`cherry-fase0/b-wasm-situs/wasm-situs.vu` membangkitkan
`hasil-web/utama.wasm` + host `hasil-web/index.html` (HTML/JS
hanya hasil generate, bukan sumber; `index.html` tidak disimpan
di pohon). `server.vu` backend native modul `situs`,
`periksa-web.vu` 35 cek memeriksa hasil bangun dan gagal berisik
bila kosong/rusak.

Tahap kumulatif on-demand (subsistem tidak jalan sebelum
tahapnya): 0 clearColor, 1 segitiga, 2 kubus PBR, 3 instancing
+ culling/LOD, 4 tekstur/model + bayangan, 5 klik/seret/cubit +
fisika/animasi/profiler, 6 tier otomatis + resolusi dinamis
terlihat di lapisan bawah (tier naik/turun mengikuti waktu
bingkai, skala render berubah, tercatat `ubahTier`/`ubahSkala`),
7 efek bloom/HDR/AO/TAA/SSR toggle tombol lapisan (WebGPU
uniform + WebGL2 uniform satu-pass shader; CPU pendekatan 2D;
bukan blur/ray-march multi-pass, dilabeli di lapisan), 8 sinar
adaptif ray tracing adegan 3 bola + lantai checker (WebGPU
compute bila renderer WebGPU, hasil buffer dibaca balik ke
kanvas overlay; fallback CPU ray tracing di overlay dengan
label jujur jalur dan alasannya, raster utama tetap jalan).
Resolusi/pantulan/sampel sinar mengikuti tier dan turun separuh
bila bingkai berat. Hasil di div `#uji` +
`window.__ujiBertahap`/`window.__ujiFase5`, galat merah di layar
lewat div `#galat`.

## Hasilkan + uji bertahap

```sh
# dari akar repo
bin/br-x86_64 jalankan cherry-fase0/b-wasm-situs/wasm-situs.vu \
  contoh/game_tier_cherry/utama.vu \
  contoh/game_tier_cherry/hasil-web/utama.wasm \
  contoh/game_tier_cherry/hasil-web/index.html
cd contoh/game_tier_cherry
../../bin/br-x86_64 jalankan periksa-web.vu hasil-web
../../bin/br-x86_64 jalankan server.vu 18095 100
# buka http://127.0.0.1:18095/?tahap=0 .. ?tahap=8 berurutan
# tanpa parameter langsung tahap 8
```

`render-cpu-fase5d.png` render CPU eksternal adegan sinar,
berlabel jujur bukan screenshot browser. Lihat
`LAPORAN-FASE5-D.md` untuk bukti harness dan batasnya
(browser/HP asli belum teruji).
