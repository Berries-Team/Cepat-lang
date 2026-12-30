# demo_sinar_cherry — ray tracing adaptif Cherry di web (fase 5B)

Pemakai menulis Vue saja (`utama.vu`, sintaks biasa full
Indo). Blok di dalam `adegan::dasar`:

```vue
sinar::adaptif {
    sampel = 8
    pantulan = 4
    benih = 2026
    bayangan = benar
    denoise = benar
    raster = benar
}
```

Compiler native `cherry-fase0/b-wasm-situs/wasm-situs.vu`
membangkitkan `hasil-web/utama.wasm` + host
`hasil-web/index.html` (HTML/JS/WGSL/GLSL hanya hasil
generate, bukan sumber; `index.html` tidak disimpan di
pohon). Tanpa blok `sinar::adaptif`, host dan WASM sinar
tidak diterbitkan (Smart On-Demand). `server.vu` backend
native modul `situs`, `periksa-web.vu` memeriksa hasil
bangun dan gagal berisik bila kosong/rusak.

Isi adegan: bola dan kubus difus/logam/kaca di tanah papan
catur, sinar primer/bayang/pantul. Rantai renderer
WebGPU compute BVH → WebGL2 fragment → CPU WASM
(`sinar_render`) → raster canvas2d untuk tier rendah tanpa
GPU. Sampel dan pantulan efektif dibatasi tier perangkat
(rendah 1/1, sedang 2/2, tinggi 4/3, ultra 8/4), resolusi
sinar diskala tier (0,4/0,6/0,8/1,0) dan bergerak mengikuti
ema waktu bingkai, akumulasi temporal + denoise 3x3 sadar
tepi. Klik mengganti benih, seret menggeser kamera, cubit
zoom; ketiganya me-reset akumulasi temporal.

`render-cpu-sinar.png` adalah bukti render CPU native
640x360 (temporal 16 sampel/piksel + denoise) dari
`render_png.vu` memakai `stdlib/cherry/sinar.vu`.

## Hasilkan + jalankan

```sh
# dari akar repo
bin/br-x86_64 jalankan cherry-fase0/b-wasm-situs/wasm-situs.vu \
  contoh/demo_sinar_cherry/utama.vu \
  contoh/demo_sinar_cherry/hasil-web/utama.wasm \
  contoh/demo_sinar_cherry/hasil-web/index.html
cd contoh/demo_sinar_cherry
../../bin/br-x86_64 jalankan periksa-web.vu hasil-web
../../bin/br-x86_64 jalankan server.vu 18093 100
# buka http://127.0.0.1:18093/

# render PNG CPU native ulang
../../bin/br-x86_64 jalankan render_png.vu
```

Batas jujur: browser/HP asli belum teruji (WebGPU/WebGL2
baru DOM/GPU palsu Node); CPU WASM terbukti render di
Node, native terbukti di x86_64. Lihat
`benchmark/cherry-fase5b/LAPORAN.md`.
