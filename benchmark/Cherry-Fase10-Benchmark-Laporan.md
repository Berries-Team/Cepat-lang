# Benchmark Cherry fase 10 (2026-12-31, x86_64 + Termux ARM64 asli)

Metode: A/B sesi sama selang-seling fase 9 vs fase 10, pin satu CPU
(`taskset -c 3`), 3 putaran, median. Fixture sama persis: JSON
2.604.731 B 20.000 objek 220.001 simpul; PNG PIL 1024×1024 RGBA
3.050.686 B. Catatan jujur: sesi A/B ini mesin ikut terbebani
kompilasi silang ARM64 latar, jadi angka absolut lebih lambat dari
sesi tenang fase 9; rasio A/B sesi sama yang dipakai. Keluaran JSON
identik 2.604.731 B cek byte 159, PNG cek 669973 di kedua fase.

## JSON/PNG pool arena vs fase 9 (median µs/op)

| Operasi | Fase 9 | Fase 10 pool | Rasio |
| --- | ---: | ---: | ---: |
| JSON parse mem | 35.738 | 31.527 | 1,13× |
| JSON parse+tulis | 49.538 | 40.775 | 1,22× |
| JSON tulis saja | 10.817 | 7.008 | 1,54× |
| JSON parse teks | 50.086 | 41.531 | 1,21× |
| PNG decode | 80.542 | 69.254 | 1,16× |

Sesi tenang sebelumnya (pin CPU 2, satu run best-of): parse pool
21.291, parse+tulis 26.943, tulis 5.617, parse teks 30.011, PNG
43.911 µs/op (kira-kira paritas PIL 43.991). Pool alok JSON dokumen
2 (arena teks lebih besar), pool keluaran 1, PNG 1 untuk putaran
berulang ukuran sama. Gerbang 5× gambar/JSON **belum lulus** dan
tidak diklaim.

## Fluida native SPH hash grid

20.000 partikel, pasangan tetangga 250.418:

- Sesi tenang pin CPU 2: 28.103 µs/langkah.
- Sesi A/B terbebani pin CPU 3: 44.621 µs/langkah.
- Pembanding naif jarak saja 2.000 partikel: 7.344–7.389 µs;
  taksiran skala kuadrat 20rb: ±734.400 µs. Rasio terhadap taksiran
  naif ±16–26×. Ini taksiran bawah naif, bukan benchmark naif penuh
  20rb, dilaporkan sebagai taksiran.

## Fluida/frame graph browser

Harness GPU palsu (bukan GPU nyata): dispatch compute 313 =
ceil(20000/64), 1 draw quad 6×20000 ke target post rgba16float.
Chrome headless VM backend CPU fallback: fluida sampel 1000/50000
1 draw, frame graph anggaran berat faktor 0,5 saat EMA 107,6 ms,
`#galat` kosong. FPS/GPU HP asli belum terukur.

## ARM64

`tes_cherry_fluida_fase10` ELF aarch64 65.913 B, FLU10_LULUS emulasi
Unicorn, cek 1678083858 sama persis x86_64.

## Final: median 3 run berturut (2026-12-31)

Sesudah perbaikan hang `br-cache` (sapuan linear, lihat
`docs/FASE10-FLUIDA-WS-GAME.md`), runner yang sama jalan 3x berturut
di Termux ARM64 asli via MCP, semua `UJI_FASE10_LULUS`:

| Fluida 20rb µs/langkah | Run 1 | Run 2 | Run 3 | Median |
| --- | ---: | ---: | ---: | ---: |
| Termux ARM64 asli | 23.097 | 23.382 | 23.174 | **23.174** |
| x86_64 sandbox | 21.022 | 20.588 | 20.567 | **20.588** |

Pasangan tetangga 250.418 dan cek benchmark 11230292426 sama di
semua run kedua arsitektur. Taksiran naif skala kuadrat median:
ARM64 1.030.200 µs (44,5x median grid), x86_64 731.500 µs (35,5x);
tetap taksiran bawah, bukan ukur naif penuh 20rb. Sebaran ARM64
23.097–23.382 (±0,6% dari median), tidak ada regresi/hang di 3 run.
Angka sesi tenang/A-B terbebani di atas dipertahankan sebagai riwayat
metode; angka final yang dikutip adalah median tabel ini.
