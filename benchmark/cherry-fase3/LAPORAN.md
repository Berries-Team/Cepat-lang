# Cherry Fase 3 — Benchmark + Optimasi Ulang

Salinan `vue-lang-cherry-fase3-bench` dari `vue-lang-cherry-fase2`.
Implementasi native `.vu` semua; Three.js r188, Node, PIL, dan klien
HTTP hanya alat ukur eksternal di `/tmp` (bukan sumber, bukan paket).
Tidak push, tidak package. Angka rinci di `hasil.csv` folder ini.
Host x86_64 bersama berderau besar antarwaktu: gambar/JSON median
3 run A/B selang-seling fase2 vs fase3 (tiap run terbaik dari
5 putaran internal), Cherry p50 median 3 putaran, situs median 3 run.
Fixture dibuat ulang alat ukur eksternal: gambar RGBA 1024x1024
gradien butir hash sama persis (PNG PIL bawaan 2.512.160 B, sama
dengan fase 1/2), JSON 2.343.781 B larik 20.000 objek 260.001
simpul (fase 2: 2.337.781 B, beda 0,26%).

## Optimasi native `.vu`

- Cherry `cherry-fase0/b-wasm-situs/wasm-situs.vu`: gelung batch
  buka gulung 8 instance, simpan sudut geser byte dari ptr, ptr
  maju 32 B sekali, sisa <8 gelung skalar. Koreksi modular
  branchless kali ditoba dan ditolak (2x lebih lambat di WASM).
- JSON `stdlib/data/json_cepat.vu`: pindai teks/kunci polos SWAR
  8 byte sekali (`jc_pindai_polos`, topeng gabungan kutip/garis
  miring/kontrol/byte tinggi, bendera pertama tidak melewati byte
  khusus pertama, escape/UTF-8 jatuh ke `jc_pindai_teks` penuh),
  jalur pendek kunci/teks 1 char, cek akhir anggota objek/larik
  satu muatan byte, guard `jc_salin_irisan` panjang <8 (sebelumnya
  tumpang tindih u64 menulis sebelum posisi untuk irisan pendek).
  Kapasitas tape n/8 dan salin anggota kontigu ditoba dan ditolak
  A/B (tidak lebih cepat).
- Gambar `stdlib/gambar/gambar_cepat.vu`: tabel Huffman literal
  inflate 9 -> 10 bit (tata letak kerja digeser, tetap 16 KiB),
  IDAT tunggal dibaca langsung dari sumber berbantalan tanpa
  salin, arena kerja PNG 64 KiB -> 16 KiB, kabur mendatar segmen
  tengah buka gulung 4. Kemas literal inflate 2/4, unfilter Sub
  unroll 4, dan resize setengah unroll 2 ditoba dan ditolak A/B.
- Situs `stdlib/web/http.vu` + `stdlib/situs/situs.vu`:
  `http_framing_aman_hdr` memakai akhir header yang sudah
  diketahui (tidak dipindai ulang), keep-alive maks 8 -> 16
  request/koneksi.

## Hasil (median sesi ini, fase2 diukur ulang berdampingan)

| Uji | Fase 2 | Fase 3 | Pembanding | Rasio pembanding | vs Fase 2 |
|---|---:|---:|---:|---:|---:|
| Cherry batch 5k p50 | 0,0103 ms | 0,0086 | Three 0,5874 | 68x | 1,20x |
| Cherry batch 20k p50 | 0,0389 | 0,0311 | Three 2,4935 | 80x | 1,25x |
| Cherry batch 100k p50 | 0,205 | 0,152 | Three 12,4907 | 82x | 1,35x |
| PNG decode 1024 | 56,3 ms | 55,3 | PIL 52,6 | 0,95x | 1,02x |
| Blur r8 / r32 | 19,7 / 20,3 | 19,4 / 19,7 | PIL 32,6 / 32,5 | 1,68x / 1,65x | 1,02-1,03x |
| PNG encode stored | 13,0 | 13,3 | PIL stored 62,3 | 4,67x | 0,98x derau |
| Resize 640 / 512 | 8,79 / 2,80 | 8,78 / 2,77 | PIL 16,2 / 16,4 | 1,85x / 5,93x | ~1,00x derau |
| JSON parse | 21,7 | 20,6 | Node 15,1 | 0,73x | 1,05x |
| JSON parse+tulis | 27,3 | 26,9 | Node 28,1 | 1,04x | 1,01x |
| JSON tulis | 5,88 | 5,94 | Node 11,8 | 1,99x | 0,99x derau |
| Situs c50 keep-alive | 14.581 req/s | 14.893 | — | — | 1,02x, p99 25,3 -> 45,3 ms |

Gerbang Cherry CPU/host 10x lulus jauh (68-82x, bukan waktu
bingkai total: rasterisasi GPU/submit/vsync tidak terukur di
Node). Target 5x gambar/JSON jujur belum lulus kecuali resize
512 (5,93x) dan encode stored mendekati (4,67x, berkas tersimpan
4.195.716 B jauh lebih besar dari PNG bawaan PIL 2.512.160 B);
decode masih kalah PIL tipis, JSON parse kalah Node, blur/resize
640/tulis menang pembanding 1,65-1,99x bukan 5x. Kesetaraan
kerja tidak persis: tape JSON nol-salin lawan objek JS, kernel
resize titik lawan segitiga PIL, PNG stored lawan deflate.
Encode/resize 640/tulis median fase 3 dalam derau host (kode
jalur itu tidak diubah selain guard salin), jadi tidak diklaim
lebih cepat. Situs throughput naik tipis tetapi p99 naik karena
keep-alive 16 menahan koneksi lebih lama di server sekuensial
satu utas; itu tukar tambah keadilan antrean, dicatat apa adanya.

## Verifikasi

- `uji_kebenaran_fase1`, `uji_gambar_cepat`, `uji_json_cepat`:
  gagal 0. `tes_situs_keepalive`: ok. `tes_cherry_impor_model`:
  lolos semua. Cherry WASM sudut maks beda 5,3e-7 rad dari rumus.
- `tes_net_parser_ketat` gagal kompilasi `i1` tidak dikenal,
  identik di fase 2: pra-ada, bukan regresi fase 3.
- Tepat satu `install.sh`, pembanding hanya di `/tmp`, tidak ada
  sumber bahasa lain masuk pohon.
- Belum teruji: browser hidup WebGPU/WebGL2, Termux/Android asli,
  jaringan non-loopback, GPU raster 100k kubus.
