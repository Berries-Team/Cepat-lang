# Benchmark Cherry Fase 8 vs Fase 7 — A/B Sesi Sama

Tanggal uji: 31 Desember 2026. Host x86_64 bersama (AMD EPYC, pin CPU 2 untuk ukur waktu). Pohon fase7 `vue-lang-cherry-fase7`, fase8 `vue-lang-fase8`. CSV gabungan: `Cherry-Fase8-Benchmark.csv` (37 baris uji).

## Kesimpulan jujur

Fase 8 **tidak mempercepat batch, JSON, atau gambar** — dan memang tidak mengubah kodenya. Diff fase7→fase8 hanya host GPU (`wasm-situs.vu`), compiler ARM64 (`elf-arm64.vu`), situs, dan periksa-web. Nilai fase 8 ada di **GPU tidak lagi terkunci CPU** dan **HD tier naik**, terbukti di harness, belum terbukti di GPU HP asli.

## Batch WASM (median 9 putaran, Node, A/B selang-seling, ms/panggilan)

| uji | fase7 | fase8 | rasio f7/f8 |
|---|---:|---:|---:|
| batch_simd_5000 | 0,00180 | 0,00182 | 0,988 |
| batch_simd_20000 | 0,00635 | 0,00632 | 1,005 |
| batch_simd_100000 | 0,03013 | 0,03014 | 1,000 |
| batch_skalar_5000 | 0,00709 | 0,00707 | 1,002 |
| batch_skalar_20000 | 0,02745 | 0,02761 | 0,994 |
| batch_skalar_100000 | 0,13529 | 0,13547 | 0,999 |

Paritas dalam derau ±0,6% (kontrol skalar byte-identik memberi rasio 0,994–1,002). Keluaran bit-identik. CPU update saja, bukan bingkai GPU. Batch 100k tetap ~0,030 ms, sekelas fase7 (0,03026 ms) — gerbang 10× vs Three CPU lama tetap lulus, tanpa klaim percepatan baru. WASM tersimpan fase7 5.745 B vs fase8 6.547 B; hasil generate ulang kedua pohon identik 6.547 B, jadi tambahan ada di host/modul lain, bukan kernel batch.

## JSON + gambar native (median 7 putaran, µs/op)

| uji | fase7 | fase8 | rasio f7/f8 | pembanding sesi ini | vs pembanding |
|---|---:|---:|---:|---:|---:|
| json_parse | 21653 | 21212 | 1,021 | Node 24880 | 1,17× |
| json_parse_tulis | 29350 | 29436 | 0,997 | Node 43713 | 1,49× |
| json_tulis | 6655 | 6587 | 1,010 | Node 18727 | 2,84× |
| resize_512 | 2744 | 2706 | 1,014 | PIL 19550 | 7,23× |
| resize_640 | 11585 | 11297 | 1,025 | PIL 27401 | 2,43× |
| blur_r8 | 23753 | 24477 | 0,970 | PIL 45237 | 1,85× |
| blur_r32 | 26277 | 26322 | 0,998 | PIL 44728 | 1,70× |
| png_encode_stored | 16057 | 15257 | 1,052 | PIL 83104 | 5,45× |
| png_decode | 70407 | 69751 | 1,009 | PIL 66481 | 0,95× |

ELF bench kedua pohon identik byte-per-byte (stdlib JSON/gambar dan compiler x86_64 sama persis), jadi semua selisih adalah derau host berisik. Rasio vs pembanding sesi ini ikut terpengaruh host berisik — **jangan dikutip sebagai bukti gerbang 5×**. PNG decode tetap kalah PIL. Kesetaraan kerja tidak persis (tape nol-salin vs objek JS, kernel titik vs bilinear, stored vs stored).

## GPU host (harness kanvas palsu semantik kunci-konteks)

- Adapter lambat: fase7 mengunci kanvas utama `2d` selama probe → backend akhir **cpu**. Fase8 menahan gambar (`menunggu`, 0 bingkai) → **webgpu**; adapter kosong → **webgl2**.
- `requestAdapter`: fase7 1× (high-performance saja), fase8 3× berjenjang. High-performance kosong tapi bawaan ada: fase7 webgl2, fase8 webgpu.
- Kanvas diprakunci 2D: fase7 tetap cpu, fase8 pulih 1× ganti kanvas segar → webgpu/webgl2.
- Probe sekali pakai + `window.__diagnostikGpu` hanya ada di fase8.
- HD tier profil sama (8 inti, DPR 3, 412×915): fase7 kuat 1080×608, fase8 ultra 2376×1337 (piksel 4,84×). Catatan: fallback CPU fase8 pada profil ini tetap ultra — beban CPU bisa berat bila GPU benar-benar tidak ada.
- Ukuran host: index.html 81.657 → 89.015 B (+9,01%); wasm identik.
- Server native kedua pohon: `GET /` 200, `GET /utama.wasm` 200 `application/wasm`.

## Batas jujur

- Chrome headless terhalang kebijakan startup (`Hatch WebGL domain policy is required`, exit 13) — backend tampil, console error, dan FPS browser tidak terukur di sesi ini.
- Harness GPU memakai device palsu: logika probe/fallback/pemulihan terbukti, kompilasi shader dan kinerja GPU asli belum. GPU HP/Termux ARM64 asli Gagahs belum teruji fase 8.
- Angka absolut hanya sah sesi/host ini; yang sah dibandingkan adalah rasio A/B sesi sama.
