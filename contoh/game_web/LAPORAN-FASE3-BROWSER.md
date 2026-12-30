# Cherry fase 3 — uji bertahap browser host (2026-12-30)

Baseline `vue-lang-cherry-fase2/contoh/game_web`, salinan kerja
`vue-lang-cherry-fase3-browser/`. Sumber tetap Vue native
(`utama.vu`, `server.vu`, `periksa-web.vu`, generator
`cherry-fase0/b-wasm-situs/wasm-situs.vu`); HTML/JS hanya host
tipis hasil generate di `hasil-web/index.html`.

## Akar server hasil-web kosong

`hasil-web/index.html` tidak disimpan di pohon (Perify paket
menolak `.html` mentah), salinan segar hanya berisi `utama.wasm`
(basi pula: 3688 byte tersimpan vs 3886 hasil generate). Server
langsung keluar `hasil-web/... kosong` (terbukti exit 1).
Perbaikan: bangkitkan kedua berkas, generator memvalidasi magic
`0061736d` + membaca balik hasil tulis (ukuran sama) dan gagal
berisik exit 1 bila kosong/rusak, `periksa-web.vu` memeriksa
13 hal dan gagal berisik, `server.vu` menolak per berkas +
magic salah dengan pesan berisi perintah bangkitkan.

## Cara uji bertahap di HP/browser

```sh
bin/br-x86_64 jalankan cherry-fase0/b-wasm-situs/wasm-situs.vu \
  contoh/game_web/utama.vu contoh/game_web/hasil-web/utama.wasm \
  contoh/game_web/hasil-web/index.html
cd contoh/game_web
../../bin/br-x86_64 jalankan periksa-web.vu hasil-web
../../bin/br-x86_64 jalankan server.vu 18091 100
# buka http://127.0.0.1:18091/?tahap=0 .. ?tahap=5
```

Tahap: 0 clearColor, 1 segitiga, 2 kubus, 3 instancing,
4 tekstur/model (checker prosedural di atas model kubus — belum
impor GLB/OBJ), 5 klik/seret/cubit/profiler (bawaan tanpa
parameter). Hasil tampil di div `#uji` + `window.__ujiBertahap`,
galat tampil merah di layar HP lewat div `#galat`
(`window.onerror` + `unhandledrejection`, dipasang sebelum wasm
dimuat), console mencatat fetch/content-type/ukuran/magic/
`WebAssembly.validate`/`instantiate`. WebGL memeriksa handle
kosong + `getError` sesudah compile/link/clearColor/draw;
WebGPU `onuncapturederror`, `pushErrorScope/popErrorScope`,
`shader.getCompilationInfo()`, handle kosong, submit selesai.

## Checklist bukti lokal (tanpa browser live)

- [x] Bangun hasil: `utama.wasm` 3886 byte magic `00 61 73 6d`,
  `index.html` 39005 byte; contoh situs lain ikut terbangkitkan.
- [x] Bangun kosong/rusak gagal berisik: `periksa-web.vu` folder
  kosong exit 1 (13 GAGAL), wasm bukan-magic exit 1, server
  magic salah exit 1, masukan generator tidak ada exit 1.
- [x] Server lokal curl: `GET /` 200 `text/html` 39005 byte
  (cmp sama), `GET /utama.wasm` 200 `application/wasm`
  Content-Length 3886 (cmp sama, magic sama), `/api/sehat` hidup.
- [x] Host di Node DOM/GPU palsu (alat uji eksternal di luar
  pohon, bukan sumber): sintaks JS lulus, validate=true,
  instantiate lulus; CPU tahap 0–5 lulus; WebGL2 palsu tahap
  0/1/3/5 (draw 3/1 segitiga, 36/5000 instancing, getError
  NO_ERROR); WebGPU palsu tahap 0/3 (getCompilationInfo 0 pesan,
  errorScope bersih, draw 36/5000); klik #2 seret #3 cubit #1
  profiler overlay segar; onerror div tampil block.
- [x] `render-cpu-fase3.png` render CPU berlabel jujur, bukan
  screenshot browser.
- [ ] BELUM: browser/HP asli (WebGPU/WebGL2 nyata, sentuh cubit
  nyata, tekstur/model GLB) — subagent tanpa browser live;
  buka `?tahap=0..5` berurutan di HP dan laporkan div `#uji`/
  `#galat` bila ada.
