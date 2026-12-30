# Cherry fase 6 jalur B — optimasi benchmark

Salinan `vue-lang-cherry-fase6-b` dari fase 5. Sumber berubah hanya tiga
berkas native `.vu`: `cherry-fase0/b-wasm-situs/wasm-situs.vu`,
`stdlib/data/json_cepat.vu`, `stdlib/gambar/gambar_cepat.vu`, plus folder
benchmark ini (`bench_json.vu`, `bench_gambar.vu`, `bench_png_buka.vu`,
`uji_fase6b.vu`, laporan dan `hasil.csv`). Tidak push, tidak Zip.
Pembanding PIL/Node/Three hanya alat ukur di luar pohon; tidak ada sumber
bahasa lain masuk pohon. Perify dan Smart On-Demand tidak diubah:
batch hanya diterbitkan untuk adegan, modul skalar terpisah
`-tanpa-simd.wasm` tetap dipilih host lewat deteksi SIMD.

## Metode dan batas jujur

Host x86_64 bersama sangat berisik (load sampai 4 pada 4 inti, agen
paralel), angka absolut berubah besar antarwaktu. Bukti sah adalah A/B
fase 5 vs fase 6 sesi sama: berkas sumber ditukar selang-seling urutan
dibalik, dipin satu CPU (`taskset -c 2`), median 5 putaran dari
terbaik-internal tiap program bench (batch: median 9 putaran Node,
terbaik dari 5 pengulangan per putaran). Fixture PNG dibuat ulang persis
2.512.160 byte dengan sha256 sama seperti fixture fase 5; fixture JSON
dibuat ulang pola sama persis ukuran 2.344.581 byte, 20.000 objek,
260.001 simpul (isi persisnya tidak sama dengan fixture fase 5 yang
hilang, jadi rasio A/B sah, absolut antar sesi tidak). Fixture bench
berada di `sementara/f6b/fixture/` saat pengukuran dan dibuat alat
eksternal: PNG RGBA 1024x1024 gradien butir hash sama rumus
`isi_gambar` di `bench_gambar.vu` disimpan PIL bawaan; JSON larik
20.000 objek kunci a sampai l pola fase 5. Kesetaraan kerja tidak
persis: batch CPU update/host bukan raster GPU penuh; tape JSON
nol-salin vs objek JS Node; resize titik Vue vs kernel PIL; PNG stored
Vue vs PNG PIL.

## Optimasi

Batch Cherry SIMD: koreksi modulo `min_u` (opcode 183,
`min(y, y-6283)`) mengganti ge+and+kurang; gelung 32 instance delapan
va (slot 25-28, langkah 4384 slot 29) sebelum gelung 16/8/sisa;
duplikasi tabel w 32 entri. Skalar tanpa SIMD: tabel w kontigu sama
jalur SIMD (tanpa r29), koreksi `select` tanpa cabang, a137 basis
independen per instance dalam blok 8 sehingga rantai koreksi tidak
serial. Bangun tabel sudut: w pointer, koreksi batas `select`.
Hasil sudut persis sama (cek jumlah f32 identik semua rentang uji
termasuk tepi 0, 1, 99+33, 99990+10, 50000+50000).

JSON: topeng SWAR gabungan
`((x1-ones)|(x2-ones)|(w-0x2020..)) & high` (8 operasi vs 18;
bendera pertama terbukti brute-force 2,5 juta kata selalu byte khusus
sejati: kutip, garis miring, kontrol, atau byte tinggi), konstanta
SWAR literal; saudara simpul ditulis saat daun dibuat atau wadah
ditutup (induk hanya menambal anak terakhir, tanpa tambal saudara per
anggota); dispatch daun objek rantai else-if; penulis anggota dan
nilai sampai 24 byte tiga muatan u64. Dicoba dan dicabut karena lebih
lambat terukur: penulis koma ikut salin + gelung hitung (tulis
0,92 kali), jadi tidak dipakai.

Gambar: Paeth pa/pb/pc berbias tanpa kurang bias per nilai mutlak dan
pred xor (terbukti brute-force lane); tabel literal Huffman 9 bit
(slow-path 0,41% simbol pada fixture vs 0,13% pada 10 bit, bangun
tabel separuh); ekstraksi Adler grup 128 byte jumlah mendatar +
konvolusi kali bobot jalur (terbukti acak dalam batas jalur). Dicoba
dan dicabut karena lebih lambat/netral terukur: resize gelung 2 dan 1
piksel, CRC slicing-8 dua langkah, blur tegak blok kolom 4
(0,95 kali). Resize, blur, dan encode karena itu praktis sama dengan
fase 5 dalam derau tata letak kode; tidak diklaim lebih cepat.

## Hasil (median A/B sesi sama, lihat hasil.csv)

Batch SIMD 5k/20k/100k: 0,00297/0,01091/0,05345 ms menjadi
0,00187/0,00656/0,03130 ms (1,59/1,66/1,71 kali fase 5). Skalar:
0,01198/0,04624/0,23387 menjadi 0,00813/0,03172/0,15729 ms
(1,47/1,46/1,49 kali). Terhadap Three CPU tersirat laporan fase 4
(0,585/2,465/12,404 ms, tidak diukur ulang): SIMD sekitar
313/376/396 kali, skalar sekitar 72/78/79 kali. Gerbang Cherry 10
kali lulus jauh untuk CPU update, termasuk browser non-SIMD.

JSON us: parse 24165 menjadi 22859 (1,06 kali), parse+tulis 32433
menjadi 31825 (1,02 kali), tulis saja 8327 menjadi 8496 (0,98 kali,
dalam derau tata letak), parse teks 33200 menjadi 32548 (1,02 kali).
Terhadap Node sesi sama (parse 23897, parse+stringify 40755,
stringify 16190 us): parse 1,05 kali, parse+tulis 1,28 kali, tulis
1,91 kali. Gerbang 5 kali JSON BELUM lulus.

Gambar us: resize 512 4322 menjadi 4342 (1,00 kali), resize 640
11413 menjadi 11393 (1,00 kali), blur r8 28563 menjadi 27944
(1,02 kali, kode blur tidak berubah, derau tata letak), blur r32
28884 menjadi 28929 (1,00 kali), sandi PNG stored 19139 menjadi
19086 (1,00 kali), buka PNG 72074 menjadi 72604 (0,99 kali).
Terhadap PIL sesi sama: resize 512 4,48 kali (19450 us), resize 640
1,98 kali (22545), blur r8 1,29 kali (36180), blur r32 1,25 kali
(36264), sandi stored 3,40 kali (64821; berkas stored 4.195.716 byte
vs PIL stored 4.196.804, terhadap PIL bawaan 711994 us tidak setara
karena berkas PIL bawaan 2.512.160 byte terkompresi), buka PNG 0,70
kali (50788, Vue masih kalah PIL). Gerbang 5 kali gambar BELUM lulus
dan tidak diklaim lulus.

## Kebenaran

Lulus semua (gagal 0): `uji_fase6b` (rantai saudara JSON bersarang,
wadah kosong, daun akar, tulis persis), `uji_json_cepat`,
`uji_gambar_cepat`, `uji_kebenaran_fase1` (unfilter filter 0-4
persis, kabur/resize beda maks 1 tingkat, PNG putaran persis, CRC32
baku, buka PNG PIL 1024 persis), `tes_modul_json`,
`tes_cherry_render3d`, `tes_cherry_ecs_aset2d`,
`tes_cherry_impor_model`, `tes_cherry_tier_efek`, `tes_cherry_sinar`,
`tes_cherry_fase4b`. Cek jumlah piksel/simpul/byte keluaran identik
fase 5 dan fase 6 di semua putaran A/B. WASM contoh game3d_web:
SIMD 5354 byte, skalar 4611 byte, ekspor batch sama, hasil sudut
persis sama.

Belum teruji: browser hidup WebGPU/WebGL2, mesin non-SIMD asli,
Termux/Android asli Gagahs, raster GPU penuh. Itu batas uji sesi ini.

## Cara uji

```sh
bin/br-x86_64 jalankan benchmark/cherry-fase6b/uji_fase6b.vu
bin/br-x86_64 jalankan benchmark/cherry-fase6b/bench_json.vu
bin/br-x86_64 jalankan benchmark/cherry-fase6b/bench_gambar.vu
bin/br-x86_64 jalankan benchmark/cherry-fase6b/bench_png_buka.vu
bin/br-x86_64 jalankan cherry-fase0/b-wasm-situs/wasm-situs.vu \
  contoh/game3d_web/utama.vu hasil.wasm hasil.html
```

Bench JSON/PNG memerlukan fixture eksternal di
`sementara/f6b/fixture/` seperti dijelaskan di atas.
