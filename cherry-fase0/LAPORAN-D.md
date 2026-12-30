# Bagian D — Buffer instance terintegrasi + Three.js r188 + situs HTTP (Fase 0)

Kerja hanya di salinan `vue-lang-cherry-fase0-wasm2`. Implementasi full
`.vu` native. Three.js/Node hanya alat ukur eksternal di
`cherry-fase0/alat-ukur/` (bukan sumber, bukan paket; three r188 dipasang
di `/tmp`, tidak ada `node_modules`/`package.json` di pohon). Tepat satu
`install.sh` di seluruh pohon. Tidak push, tidak package.

## Integrasi (prototipe opt5 jadi nyata)

- `cherry-fase0/b-wasm-situs/wasm-situs.vu` (2898 baris, compiler `.vu`
  dari Bagian B dibawa masuk lalu diubah di salinan ini): ekspor WASM baru
  `cherry_bingkai_batch(t, mulai, hitung)`, `cherry_bingkai_batch_jendela
  (t, kolom, x0, lebar, y0, tinggi)`, `cherry_batch_ptr()` = 8192.
  Satu float sudut radian per kubus, kapasitas 20000, memori 2 halaman
  (131072 B). Rentang/jendela dijepit di WASM (tidak bisa menulis keluar
  buffer). Posisi grid dihitung shader dari `instance_index`.
- Sintaks biasa Vue: `kubus::kaca { jumlah = 5000  kolom = 100 }`.
  Perify situs menolak jumlah di luar 1..20000 dan kolom di luar
  1..jumlah (3 kasus uji rc=1, wasm tidak ditulis).
- Host hasil generate: WebGPU instanced asli — buffer vertex
  `stepMode:'instance'` 1 float, ekspansi 36 verteks kubus di shader
  WGSL (rotY=sudut, rotX=sudut/3+0,42), satu `draw(36, jumlah)`,
  `writeBuffer` hanya rentang kotor. On-demand: tingkat termal 1
  memperbarui separuh bergilir, tingkat 2/idle sepersepuluh; sembunyi/
  luar layar loop berhenti (dari Bagian B). CPU fallback menggambar
  sampel maks ±400 kubus dari buffer yang sama.
- `hasil/utama.wasm` 3325 B (sebelum 2780 B), `gpu-mati.wasm` 2181 B.
  `WebAssembly.validate` true, 8 ekspor. Selisih sudut batch vs rumus
  maks 2,4e-7 rad. Jendela 40x20 mengubah tepat 800 sel, 0 di luar.
  JS host hasil generate lolos `node --check`.

## Benchmark adegan identik vs Three.js r188 asli

Node v24.22.1 x86_64 host bersama, CPU update saja (GPU/upload tidak
terukur, upload analitik). N=5000 (60 ribu segitiga), p50 ms/bingkai,
2 run penuh, p50 stabil <2%:

| Varian | p50 | draw | upload KB |
|---|---:|---:|---:|
| Three naive | 0,819–0,822 | 5000 | — |
| Three InstancedMesh | 0,634–0,642 | 1 | 312,5 |
| Cherry lama per objek | 2,009–2,025 | 1 | 1406,3 |
| **Cherry batch terintegrasi penuh** | **0,023** | 1 | 19,5 |
| Three Instanced culling (adil) | 0,102–0,144 | 1 | 312,5 |
| **Cherry batch jendela terlihat** | **0,007** | 1 | 3,1 |
| Three Instanced dirty 10% (adil) | 0,063–0,089 | 1 | 312,5 |
| **Cherry batch kotor 10%** | **0,003–0,004** | 1 | 2,0 |

Batch penuh ±27x CPU update InstancedMesh dan ±87x jalur Cherry lama;
jendela ±15–20x pembanding adilnya; kotor ±16–21x. N=20000 pola sama:
batch 0,092 vs Instanced 2,543–2,564 (±28x), lama 7,486–7,631.
p95/p99 sebagian varian terkontaminasi lonjakan penjadwalan host
bersama (puluhan ms) — p50 yang dikutip. Ini CPU update, BUKAN waktu
bingkai total: rasterisasi 60 ribu segitiga identik dan vsync sama,
jadi klaim 10x bingkai total tetap tidak terbukti.

## Situs backend HTTP native x86_64

`contoh/situs_biasa` di-`br bangun` (Perify profil ketat lolos), ELF
x86-64 statis 78160 B, diukur loopback, Connection: close per request,
server sekuensial satu utas. Run sesudah cache halaman (dibangun
sekali di `.vu`, bukan per request):

| Rute | n | req/s | p50 ms | p95 ms |
|---|---:|---:|---:|---:|
| GET / (2124 B) | 300 | 423 | 1,25 | 2,85 |
| GET /api/sehat | 1000 | 602 | 0,84 | 1,96 |
| GET /api/sapa | 1000 | 743 | 0,74 | 1,50 |
| GET /api/pengguna/42 | 1000 | 862 | 0,68 | 1,02 |
| GET 404 | 500 | 798 | 0,72 | 1,22 |
| POST /api/gema CSRF sah | 500 | 508 | 1,08 | 1,89 |
| POST CSRF salah (403) | 200 | 518 | 1,03 | 2,05 |
| sehat konkurensi 10 | 1000 | 1098 | 5,33 | 44,8 |
| sehat konkurensi 50 | 1000 | 745 | 8,91 | 67,2 |

Semua status sesuai harapan. Bottleneck jujur: terima sekuensial +
close per request + log per request di contoh; p99 konkurensi 50
±1020 ms di semua run (konsisten, mengarah ke jalur timeout
`tunggu_siap` 1000 ms/backlog — belum diperbaiki, di luar cakupan D).
p99 sekuensial 30–60 ms juga muncul di benchmark WASM, jadi sebagian
lonjakan adalah host bersama.

## Batas GPU/browser

- Belum teruji peramban asli (subagent tanpa peramban hidup): jalur
  WebGPU instanced, IntersectionObserver, fetch relatif perlu uji
  parent agent. Di Node tidak ada WebGPU; yang terverifikasi adalah
  WASM, ekspor, rumus, dan sintaks host.
- Belum teruji Termux/ARM64 perangkat asli; compiler jalan x86_64.
- CPU fallback sampel ±400 kubus, bukan 5000 penuh; sudut instance di
  luar rentang kotor sengaja basi sampai gilirannya (tradeoff termal).
- Kapasitas batch 20000 kubus (Perify), satu adegan, satu warna kubus.
- Simpul jalur lama masih selisih maks 12,16 px vs rumus JS (Taylor
  fixed-point); jalur batch sudutnya eksak, rotasi di shader float.

Reproduksi: `bin/br-x86_64 jalankan cherry-fase0/b-wasm-situs/wasm-situs.vu
cherry-fase0/b-wasm-situs/contoh/utama.vu cherry-fase0/b-wasm-situs/hasil/utama.wasm
cherry-fase0/b-wasm-situs/hasil/index.html`, lalu alat ukur di
`cherry-fase0/alat-ukur/` dengan `THREE_MODULE` menunjuk three r188 di
luar pohon.
