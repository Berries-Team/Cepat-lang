# Bagian C — Cherry Fase 2 Web (WASM/WebGPU/WebGL2/CPU + situs)

Baseline `vue-lang-cherry-fase1-perbaikan` disalin utuh ke
`vue-lang-cherry-fase2-web`; kerja hanya di salinan ini, web saja.
Native `.vu` semua (compiler host, backend situs, contoh game);
Node/curl hanya alat ukur eksternal di `/tmp`, tidak ada
`package.json`/`node_modules` di pohon, tepat satu `install.sh`.
Tidak push, tidak package.

## Berkas berubah/baru

- `cherry-fase0/b-wasm-situs/wasm-situs.vu` — compiler WASM + host
  generate fase 2 (jalur dipertahankan agar perintah lama tetap jalan).
- `stdlib/situs/situs.vu` + `stdlib/web/statis.vu` — statis cache,
  ETag/304, MIME `application/wasm`.
- `contoh/game_web/{utama.vu,server.vu,berries.vue,README.md}` +
  `hasil-web/{index.html,utama.wasm}` hasil generate.
- `uji/batch_net/tes_situs_statis_fase2.vu` — uji native situs.
- `cherry-fase2-web/bukti/render-*.png` — potret render (lihat batas).

## Host generate: rantai renderer + tier + resolusi dinamis

- Sintaks biasa Vue baru, divalidasi Perify on-demand:
  `renderer = gpu::otomatis|webgpu|webgl2|mati`,
  `kualitas = kualitas::otomatis|rendah|sedang|tinggi|ultra`,
  `resolusi = resolusi::dinamis|tetap` di `halaman::dasar`;
  `gpu::webgl2()` juga sebagai pernyataan. Perify menolak renderer/
  kualitas/resolusi tidak dikenal, warna kubus bukan `#rrggbb`,
  adegan di luar 160x120..3840x2160, jumlah/kolom di luar batas lama
  (6 kasus uji rc=1, wasm tidak ditulis).
- On-demand sungguhan: mode `mati` tidak menerbitkan kode
  WebGPU/WebGL2, mode `webgpu` tidak menerbitkan WebGL2 dan
  sebaliknya, tanpa adegan kode Cherry tidak diterbitkan (stub
  `cherry_mulai` saja). Ukuran host contoh utama 25.752 B otomatis,
  22.854 B webgpu, 23.134 B webgl2, 20.229 B mati (fase 1: 16.008 B
  otomatis tanpa WebGL2/tier).
- Rantai otomatis WebGPU → WebGL2 → CPU; `device.lost` WebGPU turun
  ke WebGL2/CPU, `webglcontextlost` turun ke CPU. WebGL2 asli:
  GLSL ES 3.00, `gl_VertexID` ekspansi 36 verteks kubus sama seperti
  WGSL, atribut sudut instanced divisor 1, VAO, `bufferSubData`
  hanya rentang kotor, satu `drawArraysInstanced(TRIANGLES,0,36,N)`,
  blend src-alpha, antialias mengikuti tier. Koreksi aspek
  tinggi/lebar di kedua shader (kubus tidak lagi melar 16:9).
- Tier perangkat (inti, `deviceMemory`, DPR, pointer kasar/layar
  kecil, ada WebGPU; bisa dipaksa `kualitas::`): rendah/sedang/
  tinggi/ultra mengatur DPR maks 1/1,25/1,5/2, skala awal
  0,6/0,75/0,9/1, skala min–maks, fps 30/60/60/60, sampel CPU
  160/256/400/600, kubus digambar maks 2000/5000/12000/20000 dengan
  kolom efektif `ceil(kolom*sqrt(digambar/jumlah))` agar grid tidak
  bergaris, pecahan update, antialias. Resolusi dinamis: skala
  backing canvas ±0,1 tiap ≥1,5 dtk (turun bila EMA delta rAF
  >19,5 ms atau kerja >14 ms, naik bila kerja <6 ms dan delta
  <18 ms), dijepit skala tier, CSS tetap. Termal/idle/visibility/
  IntersectionObserver fase 1 dipertahankan.
- Lebih cepat di host: profil waktu ring buffer 600 (dulu
  `push`+`shift` O(n) tiap bingkai) + `__profilSitus.ringkas()`
  p50/p95; CPU fallback tanpa alokasi per kubus (gradien/warna muka/
  view simpul/urutan muka di-cache, insertion sort array tetap);
  `WebAssembly.instantiateStreaming` dengan fallback arrayBuffer;
  tombol potret + `window.__cherryPotret()`.

## WASM batch lebih cepat, hasil eksak sama

Rumus sudut lama per instance (kali/modulo/bagi berulang) diganti:
tabel 100 nilai suku waktu `floor(tmod*(50+sisa)/100) mod 6283`
dihitung sekali per panggilan ke garuk 4096, basis `i*137 mod 6283`
dan sisa `i*29 mod 100` maju inkremental dengan satu koreksi,
per instance tinggal muat+tambah+koreksi+konversi+simpan.
Rentang ≤96 memakai rumus langsung (biaya tabel tidak menang).
Integer eksak: selisih maks vs rumus 2,37e-7 rad (sama fase 1,
itu pembulatan f32), jendela 40x20 mengubah tepat 800 sel 0 di luar.

Node v24 x86_64 host bersama, p50 ms/panggil, fase 1 → fase 2:

| Jalur | Fase 1 | Fase 2 | Rasio |
|---|---:|---:|---:|
| batch penuh 5000 | 0,0244 | 0,0112 | 2,2x |
| batch penuh 20000 | 0,0956 | 0,0416 | 2,3x |
| batch kotor 500 | 0,00242 | 0,00132 | 1,8x |
| jendela 40x20 | 0,00447 | 0,00245 | 1,8x |
| batch kecil 50 | 0,00025 | 0,00025 | sama |

Harga: wasm contoh utama 3325 → 3846 B (+521 B dua jalur loop).
Ini CPU update saja, bukan bingkai total/GPU.

## Situs backend + contoh game web terintegrasi

- `situs_tipe_isi` (`.wasm` → `application/wasm` persis, syarat
  `instantiateStreaming`; `mime_dari_path` di `statis.vu` juga
  ditambah), `situs_etag`, `situs_kirim_statis` (Cache-Control
  immutable/no-cache + ETag + `If-None-Match` → 304 badan kosong),
  `situs_kirim_dengan_kepala`, validator kepala ekstra multi-baris
  anti-suntikan. Keep-alive/backlog/NODELAY fase 1 tidak diubah.
- `contoh/game_web`: klik adegan/tombol = skor/level, ambil
  `/api/skor`; server native membaca `hasil-web/index.html` +
  `utama.wasm` sekali ke cache memori, ETag dihitung sekali.
  `br bangun` contoh lolos Perify profil ketat (ELF 76.397 B).
- Uji loopback nyata: `/` 200 text/html no-cache+ETag, `/utama.wasm`
  200 application/wasm immutable+ETag, unduhan sha256 identik
  berkas (biner utuh), `If-None-Match` → 304, `/api/sehat`,
  `/api/skor`, 404, keep-alive 2 request 1 koneksi (curl Re-using).
- Angka situs jujur: klien Node http host bersama sangat berderau
  (c1 sehat fase 1 1131–1905 req/s vs fase 2 1434–2003 req/s,
  tumpang tindih; ~1 eror/1000 saat server menutup sesudah 8
  request/koneksi ada di kedua fase). Tidak diklaim req/s situs
  lebih cepat; kemenangan situs adalah byte: muat ulang wasm
  3527 B → 0 B (304) atau tanpa request (immutable), dan streaming
  compile. Server tetap sekuensial satu utas.

## Verifikasi

- Generate contoh utama/gpu-mati/varian webgpu/webgl2/rendah-tetap/
  game: Perify bersih, JS host lolos `node --check`, keberadaan
  fungsi renderer sesuai mode (on-demand terbukti dari isi host).
- Simulasi host Node DOM/GPU mock (bukan peramban): desktop
  WebGPU tier ultra draw(36,5000) upload 20 KB/bingkai; tanpa
  WebGPU turun WebGL2 drawArraysInstanced(36,5000) uniform
  kolom/jumlah/aspek benar; ponsel layar kecil tanpa GPU tier
  rendah CPU 2000 kubus 504x284 fps 30; delta 25 ms skala
  1→0,75, delta 8,3 ms skala 1→1,2; potret mengembalikan data URL.
- Uji native: `TES_SITUS_STATIS_FASE2:ok`,
  `TES_SITUS_KEEPALIVE:ok` lewat `br jalankan` (Perify ikut).
- Potret render `cherry-fase2-web/bukti/`: rasterisasi CPU eksternal
  segitiga shader yang sama (36 verteks, blend src-alpha, tanpa
  depth) memakai sudut asli ekspor WASM game: 1440x810 5000 kubus
  60.000 segitiga 89,0% piksel bukan latar; tier rendah 720x405
  2000 kubus; kubus tunggal 960x540 bentuk kubus utuh sesudah
  koreksi aspek. Dilihat visual, tidak kosong/tidak melar.

## Batas browser/perangkat (wajib uji parent)

- Subagent tanpa peramban hidup: WebGPU/WebGL2/CPU asli, tier dari
  perangkat nyata, resolusi dinamis, klik adegan, potret canvas
  (terutama WebGPU `toDataURL` sesudah submit), dan
  `instantiateStreaming` belum teruji di peramban. Yang teruji:
  WASM/ekspor/rumus, sintaks + logika host lewat mock, HTTP nyata.
  Uji parent: jalankan server game, buka `/`, cek status renderer/
  tier/resolusi, `__profilSitus.ringkas()`, klik adegan skor naik,
  tombol potret, paksa `renderer = gpu::webgl2` dan `gpu::mati`,
  muat ulang cek 304/immutable di devtools.
- Belum teruji Termux/ARM64 perangkat asli; compiler/server jalan
  x86_64 host. Satu adegan, satu warna kubus, kapasitas 20000,
  CPU fallback sampel tier (bukan semua kubus), sudut di luar
  rentang kotor sengaja basi saat termal/idle (tradeoff lama).
- GPU fill/antialias WebGPU (tanpa MSAA), waktu GPU asli, dan
  bingkai total belum terukur; klaim cepat hanya batch CPU update,
  jalur WebGL2 menggantikan CPU sampel, resolusi dinamis, dan
  byte cache situs.
