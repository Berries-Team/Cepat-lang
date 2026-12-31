# Benchmark pematangan bahasa lawan fase 11

## Intrinsic bulk dari_mem dan WAV (sesi lanjutan 2026-12-31)

Compiler kedua arsitektur kini punya `teks::dari_mem(ptr, panjang)`
salin bulk byte memori mentah menjadi teks baru, fail-closed teks
kosong bila panjang nol atau negatif, panjang di atas 268435456,
ptr tidak kanonis atau di bawah 4096, atau ptr tambah panjang
meluap; ARM64 juga menolak bila sisa arena teks tidak cukup
sebelum menyentuh sumber. `aud_wav_teks` mengencode seluruh WAV
ke satu buffer `mem` lalu satu konversi bulk, tanpa konkatenasi
per byte atau per sampel, buffer dibebaskan sesudah salinan jadi.

A/B sesi sama sandbox x86_64 pin CPU 2, tujuh putaran selang-seling
urutan dibalik, median nilai harness `benchmark/mateng/bench_audio.vu`
terbaik putaran internal, ELF harness digabung manual dan dikompilasi
compiler pohon masing-masing seperti metode final di bawah:

| Operasi | Baru | Fase 11 | Rasio |
|---|---:|---:|---:|
| WAV teks stereo 48 kHz 1 detik | 556 | 14566 | 26,2x |

Lawan mateng sebelum intrinsic ini pada sesi yang sama median
564 lawan 6826 mikrodetik (12,1x). Keluaran identik 192.044 byte
cek 80904548, dan hash SHA-256 WAV identik lawan fase 11 untuk
stereo, stereo sebagian, gain 2000, gain 333, mono, mono ganjil,
satu frame, dan hening. Gerbang 5x area WAV lawan fase 11 lulus
pada pengukuran ini; area lain pada tabel final di bawah belum
berubah dan gerbang keseluruhan tetap belum lulus.

Bukti lain sesi ini: regresi baru
`uji/compiler/tes_teks_dari_mem_bulk.vu` hijau, uji audio fase 11
60 lulus dan `AUD11_LULUS`, Perify v4 lolos berkas yang diubah
(audio dan regresi bersih, compiler hanya saran komentar lama),
self-host fixed-point stage2 sama stage3 di x86_64 dan ARM64.
ARM64 dijalankan lewat emulasi unicorn di sandbox, bukan Termux
atau HP asli, jadi kecepatan dan perilaku di perangkat asli
belum terbukti dari sesi ini. Tidak ada push.

## Final sesi sama 2026-12-31 (seluruh pohon mateng)

Pengukuran ulang kunci A/B melawan `~/workspace/vue-lang-fase11`
di sandbox x86_64, dipin CPU 2, tujuh putaran selang-seling
urutan dibalik, median mikrodetik per operasi, nilai harness
terbaik putaran internal (fib35: waktu 10 run dibagi 10).
Berbeda dari slice C di bawah, compiler kedua varian kini
berbeda (`vue-elf64-x86_64` mateng md5 `a50ac2f6…`, fase 11
`d6a22c5b…`; `br-x86_64` mateng `1077f0a5…`, fase 11
`f566455b…`), jadi angka ini mengukur compiler dan stdlib
pohon masing-masing. ELF harness digabung manual (header
`masukan <…>`, stdlib pohon varian, badan harness
`benchmark/mateng/bench_*.vu`) lalu dikompilasi langsung
dengan compiler pohon varian, karena `br jalankan` mateng
menolak harness JSON, PNG, dan audio pada Perify graf modul
(stdlib sendiri ditandai potensi bocor, dua `mem::baca_u64`
satu baris, dan celah double-free); penolakan itu dicatat
sebagai batas di `docs/MATENG-BAHASA.md`, bukan dilewati
diam-diam. Fixture lama `/tmp/gj` sudah tidak ada dan dibuat
ulang: PNG persis sama (2.512.160 byte, sha256 `dbf5c344…`),
JSON setara 2.850.209 byte 220.001 simpul (sha256
`5ee6d90f…`, bukan fixture slice C 2.851.273 byte), GLB
401.152 byte (sha256 `12b8ebc1…`, cek batch 838126259,
bukan 912569729 sesi slice C). Host dipakai bersama
pekerjaan lain, jadi hanya rasio sesi sama yang dipakai.
Ringkasan: `Mateng-Benchmark-Final.csv`.

| Operasi | Mateng | Fase 11 | Rasio |
|---|---:|---:|---:|
| fib35 | 83683 | 83988 | 1,004x |
| JSON urai mem | 19600 | 19436 | 0,992x |
| JSON urai+tulis | 24273 | 24470 | 1,008x |
| JSON tulis saja | 5306 | 5370 | 1,012x |
| JSON urai teks | 27104 | 26234 | 0,968x |
| JSON urai pool | 17490 | 16759 | 0,958x |
| JSON tulis pool | 3866 | 3862 | 0,999x |
| PNG buka | 50187 | 48936 | 0,975x |
| PNG buka pool | 47594 | 46449 | 0,976x |
| resize 512 | 2966 | 2687 | 0,906x |
| resize 640 | 8734 | 8780 | 1,005x |
| fluida langkah 20 ribu partikel | 20318 | 21298 | 1,048x |
| batch GLB kemas 10 ribu instance | 307181 | 342526 | 1,115x |
| WAV teks stereo 48 kHz 1 detik | 7658 | 14818 | 1,935x |

Keluaran semua operasi persis sama antarvarian: fib 9227465,
simpul JSON 220001 keluar 2.850.209 byte cek 169, cek PNG
667011, resize 167675 dan 260454, pasangan fluida 250418 cek
11230292426, batch 640.048 byte cek 838126259, WAV 192.044
byte cek 80904548.

Pembanding sesi sama sesudah A/B, lima putaran terbaik
internal, median: Node v24.22.1 `JSON.parse` 21327,9 µs,
`stringify` 16657,0 µs, parse+stringify 35875,6 µs (keluar
2.842.209 byte, menormalkan leksem); PIL 10.2.0 decode
+`tobytes()` 62568,4 µs, resize 512 bilinear 14306,3 µs,
resize 640 bilinear 21309,1 µs. Lawan mateng: JSON tulis
pool 4,31x Node, tulis saja 3,14x, urai+tulis 1,48x, urai
pool 1,22x, urai mem 1,09x; PNG buka pool 1,31x PIL, buka
1,25x; resize 512 4,82x dan 640 2,44x PIL tetapi kernel
tidak setara penuh (PIL segitiga berskala, Vue titik sampel).
Gerbang 5x gambar dan JSON **belum lulus** dan tidak diklaim.

### Gerbang pematangan bahasa per area

Aturan gerbang: area fokus minimal 5x lebih cepat dari fase
sebelumnya pada A/B sesi sama, area lain minimal paritas,
uji sandbox x86_64 dan Termux ARM64 asli via MCP hijau,
baru push dan naik fase. Hasil sesi ini:

| Area fokus | Bukti sesi ini | Gerbang |
|---|---|---|
| WAV/audio | 1,935x fase 11 | belum 5x |
| batch GLB | 1,115x fase 11 | belum 5x |
| fluida | 1,048x fase 11 | belum 5x |
| fib/compiler | 1,004x fase 11 | belum 5x |
| audit Perify mandiri akar | mateng median 0,171 dtk rc 0 skor 100 lawan fase 11 0,283 dtk rc 1 enam temuan, rasio 1,65x, median 3 putaran salinan pohon | belum 5x; hasil audit tidak setara |
| bangun akar `br bangun` | mateng rc 0 pada 94,536 dan 74,484 dtk; fase 11 rc 1 pada 8,868 dan 8,657 dtk karena `hasil/libvue_*.so` belum tersedia | keberhasilan baru, rasio kecepatan tidak bisa dinilai, belum 5x |
| JSON/PNG/resize | 0,906x sampai 1,012x fase 11; resize 512 dan JSON urai pool di bawah paritas | belum 5x, paritas belum penuh |
| Termux ARM64 asli via MCP | tidak diuji pada sesi benchmark ini | belum hijau dari sesi ini |

Klaim audit 13,0 menjadi 1,6 detik (8x) tidak terreproduksi
pada audit mandiri sesi ini (0,283 menjadi 0,171 detik,
1,65x), jadi tidak dipakai meluluskan gerbang. Kesimpulan
jujur: **gerbang 5x pematangan bahasa belum lulus di area
mana pun yang terukur sesi ini; jangan push dan jangan naik
fase, optimasi dan perbaikan lanjut di fase yang sama.**

## Slice C stdlib (sesi sebelumnya, compiler sama)

Sesi ukur 2026-12-31 di sandbox x86_64. Compiler kedua varian
sama persis dengan fase 11, harness di `benchmark/mateng/`
dijalankan selang-seling urutan dibalik tujuh putaran dipin satu
CPU, nilai harness terbaik putaran internal, angka di bawah
median tujuh putaran dalam mikrodetik per operasi. Host dipakai
bersama pekerjaan lain (load rata-rata sekitar 1,3 sampai 4
selama sesi), jadi angka mutlak tidak sebanding antar-sesi;
rasio A/B sesi sama yang dipakai. Data mentah per putaran:
`Mateng-Benchmark-Mentah.csv`. Fixture dan metode:
`mateng/README.md`.

## A/B stdlib mateng lawan fase 11

| Operasi | Mateng | Fase 11 | Rasio |
|---|---:|---:|---:|
| fib35 | 76224 | 76187 | 1,000x |
| JSON urai mem | 19389 | 18896 | 0,975x |
| JSON urai+tulis | 24280 | 24665 | 1,016x |
| JSON tulis saja | 5221 | 5214 | 0,999x |
| JSON urai teks | 26035 | 25841 | 0,993x |
| JSON urai pool | 16691 | 16725 | 1,002x |
| JSON tulis pool | 3714 | 3777 | 1,017x |
| PNG buka | 49570 | 49388 | 0,996x |
| PNG buka pool | 46747 | 46702 | 0,999x |
| resize 512 | 2688 | 2693 | 1,002x |
| resize 640 | 8732 | 8775 | 1,005x |
| fluida langkah 20 ribu partikel | 20031 | 21072 | 1,052x |
| batch GLB kemas 10 ribu instance | 197341 | 233260 | 1,182x |
| WAV teks stereo 48 kHz 1 detik | 7540 | 14793 | 1,962x |

Keluaran semua operasi persis sama antarvarian: simpul JSON
220001 dan keluar 2.851.273 byte cek 171, cek PNG 667011,
resize 167675 dan 260454, pasangan fluida 250418 cek jumlah
11230292426, batch 640.048 byte cek 912569729, WAV 192.044
byte cek 80904548, fib 9227465.

Kenaikan nyata hanya audio WAV, batch GLB, dan fluida. JSON,
PNG, resize, dan fib pada dasarnya datar dalam derau sesi ini;
perubahan JSON dan PNG slice ini terutama kebenaran, bukan
kecepatan.

## Pembanding jujur sesi sama

Node dan PIL diukur lima putaran terbaik internal pada fixture
yang sama sesudah putaran A/B, median:

| Pembanding | Nilai | Lawan mateng | Rasio |
|---|---:|---|---:|
| Node `JSON.parse` | 18819 | urai pool 16691 | 1,13x |
| Node `JSON.parse` | 18819 | urai mem 19389 | 0,97x |
| Node `stringify` | 13265 | tulis pool 3714 | 3,57x |
| Node `stringify` | 13265 | tulis saja 5221 | 2,54x |
| Node parse+stringify | 32397 | urai+tulis 24280 | 1,33x |
| PIL decode+`tobytes()` | 61963 | PNG pool 46747 | 1,33x |
| PIL resize 512 bilinear | 13843 | resize 512 2688 | 5,15x |
| PIL resize 640 bilinear | 20757 | resize 640 8732 | 2,38x |

Gerbang 5x gambar dan JSON **belum lulus**: terbaik JSON tulis
pool 3,57x Node dan PNG buka pool 1,33x PIL. Resize 512
terlihat 5,15x tetapi tidak setara penuh karena PIL bilinear
memakai kernel segitiga berskala saat mengecilkan sedangkan
Vue bilinear titik sampel, jadi angka itu tidak diklaim
meluluskan gerbang. Penulis JSON Vue mempertahankan leksem
persis (keluar 2.851.273 byte) sedangkan Node menormalkan
(2.847.273 byte).

## Kebenaran yang diperbaiki

- PNG palet selalu ditolak karena konstanta chunk PLTE salah;
  sekarang palet, tRNS palet/abu/RGB, dan kedalaman sub-byte
  1/2/4 abu dan palet dibuka dengan jumlah piksel persis PIL.
  Indeks palet di luar palet, IHDR bukan chunk pertama atau
  ganda, dan byte kompresi/filter IHDR bukan nol ditolak.
- Payload websocket situs memvalidasi UTF-8 teks dan kode
  tutup; frame rusak menghasilkan payload kosong.
- Angka i64 minimum ditulis persis `-9223372036854775808`
  di pembuat JSON dan snapshot multiplayer.
- `model_f32_milli` tidak lagi bergantung semantik geser dan
  luapan arsitektur; akar kuaternion batch dihitung sekali.

Uji lama hijau: audio fase 11, GLB instance PBR fase 11,
fluida fase 10, multiplayer fase 7, impor model, JSON cepat,
gambar cepat, pool JSON PNG fase 10. Uji kebenaran baru di
`mateng/uji_kebenaran.vu` membedakan hanya baris palet, tRNS,
dan sub-byte dari fase 11, persis perbaikan di atas.

## Batas jujur

- Belum teruji di Termux atau HP ARM64 asli; cek batch ARM
  belum dijalankan karena tidak ada emulator atau perangkat
  di sandbox. Matematika batch bulat milli dan penjaga geser
  eksplisit menutup beda yang ditemukan dari sisi stdlib.
- PNG interlace dan kedalaman 16 ditolak fail-closed. CRC
  chunk dan Adler zlib tidak divalidasi agar jalur panas tidak
  dibebani; PLTE sesudah IDAT masih diterima.
- JSON cepat maks 16 MiB, kedalaman 128, kunci berescape tidak
  cocok jalur cepat `jc_ambil`, angka milli terpotong.
- Teks biner besar berulang (WAV dan batch) menumpuk di arena
  teks runtime dan bisa segfault pada iterasi banyak; itu
  batas runtime, bukan stdlib, dan harness membatasi iterasi.
- Eksperimen gabung teks bagi-dua untuk batch, WAV,
  multiplayer, dan websocket terbukti lebih lambat dan
  dibalikkan; magic bagi-100 fluida juga regresi dan
  dibalikkan. Self-append teks adalah jalur cepat runtime.
