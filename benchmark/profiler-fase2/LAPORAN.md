# Cherry Fase 2 Bagian A — Profiler Overlay

Baseline salinan `vue-lang-cherry-fase1-perbaikan` ke
`vue-lang-cherry-fase2-profiler`. Native `.vu` semua, Perify,
on-demand, tepat 1 `install.sh` (lama, tidak diubah). Web target
WASM saja, bukan APK. Tidak push, tidak package.

## Yang dibuat

- `stdlib/cherry/profiler_overlay.vu` — inti overlay native.
  FPS EMA, CPU/GPU/bingkai p50/p95/p99, draw call terakhir/maks/
  rata, memori terakhir/puncak, subsistem belum/aktif/idle/mati
  (16 id), tugas jalan/lewat, frame pacing (jitter EMA, lewat
  tenggat, skor permille), resolusi dinamis, tier perangkat.
  GPU `-1` dilaporkan "tidak terukur", tidak dikarang.
- `cherry-fase0/b-wasm-situs/wasm-situs.vu` — blok baru
  `profiler::dasar { aktif = benar, segar = 15, target_fps = 60 }`
  dan `masukan <profiler>`. Overlay host hanya diterbitkan bila
  blok aktif ada; tanpa blok tidak ada kode overlay di host dan
  kait bingkai tinggal satu cek `window.__profilerBingkai` kosong.
  Logika histogram/hysteresis/resolusi/tier sama dengan native.
  Resolusi dinamis web benar-benar mengubah ukuran canvas.
  Waktu GPU web adalah proksi waktu submit WebGPU yang sudah ada,
  bukan timestamp query GPU.
- `contoh/cherry_profiler_web/utama.vu` — contoh web WASM.
- `uji/tes_cherry_profiler_overlay.vu` — 46 cek.
- `benchmark/profiler-fase2/ukur_profiler.vu` + `mentah-1..3.csv`.

## Cara cepat lawan fase 1

Fase 1 (`sesuai_perlu`/`profil`): persentil mengurutkan salinan
256 sampel + alokasi tiap query, laporan memanggilnya 6 kali,
hitungan subsistem pindai ulang, pegangan dikosongkan per byte,
catat per bingkai menyalin nama + pindai statistik.

Fase 2: histogram 1024 ember lebar 32 µs per CPU/GPU/bingkai,
catat O(1), p50/p95/p99 satu pindai berhenti dini lalu cache
sampai kotor lagi, hitungan subsistem bertahap O(1), pengosongan
per 8 byte, mati = cek ajaib + bendera lalu berhenti (tanpa
sampel/alokasi/teks), teks hanya saat `profiler_teks_siap`
mengizinkan. Galat persentil ≤16 µs (setengah ember); terukur
p50 CPU 9479 lawan 9488 µs dan p99 GPU 19694 lawan 19696 µs pada
sampel yang sama. Nilai >32768 µs masuk ember luapan.

Hysteresis: resolusi pita 75–105% target, turun 3× beruntun di
atas pita (−50‰, jeda 30), naik 10× di bawah pita (+25‰, jeda
60), batas 500–1000‰. Tier 0–3 ambang naik 700/1100/1600 lawan
turun 550/900/1300, naik 8× beruntun, turun 3×, jeda 120,
termal 1 membatasi tier ≤2 dan termal 2 ≤1 seketika.

## Benchmark (x86_64 host bersama, median 3 run, `mentah-*.csv`)

| Beban sama persis | Fase 1 | Fase 2 | Rasio |
|---|---:|---:|---:|
| 6 query persentil ×500, cache segar | 195 ms | <1 ms | >195× |
| 6 query persentil ×500, kotor tiap putaran | 195 ms | 3 ms | 65× |
| Laporan teks ×2000 | 820 ms | 17 ms | 48× |
| Buat+bebas pegangan ×2000 | 37 ms | 6 ms | 6,2× |
| Catat per bingkai | 584 ms/200 rb (`profil_masuk+keluar`) | 68 ms/1 jt (`profiler_bingkai` penuh) | ±43× per bingkai |

Overhead on/off per 1 jt bingkai: loop kosong 2 ms, profiler
mati 16 ms (±14 ns/bingkai di atas kosong), profiler hidup
68 ms (±66 ns/bingkai, ±52 ns di atas mati) — sekitar 0,0004%
dari anggaran bingkai 16,7 ms. Hidup mencatat jauh lebih banyak
(interval, CPU, GPU, draw, memori, pacing) daripada pembanding
fase 1 yang hanya masuk/keluar satu simbol.

## Verifikasi

- `br jalankan uji/tes_cherry_profiler_overlay.vu`: LOLOS SEMUA
  (FPS, persentil, pacing, subsistem, tugas, teks on-demand,
  mati tidak mencatat, hysteresis resolusi/tier, bebas ganda dan
  pakai-setelah-bebas ditolak).
- Regresi `uji/tes_cherry_impor_model.vu`: LOLOS SEMUA.
- WASM: contoh profiler terbit `utama.wasm` 2086 byte, Perify
  situs bersih, overlay ada di host; contoh lama tanpa blok
  profiler tidak memuat kode overlay. Sintaks JS host dan
  `WebAssembly.compile` kedua modul sah (alat ukur luar paket).
  Harness logika overlay: 120 bingkai 60 fps tampil FPS 60,0
  pacing skor 1000; beban berat 25 ms menurunkan skala
  100%→55% dan tier 2→1. Berkas `.html` hasil generate tidak
  disimpan di pohon karena Perify paket menolak `.html` mentah;
  buat ulang dengan perintah di bawah. `.wasm` disimpan di
  `benchmark/profiler-fase2/web/`.
- `br bangun` akar: 56 berkas, 249 VDK + 55 inti, offline,
  Perify 100/100.
- Audit: tepat 1 `install.sh`, diff lawan fase 1 hanya
  `wasm-situs.vu` berubah + 4 tambahan di atas.
- Belum teruji: peramban/WebGPU hidup, Termux/ARM64 perangkat
  asli. Angka host bersama x86_64, bukan perangkat Gagahs.

## Buat ulang contoh web

```sh
./bin/br-x86_64 jalankan cherry-fase0/b-wasm-situs/wasm-situs.vu \
  contoh/cherry_profiler_web/utama.vu utama.wasm utama.html
```
