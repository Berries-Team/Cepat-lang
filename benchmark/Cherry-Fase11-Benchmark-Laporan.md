# Benchmark Cherry fase 11 vs fase 10 (2026-12-31, sandbox x86_64)

Metode: A/B sesi sama selang-seling (urutan dibalik tiap putaran),
pin satu CPU (`taskset -c 2`), median. ELF benchmark diambil dari
`sementara/v5_keluaran.elf` sesudah `br-x86_64 jalankan` di pohon
masing-masing (fase 10 `~/workspace/vue-lang-fase10`, fase 11
`~/workspace/vue-lang-fase11`), jadi kompilasi tidak ikut terukur.
`br-x86_64` kedua pohon identik (md5 `f566455b…`), compiler
`vue-elf64-x86_64` berbeda (fase 10 `107e0e57…`, fase 11
`d6a22c5b…`). Harness yang dipakai yang sudah ada di pohon:
`benchmark/fib.vu`, `benchmark/gambar-json/sesudah_json.vu`,
`benchmark/gambar-json/uji_png_buka.vu` — jalur non-pool, jadi
angka JSON/PNG di sini **tidak** sebanding langsung dengan angka
pool fase 10 di laporan fase 10.

Fixture dibuat ulang deterministik di `/tmp/gj` karena fixture lama
tidak ada di sandbox: JSON 2.796.053 B, 20.000 objek, 220.001
simpul (sha256 `17b423ae…`; fixture fase 10 dulu 2.604.731 B, jadi
angka absolut antar-sesi tidak sebanding, rasio A/B sesi sama yang
dipakai); PNG PIL 1024×1024 RGBA 2.512.160 B (sha256 `dbf5c344…`,
pola gradien+hash yang sama dengan harness gambar). Keluaran JSON
identik 2.796.053 B cek byte 233 dan PNG cek 667011 di kedua fase.

## Hasil (median µs/op)

| Operasi | Fase 10 | Fase 11 | Rasio | Pembanding | Fase 11 vs pembanding |
| --- | ---: | ---: | ---: | ---: | ---: |
| fib35 | 83.812 | 75.419 | 1,111× | — | — |
| JSON parse mem | 18.701 | 17.384 | 1,076× | Node parse 18.475 | 1,06× |
| JSON parse+tulis | 23.931 | 22.619 | 1,058× | Node parse+stringify 33.976 | 1,50× |
| JSON tulis saja | 5.088 | 5.171 | 0,984× | Node stringify 13.208 | 2,55× |
| JSON parse teks | 26.157 | 24.515 | 1,067× | — | — |
| PNG decode | 49.638 | 48.949 | 1,014× | PIL decode 52.493 | 1,07× |

fib35: median 7 putaran, tiap sampel 10 run, hasil 9227465 kedua
fase. JSON/PNG: median 5 putaran A/B; harness internal best-of-5.
Pembanding Node v24.22.1 dan PIL 10.2.0 diukur sesi sama pin CPU 2,
median 3 run best-of. Catatan kesetaraan: penulis JSON Vue
mempertahankan leksem persis (keluaran 2.796.053 B) sedangkan Node
menormalkan (2.791.639 B); PNG PIL termasuk `tobytes()`.

Jujur: JSON tulis saja fase 11 sedikit **lebih lambat** dari fase 10
(5.171 vs 5.088 µs, −1,6%). Sisanya membaik 1,4–11,1%.
**Gerbang 5× gambar/JSON belum lulus**: terbaik tulis saja 2,55×
Node, parse 1,06× Node, PNG decode 1,07× PIL. Tidak diklaim lulus.

## Uji fase 11 (pohon fase 11, `br-x86_64 jalankan`)

| Uji | Hasil |
| --- | --- |
| `uji/tes_cherry_audio_fase11.vu` | **LULUS** exit 0, 60 `[lulus]`, 0 `[GAGAL]`, `AUD11_LULUS` |
| `uji/tes_cherry_glb_instance_pbr_fase11.vu` | **LULUS** exit 0, 44 `[lulus]`, 0 `[GAGAL]`, `GLB11_LULUS`, cek_batch 816526515 |
| `uji/tes_fase11_slice_a.vu` | **GAGAL** exit 1, ditolak Perify sebelum jalan: "potensi bocor memori alokasi belum dibebaskan atau dialihkan kepemilikannya" |
| `contoh/game_lengkap_cherry/periksa-web.vu hasil-web` | **LULUS** exit 0, 65 `[lulus]`, 0 `[GAGAL]`, `PERIKSA_WEB_LULUS hasil-web` (index.html 153.938 B, utama.wasm 10.367 B, utama-tanpa-simd.wasm 9.368 B) |

Jadi uji fase 11 belum hijau penuh: slice A tidak bisa jalan sama
sekali karena penolakan Perify di atas (sumber tidak diubah sesuai
tugas). Belum teruji: Termux/HP ARM64 asli, browser/GPU nyata.
Tidak ada push.
