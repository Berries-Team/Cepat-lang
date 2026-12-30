# Cherry fase 6 jalur C — uji browser hidup (2026-12-31)

Salinan `vue-lang-cherry-fase6-c/`. Contoh `game_tier_cherry`
(+ `game3d_web` tahap 8) dibangkitkan ulang dari `utama.vu` oleh
generator native `cherry-fase0/b-wasm-situs/wasm-situs.vu`
(Perify situs bersih), disajikan `server.vu` native modul
`situs`, dibuka Chrome headless asli
`/opt/meta-chromium/chrome` 158.0.8127.123
(`--headless=new --no-sandbox --use-angle=swiftshader
--enable-unsafe-webgpu`, varian vulkan/webgl2/cpu juga dicoba)
lewat CDP, tahap 0–8 berurutan `?tahap=N`, console + div
`#uji`/`#galat`/`#lapisan` + screenshot tiap tahap ditangkap,
klik/seret/cubit/roda disuntik via CDP Input di tahap 5,
toggle efek di tahap 7, tombol ambil skor server di tahap 8.
Driver uji eksternal `sementara/f6_cdp.py` (bukan sumber),
hasil mentah `sementara/f6-hasil-*.json`, screenshot
`~/workspace/your_files/Cherry-Fase6-Browser-*.png` (22 berkas).

## Batas jujur lingkungan Chrome ini

- Chrome custom ini menolak start tanpa berkas policy domain
  WebGL (`--hatch-webgl-allowed-domains-file` + sha256); dipakai
  policy sempit satu domain uji `cherry.test`
  (`sementara/f6-policy.txt`) yang dipetakan
  `--host-resolver-rules` ke 127.0.0.1 dan
  `--unsafely-treat-insecure-origin-as-secure` hanya origin itu,
  plus `--no-proxy-server` (env proxy membuat `cherry.test`
  pergi ke egress proxy: `ERR_EMPTY_RESPONSE`).
- Navigasi langsung ke jaringan lokal tetap diblokir
  `ERR_BLOCKED_BY_LOCAL_NETWORK_ACCESS_CHECKS` walau izin CDP
  `localNetworkAccess` diberikan dan feature LNA dimatikan.
  Jadi request Chrome diteruskan intercept CDP `Fetch` ke
  server native yang sama di 127.0.0.1:18095 dan responsnya
  dipenuhi apa adanya (status/header/byte dari server native,
  terbukti di log server + `net 200 application/wasm`).
  Transport browser↔server bukan TCP langsung; isi dan
  rendering-nya asli. Server juga diverifikasi curl langsung:
  `GET /?tahap=8` 200 `text/html` 78170 B, `GET /utama.wasm`
  200 `application/wasm` 5099 B magic `0061736d`,
  `utama-tanpa-simd.wasm` 200 `application/wasm` 5157 B,
  `/api/sehat` hidup, `/api/skor` 200.
- **Backend yang benar-benar tampil: CPU di semua tahap dan
  semua varian.** `navigator.gpu` ada dan konteks aman, tetapi
  `requestAdapter()` kosong; `getContext('webgl2')` (juga
  `webgl`) null, termasuk varian `--use-vulkan=swiftshader
  --enable-features=Vulkan,...`, `--in-process-gpu`,
  swiftshader-webgl; tidak ada `/dev/dri` di VM ini. Host
  jatuh berlabel jujur: console `WebGPU tidak dipakai: adapter
  kosong`, `WebGL2 tidak dipakai: konteks webgl2 kosong`,
  renderer `cpu` di `#uji`/`#lapisan`/profiler, efek jalur
  `cpu pendekatan 2D bukan pass GPU`, sinar fallback CPU.
  Shader WebGPU/WebGL2 compile/link dan draw call GPU
  **belum teruji hidup** — bukan lulus, belum ada GPU-nya.
  Draw call CPU tercatat profiler (draw maks 2320, tahap 8
  draw 910), kanvas 648x365 (skala 0,90) → 540x304 (0,75),
  bukan 0, clearColor tahap 0 tampil.

## Hasil tahap 0–8 (utama, sesudah perbaikan)

Semua tahap `#galat` kosong `display:none`, nol console
error/exception sesudah perbaikan (sebelumnya satu 404
favicon). `#uji` semua lulus: wasm-magic-validate 5099 B,
instantiate (ekspor memory/mulai/tangani_klik/seret/cubit/
cherry_bingkai...), clearColor, segitiga, kubus PBR GGX CPU,
instancing 2000, culling terlihat 832 terpotong 1168, LOD
320/504/8, tekstur checker + bayangan kontak (dilabeli bukan
shadow-map), fisika/animasi, tier-awal kuat (2) skala 0,90,
efek bloom/hdr/ao/taa/ssr jalan CPU + toggle tombol lapisan
(`__efekToggle('bloom')` mati→hidup terbukti), sinar fallback
CPU 128x72 pantulan 2 sampel 2 → adaptif turun separuh
bertahap sampai 32x18 pantulan 1 sampel 1 saat emaDelta naik
ke ~150 ms, tier turun kuat→menengah→lemah `ubahTier#2`,
skala 0,90→0,75 `ubahSkala#1`, profiler overlay segar
(FPS headless CPU jujur ~1,6–6,3, GPU tidak terukur).
Interaksi tahap 5 via CDP: klik Skor 0→1 "Kena!", seret
"Adegan diseret." skor tetap 1, cubit dua jari "Adegan
dicubit.", roda tidak mengubah label. Tombol "Ambil skor
server" → label `Skor tertinggi server: 100` dari
`/api/skor` 200. `game3d_web` tahap 8 juga lulus pola sama
(wasm 4708 B). `periksa-web.vu` 35 cek lulus di kedua contoh
sesudah tiap pembangkitan ulang.

## Bug host ketemu di browser hidup, diperbaiki di salinan C

Semua di generator `cherry-fase0/b-wasm-situs/wasm-situs.vu`
(host hasil generate, sumber tetap Vue native/Perify/
on-demand; tidak ada HTML/JS sumber baru):

1. Seret di kanvas memicu klik sesudahnya (skor naik, label
   seret tertimpa "Kena!"). `daftar_seret` kini menandai
   `_abaikanKlik` bila gerak > 6 px, `daftar_klik`
   menghormatinya. Terbukti skor tetap 1 sesudah seret.
2. Profiler macet `menunggu bingkai` dan status macet
   bingkai 1 di fps rendah (segar hanya tiap 15/60 bingkai).
   Kini segar juga di bingkai pertama dan berbasis waktu
   (> 1000 ms), tetap on-demand per bingkai jalan.
3. `emaDelta` membuang bingkai > 100 ms sehingga lapisan
   mengklaim 16,7 ms saat fps sebenarnya ~2 dan tier turun
   "sebab bingkai berat emaDelta 16.7ms". Kini delta di-cap
   250 ms dan ikut statistik; emaDelta tampil jujur
   35→163 ms, sinar adaptif turun separuh karenanya.
4. Skala berubah karena tier tidak tercatat `ubahSkala#0`
   walau skala 0,90→0,75. `terapkanTier` kini mencatat
   `ubahSkala`/`skalaAkhir` saat skala benar berubah.
5. Favicon 404 di console tiap muat pertama. Host kini
   membawa `<link rel='icon'>` SVG data-URI ungu.
6. Overlay profiler yang kini hidup menutupi judul di
   kiri-atas; dipindah kanan-atas, font 10px, maks lebar
   430px/92vw. Masih overlay debug di atas halaman (sengaja),
   lapisan tahap 7–8 juga menutupi tombol bawah saat tampil.

Catatan belum diperbaiki: `server.vu` contoh berhenti sesudah
idle ~20 detik (`idle < 40` × 500 ms) — manusia yang membaca
halaman > 20 detik lalu klik ambil skor akan kena koneksi
mati; driver menahannya dengan ping `/api/sehat`. Perlu
keputusan: naikkan batas idle contoh atau dokumentasikan
sebagai server uji sekali jalan.

## Berkas berubah

- `cherry-fase0/b-wasm-situs/wasm-situs.vu` (6 perbaikan di
  atas).
- Hasil bangkit ulang: `contoh/game_tier_cherry/hasil-web/`
  (`index.html` 78170 B, `utama.wasm` 5099 B,
  `utama-tanpa-simd.wasm` 5157 B) dan
  `contoh/game3d_web/hasil-web/` (`index.html` 78157 B,
  `utama.wasm` 4708 B, skalar 4766 B).
- Laporan ini; alat/bukti uji di `sementara/f6_*` +
  screenshot `your_files/Cherry-Fase6-Browser-*.png`.
- Belum push, belum Zip. WebGPU/WebGL2/HP asli belum teruji.
