# Bagian B — Cherry inti + render web (Fase 1)

Kerja hanya di salinan `vue-lang-cherry-fase1-b` (baseline
`vue-lang-cherry-fase0` tidak diubah). Sumber native `.vu` semua,
tepat 1 `install.sh` di pohon. Penampung browser (`.html` hasil generate) hanya output compiler
`.vu`, bukan sumber, dan disimpan di luar pohon paket
(`~/workspace/cherry-fase1-b-hasil/`) karena Perify menolak `.html`
mentah di paket resmi.
Three.js/Node hanya alat ukur eksternal di `/tmp`, tidak masuk pohon.
Tidak push, tidak paket.

## Yang diterapkan

- Inti native `stdlib/cherry/inti.vu` (198 baris): adegan, kamera
  orbit (yaw/pitch terjepit, jarak cubit, posisi), rantai gpu,
  bahan kaca (fresnel + alfa), cahaya arah/lingkungan (difus +
  spekular), keputusan sesuai-perlu, sudut instance, rentang kotor.
  Titik tetap milli.
- Impor native `stdlib/cherry/impor_model.vu` (325 baris): OBJ teks
  dan GLB biner. Aset buatan sendiri `aset/buat_aset.vu` menghasilkan
  `kristal.obj` + `kristal.glb` (6 verteks, 8 segitiga, normal keluar).
- Compiler `cherry-fase1/b-inti-web/wasm-situs.vu` (3763 baris, evolusi
  compiler Fase 0; compiler Fase 0 di salinan tidak diubah): sintaks
  biasa Vue full Indo `kamera::orbit` (jarak/putar/tunduk/
  putar_otomatis/jarak_min/jarak_maks), `bahan::kaca`
  (warna/tembus/kasar/kilau), `cahaya::arah`, `cahaya::lingkungan`,
  `model::impor` (berkas/ukuran), `adegan::dasar animasi`,
  `@klik/@seret/@cubit`, `gpu::webgl2`, `fu() hasil angka`,
  `cherry::mulai()`. Model OBJ/GLB dibaca saat kompilasi, dinormalisasi,
  normal muka dihitung, disimpan segmen data WASM di 90112
  (ekspor `cherry_model_ptr/jumlah`), host mengunggah sekali.
- Render host generate: WebGPU utama (instanced 1 float/kubus +
  model, seragam orbit/bahan/cahaya 80 B, 2 draw), WebGL2 cadangan
  (GLSL ES 3.00 instanced + model), kanvas CPU terakhir (sampel
  maks ±400 kubus + model painter). Rantai otomatis
  WebGPU → WebGL2 → CPU; `gpu::webgl2` memaksa mulai WebGL2;
  `gpu::mati` CPU. Kanvas diganti bila konteks GPU sudah terambil
  lalu gagal, jadi fallback tidak mati karena konteks eksklusif.
- Orbit nyata: seret pointer mengubah yaw/pitch, cubit dua jari dan
  roda mengubah jarak terjepit jarak_min/maks; penangan
  `@seret/@cubit/@klik` pengguna dipanggil dari WASM
  (`tangani_seret/cubit`). Sesuai-perlu: adegan diam
  (`animasi = salah`, `putar_otomatis = salah`) menggambar sekali
  lalu loop berhenti sampai kotor (seret/cubit/klik/terlihat lagi);
  sembunyi/luar layar berhenti; termal/idle Fase 0 dipertahankan.
- Perify situs fail-closed: batas orbit/bahan/cahaya/warna heks,
  arah cahaya bukan nol, penangan event harus ada, `@seret/@cubit`
  hanya adegan/kamera orbit, model hanya `.obj/.glb`, tanpa `..`,
  ≤1 MiB, verteks 3–512, segitiga 1–512, indeks dalam rentang,
  jumlah kubus 1–20000. 8 kasus negatif di `uji/negatif/` semua
  rc=1 dan wasm tidak ditulis.

## Contoh dan hasil generate

`contoh/utama.vu` (otomatis, 5000 kubus + kristal GLB, orbit
otomatis), `contoh/webgl2.vu` (WebGL2, 900 kubus + kristal OBJ),
`contoh/cpu-diam.vu` (CPU diam sesuai-perlu, 400 kubus + GLB),
`contoh/gpu-mati.vu` (kompatibilitas Fase 0). Hasil generate di
`~/workspace/cherry-fase1-b-hasil/`:
utama.wasm 3795 B, webgl2.wasm 3196 B, cpu-diam.wasm 3273 B,
gpu-mati.wasm 2276 B; html ±31,4 KB. `WebAssembly.validate` true,
12 ekspor, JS host lolos `node --check`, handler seret/cubit dan
data model (24 verteks segitiga, maks |pos| 900 milli, normal
pertama 608/486/608) teruji di Node.

## Benchmark CPU adegan besar vs Three.js r188

Node v24.22.1 x86_64 host bersama, adegan identik (sudut sama,
selisih maks 2,4e-7 rad), CPU update saja, p50 ms/bingkai,
median 3 run, diulang 2× penuh p50 stabil. CSV:
`benchmark/Cherry-Fase1-B-Benchmark.csv`.

| Varian | N=5000 p50 | N=20000 p50 | upload |
|---|---:|---:|---:|
| Three naive | 0,70–0,83 | 2,92–3,10 | — |
| Three InstancedMesh penuh | 0,62–0,66 | 3,56–3,58 | 312,5 / 1250 KB |
| Three Instanced jendela 16% | 0,097–0,132 | 0,56–0,57 | sama |
| Three Instanced kotor 10% | 0,059–0,060 | 0,35 | sama |
| **Cherry Fase 1 penuh + seragam orbit/bahan/cahaya** | **0,0239** | **0,0928** | **19,6 / 78,2 KB** |
| Cherry jendela 16% | 0,0038 | 0,0148 | 3,1 / 12,5 KB |
| Cherry kotor 10% | 0,0025 | 0,0094 | 2,0 / 7,8 KB |

CPU update Cherry Fase 1 ±26–28× InstancedMesh di 5000 dan ±38× di
20000; jendela ±26–35× dan kotor ±24× pembanding adilnya. Target
10× CPU update tercapai. Ini BUKAN bingkai total: rasterisasi GPU
60–240 ribu segitiga dan vsync sama-sama belum terukur, jadi klaim
10× bingkai total tidak dibuat.

## Screenshot

`hasil/tangkapan-cpu.png` (760×460, 4223 warna unik) dirender
renderer CPU native `.vu` (`uji/tangkapan_render.vu`, PNG dari
stdlib gambar, tersimpan tanpa kompresi 1,4 MB): grid kubus kaca
sampel 200 dari adegan 5000 + kristal tengah, orbit yaw/pitch sama
contoh utama. Chrome headless lokal ditolak kebijakan Hatch
(`Hatch WebGL domain policy is required`), jadi screenshot browser
hidup WebGPU/WebGL2 belum diambil — perlu parent agent.

## Verifikasi

- Uji native inti+impor `uji/uji_inti_impor.vu`: 32/32 lolos.
- 4 contoh kompilasi Perify situs bersih; 8 negatif ditolak.
- `br bangun` akar: 54 berkas, 249 VDK + 53 inti, offline,
  Perify 100/100 (89 detik).

## Batas jujur GPU/browser

- Belum teruji peramban hidup (subagent tanpa browser; Chrome CLI
  diblokir kebijakan): jalur WebGPU/WebGL2, pointer orbit, pinch,
  IntersectionObserver, fetch wasm relatif perlu uji parent agent
  di browser asli. Yang terverifikasi: WASM, ekspor, rumus, sintaks
  host, data model, renderer CPU native.
- Belum teruji Termux/ARM64 perangkat asli; compiler jalan x86_64.
- Satu adegan, satu bahan, satu model (≤512 segitiga), tanpa depth
  buffer (kaca transparan tanpa urut kedalaman per objek), CPU
  sampel ±400 kubus, GLB hanya POSITION float32 + indeks u16/u32
  tanpa tekstur/animasi/kerangka, OBJ tanpa material.
- Sudut instance di luar rentang kotor sengaja basi sampai
  gilirannya (tradeoff termal Fase 0).

Reproduksi: `bin/br-x86_64 jalankan cherry-fase1/b-inti-web/wasm-situs.vu
cherry-fase1/b-inti-web/contoh/utama.vu ~/workspace/cherry-fase1-b-hasil/utama.wasm
~/workspace/cherry-fase1-b-hasil/utama.html` lalu sajikan folder itu
lewat HTTP dan buka `utama.html`.
