# Cherry fase 5 bagian C — optimasi benchmark

Baseline salinan `vue-lang-cherry-fase4`. Berkas sumber berubah hanya tiga:
`cherry-fase0/b-wasm-situs/wasm-situs.vu`, `stdlib/data/json_cepat.vu`,
`stdlib/gambar/gambar_cepat.vu`, plus folder benchmark ini. Tepat satu
`install.sh`, tidak ada sumber bahasa lain masuk pohon (pembanding PIL/Node
hanya alat ukur di luar pohon), `.md` lama dipertahankan. Tidak push, tidak Zip.

## Metode dan batas jujur

Host sesi ini ter-throttle (Xeon 1,40 GHz, beban agen paralel), sehingga angka
absolut gambar/JSON jauh lebih lambat daripada laporan fase 4 dan TIDAK
sebanding antar sesi. Bukti yang sah adalah A/B fase 4 vs fase 5 pada sesi dan
fixture yang sama: ELF benchmark dibangun sekali per pohon, dijalankan
selang-seling urutan dibalik, dipin satu CPU, median 5–7 putaran dari
terbaik-internal tiap program. Pembanding PIL/Node diukur sesi yang sama.
Three.js tidak diukur ulang; rasio Three memakai angka tersirat laporan
fase 4 dan ditandai sebagai itu.

Fixture PNG dibuat ulang persis 2.512.160 byte. Fixture JSON asli hilang di
tengah sesi (folder /tmp terhapus proses lain) dan dibuat ulang dengan pola
sama: 20.000 objek, 260.001 simpul, 2.344.581 byte (+0,03% dari asli
2.343.781). Rasio A/B antarversi tetap sah; perbandingan absolut ke laporan
fase 4 tidak.

Kesetaraan kerja tidak persis: batch adalah CPU update/host, bukan raster
GPU/submit/vsync penuh; tape JSON nol-salin vs objek JS Node; resize titik
Vue vs kernel PIL; PNG stored Vue vs PNG PIL.

## Optimasi

Batch WASM SIMD: tabel kontigu `w[j]=s[(29j) mod 100]` diduplikasi 16 entri
lewat batas, satu v128.load mengganti gather skalar empat lane; konstanta
splat diangkat sekali per panggilan; gelung 16 + sisa 8 + ekor skalar.
Fallback non-SIMD (batas fase 4): badan batch skalar buka-gulung 8 tanpa
instruksi SIMD dalam modul terpisah `nama-tanpa-simd.wasm` (modul SIMD gagal
validasi utuh di mesin non-SIMD, jadi ekspor skalar dalam modul yang sama
tidak cukup), host HTML mendeteksi `SIMD_OK` via WebAssembly.validate dan
memilih berkas, plus CLI `--tanpa-simd` untuk keluaran skalar langsung.
Kebenaran sudut vs rumus untuk 12 rentang termasuk tepi: beda maksimum
5,3e-7 rad, sama batas fase 4, SIMD dan skalar.

JSON: kunci satu karakter satu muatan u32; dispatch daun string/angka/bool/
null; pecahan/eksponen dan pindai string SWAR sebaris di daun objek; digit
buka-gulung; inisialisasi field simpul redundan dihapus (induk menambal
saudara/anak); penunjuk anak berjalan; penulis menyalin anggota kontigu
`"kunci":nilai` ≤16 byte satu/dua muatan u64.

Gambar: balik bit Huffman SWAR sebaris; inflate literal kemas 8 satu
simpanan u64; cek isi-ulang bitbuf jalur match dikurangi; Paeth buka-gulung
4; Sub unfilter tambah-byte SWAR; blur mendatar pra-ekspansi baris ke buffer
kerja (satu ekspansi per piksel, bukan dua). Percobaan yang diukur lebih
lambat lalu dicabut: blur buka-gulung 8, encode CRC 32 byte, resize muatan
pasangan, resize setengah buka-gulung 4, koma penulis JSON dilipat — alokasi
register compiler membuat unroll besar tumpah. Encode dan resize karena itu
praktis sama dengan fase 4 (selisih ≤1,4% dalam derau tata letak kode).

## Hasil (lihat hasil.csv)

Batch SIMD p50 sesi ini 0,00529/0,01874/0,09087 ms untuk 5k/20k/100k:
3,0–3,4× fase 4 sesi yang sama, dan tetap lebih cepat dari angka absolut
laporan fase 4 (0,0065/0,0246/0,1216) meski host ter-throttle. Terhadap
Three laporan fase 4 kira-kira 111×/132×/137× CPU update — gerbang Cherry
10× lulus jauh. Fallback skalar 0,020/0,086/0,427 ms, kira-kira 29× Three
lama, jadi browser non-SIMD pun melewati gerbang 10× untuk CPU update.

JSON median A/B: parse 1,17×, parse+tulis 1,12×, tulis 1,05×, parse teks
1,12× lebih cepat dari fase 4. Terhadap Node sesi ini: parse 0,84×,
parse+tulis 1,11×, tulis 2,18×.

Gambar median A/B: blur r8/r32 1,05×, decode sekitar 1,02×, resize 640
1,00×, encode dan resize 512 0,99× (dalam derau). Terhadap PIL sesi ini:
decode 0,46×, blur 0,73×, encode stored 3,13×, resize 640 1,72×,
resize 512 2,93×.

Gerbang 5× gambar/JSON BELUM lulus dan tidak diklaim lulus. Resize 512 yang
di laporan fase 4 tercatat 6,03× hanya 2,93× terhadap PIL sesi ini karena
host ter-throttle memukul jalur Vue lebih keras daripada PIL; itu perbedaan
kondisi ukur, bukan regresi kode (kode resize 512 tidak berubah).

## Kebenaran

Lulus semua (gagal 0): uji_kebenaran_fase1, uji_gambar_cepat, uji_json_cepat,
tes_cherry_impor_model, tes_cherry_ecs_aset2d, tes_cherry_render3d.
Cek jumlah piksel/simpul/byte keluaran identik fase 4 dan fase 5 di semua
putaran A/B. `--tanpa-simd` menghasilkan modul skalar valid 4.696 byte.

Belum teruji: browser hidup WebGPU/WebGL2, browser/mesin non-SIMD asli,
Termux/Android asli Gagahs, raster GPU penuh. Itu batas uji sesi ini.
