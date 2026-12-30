# Cherry fase 5 bagian D — host uji bertahap tahap 6–8 + demo tier/sinar (2026-12-31)

Salinan kerja `vue-lang-cherry-fase5-d/` dari
`vue-lang-cherry-fase4`. Sumber tetap Vue native (`utama.vu`,
`server.vu`, `periksa-web.vu`, generator
`cherry-fase0/b-wasm-situs/wasm-situs.vu`, Perify situs bersih
saat bangkitkan); HTML/JS hanya host tipis hasil generate.
Subsistem on-demand per tahap, tidak aktif sebelum tahapnya.
Tahap 0–5 tidak diubah perilakunya (fisika/animasi/impuls kini
kumulatif tahap >= 5, bawaan tanpa `tahap` di halaman tetap 5).

## Perluasan host tahap 6–8

- Sintaks Vue baru: blok `tier::otomatis` (`aktif`,
  `target_fps` 15–240), `efek::dasar` (`bloom`/`hdr`/`ao`/
  `taa`/`ssr` benar/salah), `sinar::dasar` (`aktif`,
  `pantulan` 0–4, `sampel` 1–8) wajib di dalam adegan +
  `cherry::mulai()`, dan `tahap = 0..8` di `halaman::dasar`.
  Nilai ngawur ditolak Perify generator (keluaran tidak ditulis).
- 6 tier otomatis + dynamic resolution terlihat: tier
  perangkat awal tercatat, evaluasi tiap 900 ms mengikuti
  emaDelta terhadap target fps (turun bila berat, naik sesudah
  3× ringan, tidak naik bila kualitas dipaksa/termal), skala
  resolusi dinamis cadence 500 ms di tahap >= 6, lapisan bawah
  `#lapisan` menampilkan tier awal→sekarang, `ubahTier`,
  `ubahSkala`, skala, ukuran render, jumlah gambar. Jumlah
  instance dibatasi kapasitas buffer GPU saat tier berubah.
- 7 efek bloom/HDR/AO/TAA/SSR toggle: tombol lapisan
  hidup/mati + `window.__efekToggle`, keadaan awal dari
  `efek::dasar` (tanpa blok bawaan semua hidup). WebGPU uniform
  buffer + WebGL2 uniform `uEfek` satu-pass fragment (bloom
  ambang terang, HDR Reinhard, AO pendekatan normal, SSR
  pendekatan fresnel — bukan blur/ray-march multi-pass,
  dilabeli di lapisan), TAA jitter subpiksel pola 4 bingkai,
  CPU pendekatan 2D berlabel. Jalur render3d: toggle state
  jalan, shader efeknya belum diterapkan (tercatat
  `efek-render3d`).
- 8 sinar adaptif demo ray tracing: adegan 3 bola + lantai
  checker, bayangan sinar ke cahaya, pantulan rekursif/iteratif.
  Renderer WebGPU: compute shader WGSL (storage buffer →
  staging → `mapAsync` → kanvas overlay `#sinarKanvas`,
  `getCompilationInfo` dicek). WebGL2/CPU/render3d/compute
  gagal: fallback CPU ray tracing di overlay yang sama dengan
  label jujur jalur + alasan di lapisan dan `#uji`, raster
  utama tetap jalan. Resolusi basis tier 64×36–160×90,
  pantulan/sampel dibatasi `sinar::dasar` dan tier, turun
  separuh bila emaDelta > 26 ms (adaptif tercatat).
- Contoh baru `contoh/game_tier_cherry/` (bawaan tahap 8,
  2000 kubus) di samping `game3d_web` yang host-nya sama dan
  `periksa-web.vu`-nya ikut naik 21 → 35 cek.

## Checklist bukti lokal (tanpa browser live)

- [x] Bangkitkan: game_tier `utama.wasm` 5938 byte magic
  `0061736d`, `index.html` 72498 byte; game3d_web wasm 5547
  byte html 72485; game3d_cherry (render3d) dan game_web tetap
  bangkit + periksa lama lulus.
- [x] `periksa-web.vu` 35 cek lulus game_tier + game3d_web;
  folder kosong exit 1 (35 GAGAL), wasm magic salah exit 1,
  `tahap = 9` dan `bloom = ngawur` ditolak Perify exit 1
  keluaran tidak ditulis.
- [x] Server native curl game_tier: `GET /?tahap=8` 200
  `text/html` 72498 byte cmp sama, `GET /utama.wasm` 200
  `application/wasm` 5938 byte cmp sama, `/api/sehat` 200 hidup.
- [x] Host Node DOM/GPU palsu (alat eksternal
  `~/workspace/vue-lang-cherry-fase5-d-uji-host.cjs`, bukan
  sumber): sintaks JS lulus, `WebAssembly.validate=true`;
  CPU/WebGL2/WebGPU palsu tahap 0–8 semua instantiate;
  tahap 6 bingkai berat 50 ms: tier sedang→rendah (CPU/WebGL2)
  dan tinggi→rendah 2× (WebGPU), skala turun tercatat,
  lapisan berisi tier + resolusi; tahap 7 efekJalan kelimanya
  > 0 di tiga renderer, uniform WebGL2 terkirim, toggle tombol
  bloom + `__efekToggle` hdr mati/hidup lagi; tahap 8 CPU
  fallback label CPU + piksel > 0, WebGL2 fallback label raster
  tetap jalan, WebGPU compute dispatch + salin buffer +
  `sinar-compute` label + piksel hasil readback > 0; regresi
  tahap 5 klik/seret/cubit/fisika-impuls/profiler/onerror
  `#galat` block; regresi render3d tahap 8 CPU fallback
  berlabel render3d. `HARNESS_LULUS semua` (69 cek lulus).
- [x] `render-cpu-fase5d.png` render CPU eksternal adegan
  sinar yang sama, berlabel jujur bukan screenshot browser.
- [ ] BELUM: browser/HP asli (WebGPU compute + shader efek
  nyata, WebGL2 uniform efek, sentuh nyata, performa sinar di
  perangkat) — subagent tanpa browser live; buka
  `?tahap=6`, `?tahap=7`, `?tahap=8` berurutan di HP dan
  laporkan div `#uji`/`#lapisan`/`#galat` bila ada. Belum push,
  belum Zip final.
