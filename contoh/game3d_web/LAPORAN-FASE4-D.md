# Cherry fase 4 bagian D — uji bertahap browser tahap 0–5 + game3d web (2026-12-30)

Salinan kerja `vue-lang-cherry-fase4-d/` dari `vue-lang-cherry-fase3`.
Sumber tetap Vue native (`utama.vu`, `server.vu`, `periksa-web.vu`,
generator `cherry-fase0/b-wasm-situs/wasm-situs.vu`, Perify situs
bersih saat bangkitkan); HTML/JS hanya host tipis hasil generate.
Subsistem on-demand per tahap, tidak aktif sebelum tahapnya.

## Perluasan host tahap

- 0 clearColor, 1 segitiga (tetap).
- 2 kubus PBR: GGX + Fresnel Schlick (kasar 0,35, logam 0,15,
  normal per muka) di shader WebGL2/WebGPU dan faktor PBR CPU.
- 3 instancing + culling/LOD: `hitungCullingLod` frustum nyata
  per instance (probe zoom 1,6: terlihat 832, terpotong 1168 dari
  2000; LOD0/1/2 = 320/504/8), draw GPU memakai jumlah terlihat,
  CPU melewati instance terpotong + muka LOD tepi, simpul LOD
  tier rendah 18 vs 36. Catatan jujur: draw GPU satu panggilan
  memakai hitungan terlihat sebagai jumlah instance (himpunan
  terlihat persis hanya di jalur CPU).
- 4 tekstur/model + bayangan: WebGL2 `createTexture` checker
  64×64 nyata + sampler di fragment; WebGPU/CPU checker
  prosedural; model kubus prosedural 36 simpul (belum impor
  GLB/OBJ); bayangan kontak ellipse/gelap bawah (bukan
  shadow-map).
- 5 klik/seret/cubit/fisika/animasi/profiler: klik = impuls
  fisika, seret menggeser, cubit zoom (mengubah culling),
  fisika gravitasi + pantul lantai, animasi rotasi + skala,
  overlay profiler. Galat merah di layar div `#galat`
  (`window.onerror` + `unhandledrejection`, sebelum wasm dimuat),
  hasil div `#uji` + `window.__ujiBertahap`/`__ujiFase4`.
  WebGL `getError` sesudah compile/link/tekstur/clear/draw;
  WebGPU `onuncapturederror`, errorScope, `getCompilationInfo`.

Contoh baru `contoh/game3d_web/` (2000 kubus kolom 50) di samping
`contoh/game_web/`; keduanya memakai host tahap yang sama.

## Checklist bukti lokal (tanpa browser live)

- [x] Bangkitkan: game3d `utama.wasm` 4766 byte magic `0061736d`,
  `index.html` 47765 byte; game_web wasm 4694 byte.
- [x] `periksa-web.vu` 21 cek lulus kedua contoh; folder kosong
  exit 1 (21 GAGAL), wasm magic salah exit 1, server magic salah
  exit 1 berisik.
- [x] Server native curl: `GET /?tahap=5` 200 `text/html`
  47765 byte cmp sama, `GET /utama.wasm` 200
  `application/wasm` Content-Length 4766 cmp sama magic sama,
  `/api/sehat` 200 hidup.
- [x] Host Node DOM/GPU palsu (alat eksternal
  `~/workspace/vue-lang-cherry-fase4-d-uji-host.cjs`, bukan
  sumber): sintaks JS lulus, `WebAssembly.validate=true`,
  instantiate lulus; CPU tahap 0–5, WebGL2 palsu 0–5 (draw
  3/1, 36/1 PBR, 36/2000 instancing, tekstur-gl tahap 4,
  getError NO_ERROR), WebGPU palsu 0/2/3/4/5
  (getCompilationInfo 0 pesan, errorScope bersih, draw
  36/1 dan 36/2000); interaksi klik #2 + fisika-impuls, seret
  #3, cubit #1 zoom=1,08, profiler overlay, onerror div block.
  `HARNESS_LULUS semua`.
- [x] `render-cpu-fase4d.png` render CPU dari simpul
  `cherry_bingkai` WASM, berlabel jujur bukan screenshot browser.
- [ ] BELUM: browser/HP asli (WebGPU/WebGL2 nyata termasuk
  shader PBR/tekstur, sentuh cubit nyata) — subagent tanpa
  browser live; buka `?tahap=0..5` berurutan di HP dan laporkan
  div `#uji`/`#galat` bila ada. Belum push.
