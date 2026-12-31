# Benchmark Cherry Fase 9 vs Fase 8 — A/B Sesi Sama

Tanggal uji: 31 Desember 2026. Host x86_64 bersama, pin CPU untuk ukur
waktu, selang-seling A/B, median. CSV: `Cherry-Fase9-Benchmark.csv`.

## JSON + PNG native (µs/op, median 7 putaran)

Fixture: JSON 2.366.671 B, 20.000 objek, 260.001 simpul; PNG PIL
1024² RGBA 2.512.160 B (39 IDAT). Keluaran identik kedua fase.

| uji | fase8 | fase9 | rasio f8/f9 | pembanding | vs pembanding |
|---|---:|---:|---:|---:|---:|
| json_parse | 23186 | 18222 | 1,27× | Node 25870 | 1,42× |
| json_parse_tulis | 31461 | 26587 | 1,18× | Node 44709 | 1,68× |
| json_tulis | 8186 | 8074 | 1,01× | Node 19252 | 2,38× |
| json_parse_teks | 32378 | 27339 | 1,18× | — | — |
| png_decode | 71338 | 68365 | 1,04× | PIL 51281 | 0,75× kalah |

Gerbang 5× gambar/JSON **belum lulus**, tidak diklaim. Akar lambat:
`mem::alok` mmap segar, menyentuh arena = page fault; tape 16 byte
kemas dan inflate tanpa salin IDAT mengurangi byte disentuh.

## Multiplayer WebSocket (16 pemain bergerak, 300 tick, median 3)

| jalur | µs/tick | byte kawat/tick |
|---|---:|---:|
| delta biner WS per pengamat | 643 | 1569 |
| JSON teks sekali | 316 | 19563 |

Byte delta **12,46× lebih kecil**; CPU encode delta ~2× JSON-sekali
(16 baseline), ±13 ms CPU/detik pada 20 Hz.

## GPU host (harness palsu + Chrome headless CPU fallback)

- Kubus: 1 draw maks 20rb → **1 draw maks 100rb**
  (`drawIndexedIndirect` args `[36,100000,0,0,0]`).
- Post: 0 pass → 5 pass (semua efek), 2 (bloom mati), 0 (semua mati).
- Partikel: 1 draw 50rb + 1 dispatch compute 782 workgroup (WebGPU).
- Upload rentang kotor pecahan 4 dari 100rb: 100.000 B saja.
- Host index.html 89.015 → 124.700 B; wasm identik 6.547 B.

## Batas jujur

GPU asli/HP belum teruji; harness membuktikan dispatch/logika, bukan
kinerja GPU. Angka absolut hanya sesi/host ini; rasio A/B yang sah.
