# Cherry Fase 5B — Ray Tracing Adaptif Web (sinar)

Salinan `vue-lang-cherry-fase5-b` dari `vue-lang-cherry-fase4`
(baseline tidak diubah). Semua sumber `.vu` full Indo sintaks
biasa; HTML/JS/WGSL/GLSL hanya host hasil generate compiler
`cherry-fase0/b-wasm-situs/wasm-situs.vu`, bukan sumber.
Node dan DOM/GPU palsu hanya alat ukur eksternal di `/tmp`.
Tidak push, tidak Zip final. Angka rinci di `hasil.csv`.
Host x86_64 bersama berderau (waktu nyata benchmark native
117 detik, CPU 62 detik), jadi angka satu iterasi kasar;
urutan besar dan rasio BVH lawan brute yang berarti.

## Yang dibangun

- Native `stdlib/cherry/sinar.vu`: dunia primitif bola dan
  kubus AABB, bahan difus/logam/kaca (bias Snell + Fresnel
  Schlick + pantul dalam total), tanah papan catur, cahaya
  matahari, sinar primer/bayang (kaca menghalangi 250
  permille, difus/logam penuh, berhenti awal)/pantul jalur
  iteratif (difus memantul acak belahan, logam cermin
  berjitter kasar), BVH SAH 12 ember bangun + traversal
  tumpukan terurut t masuk, brute force pembanding,
  akumulasi temporal, denoise 3x3 sadar tepi warna, tabel
  adaptif tier (skala resolusi sinar 400/600/800/1000
  permille, sampel 1/2/4/8, pantulan 1/2/3/4), skala
  adaptif ema hysteresis, keputusan raster fallback.
  Semua milli titik tetap, Perify native menolak kapasitas,
  radius, bahan, warna, kasar, ior di luar batas.
- Blok sintaks biasa di `adegan::dasar`:
  `sinar::adaptif { sampel = 8 pantulan = 4 benih = 2026
  bayangan = benar denoise = benar raster = benar }`.
  Perify generator: sampel 1-16, pantulan 0-8, wajib adegan
  + `cherry::mulai`, dilarang campur render3d/ecs/fisika/
  tulang/model. Smart On-Demand: tanpa blok, host dan WASM
  sinar tidak diterbitkan (contoh `game3d_web` lama generate
  ulang 5.547 byte sama persis ukuran baseline, nol kata
  sinar di host).
- WASM CPU ray tracer ekspor `sinar_render`/`sinar_ptr`
  (hanya bila blok ada): adegan demo 8 primitif brute f64,
  bayangan, difus/logam/kaca, jitter sampel, temporal
  akumulasi i32 (maks 259.200 piksel), denoise, kamera
  geser/jarak. Memori sinar di 2.097.152, framebuffer maks
  960x540.
- Host hasil generate hanya bila blok ada: WebGPU compute
  WGSL ray tracing traversal BVH (simpul/indeks dibangun
  host, diunggah storage buffer) + akumulasi temporal
  buffer + pass denoise compute + tampil; WebGL2 fragment
  ray tracing brute 8 primitif + temporal ping-pong
  tekstur 8-bit + denoise tampil; CPU WASM `sinar_render`
  putImageData diskala; raster canvas2d untuk tier rendah
  tanpa GPU. Adaptif: sampel/pantulan efektif =
  min(permintaan blok, batas tier), resolusi sinar =
  adegan x skala tier lalu skala bergerak dari ema waktu
  bingkai (turun 0,1 saat ema > 20 ms, naik 0,05 saat
  ema < 8 ms, batas setengah sampai skala tier), temporal
  reset saat klik/seret/cubit/skala/resolusi berubah.
- Contoh `contoh/demo_sinar_cherry/`: `utama.vu`,
  `server.vu` backend situs, `periksa-web.vu`,
  `render_png.vu` render CPU native, `berries.vue`,
  `hasil-web/utama.wasm` 19.314 byte, `render-cpu-sinar.png`
  640x360 hasil temporal 16 sampel/piksel + denoise.

## Benchmark sinar primer per detik

Native x86_64, sinar primer saja (segmen bayang/pantul
tidak dihitung sebagai primer):

| Kasus | BVH | Brute | Rasio |
|---|---:|---:|---:|
| Demo 8 prim 320x180 s1 p3 | 132.413 | 143.283 | 0,92x |
| Demo 640x360 s1 p3 | 95.482 | — | — |
| Demo 320x180 s4 p3 | 123.804 | — | — |
| Sebar 512 prim 160x90 s1 p2 | 46.601 | 2.430 | 19,2x |
| Sebar 512 prim 320x180 s1 p2 | 17.407 | — | — |
| Sebar 4096 prim 80x45 s1 p1 | 17.603 | 225 | 78,2x |
| Sebar 4096 prim 320x180 s1 p2 | 12.546 | — | — |

BVH bangun: 512 primitif 337 simpul 7 ms, 4096 primitif
2.759 simpul 188 ms. Jujur: di adegan demo 8 primitif
brute sedikit lebih cepat dari BVH (biaya simpul tidak
terbayar); BVH menang besar mulai ratusan primitif.
Uji primitif per render turun dari 19,4 juta (brute 512)
ke 109 ribu (BVH) dan 36,1 juta (brute 4096) ke 29 ribu.

WASM CPU di Node (adegan demo brute 8 primitif):
320x180 s1 p3 366.879 sinar/detik, s4 p3 denoise temporal
750.489, 640x360 s1 p2 822.857. Angka naik karena urutan
pemanasan JIT dan derau host; bukan janji FPS perangkat.

## Verifikasi

- `uji/tes_cherry_sinar.vu` lulus semua: tabel adaptif,
  Perify native, BVH lawan brute adegan demo (768 sinar,
  t dan indeks sama) dan sebar 512 (2.000 sinar, t sama,
  uji primitif BVH 5.280 lawan brute 1.024.000), bayangan
  difus penuh/kaca 250/bebas, render BVH dan brute piksel
  sama persis, pantulan dan bayangan mengubah gambar,
  temporal 4 bingkai, denoise.
- WASM contoh `WebAssembly.validate` true, ekspor
  `sinar_render`/`sinar_ptr`, render Node 320x180 dan
  640x360 menghasilkan gambar bola/kubus yang sama dengan
  native (diperiksa visual dari PPM eksternal).
- Host di Node DOM/GPU palsu (alat eksternal): jalur CPU
  WASM (12 bingkai drawImage, skala adaptif turun 1 ke 0,9
  karena ema berat), WebGL2 palsu (24 draw), WebGPU palsu
  (24 dispatch compute termasuk denoise, 12 draw tampil,
  WGSL 9.688 byte berisi compute + traversal BVH),
  raster tier rendah kualitas rendah (mode raster,
  resolusi sinar 288x162 sampel 1 pantulan 1). Galat kosong
  di semua jalur.
- `periksa-web.vu` contoh 27 cek lulus. Server lokal:
  index/wasm/api 200, wasm curl sama persis `cmp`.
- Perify negatif ditolak: sampel 99, tanpa
  `cherry::mulai`, campur material PBR.
- Regresi: `tes_cherry_render3d`, `tes_cherry_ecs_aset2d`,
  `tes_cherry_fase4b` lulus; `game3d_web` generate ulang
  tanpa sinar sama ukuran baseline.

## Batas jujur

- Browser/HP asli belum teruji: kompilasi WGSL/GLSL GPU
  sungguhan, dispatch compute, dan visual WebGPU/WebGL2
  baru terbukti di DOM/GPU palsu Node + pemeriksaan teks
  shader. CPU WASM terbukti render sungguhan di Node.
- Adegan sinar web masih adegan demo tetap 8 primitif
  (bola/kubus difus/logam/kaca + tanah); primitif dari
  blok pengguna/model GLB belum masuk jalur sinar.
  Native `sinar.vu` umum sampai 65.536 primitif.
- WASM CPU brute 8 primitif tanpa BVH (cukup untuk adegan
  demo); BVH ada di native dan WebGPU. WebGL2 brute.
- Temporal WebGL2 akumulasi tekstur 8-bit (presisi
  terbatas); WebGPU f32, WASM i32, native i32.
- Raster fallback hanya saat tier rendah dan renderer CPU
  (kanvas yang sudah terkunci konteks GPU tidak bisa
  pindah ke 2d); di GPU, ema berat ditangani turun skala.
- Termux/Android asli belum teruji untuk fase ini.
