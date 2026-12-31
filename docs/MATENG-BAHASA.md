# Pematangan bahasa pra-fase 12

Dokumen ini merangkum pematangan bahasa di pohon
`vue-lang-mateng` melawan fase 11: Berries, Perify, compiler,
dan stdlib. Semua sumber resmi tetap `.vu` full Indo; alat
ukur luar (Node, PIL) hanya pembanding benchmark dan tidak
menjadi sumber atau paket. Angka benchmark final ada di
`benchmark/Mateng-Benchmark-Laporan.md` dan
`benchmark/Mateng-Benchmark-Final.csv`; data mentah slice C
ada di `benchmark/Mateng-Benchmark-Mentah.csv`.

## Gerbang dan kesimpulan jujur

Aturan gerbang Gagahs: area fokus pematangan bahasa minimal
5x lebih cepat dari fase sebelumnya pada A/B sesi sama, area
lain minimal paritas, uji sandbox x86_64 dan Termux ARM64
asli via MCP hijau, baru push `main` dan naik fase. Belum
5x berarti jangan push, jangan naik fase, dan optimasi
lanjut di fase yang sama.

Pada pengukuran final sesi sama 2026-12-31 tidak ada area
terukur yang mencapai 5x lawan fase 11. Kenaikan terbesar
WAV 1,935x, lalu batch GLB 1,115x, fluida 1,048x, fib
1,004x, audit Perify mandiri 1,65x dengan hasil audit yang
tidak setara. JSON, PNG, dan resize berada di 0,906x sampai
1,012x; resize 512 (0,906x) dan JSON urai pool (0,958x) di
bawah paritas. Gerbang 5x gambar dan JSON lawan Node/PIL
juga belum lulus (terbaik JSON tulis pool 4,31x Node, PNG
buka pool 1,31x PIL; resize 512 4,82x PIL dengan kernel
tidak setara penuh). Uji Termux ARM64 asli via MCP tidak
dijalankan pada sesi benchmark final ini. Jadi pematangan
ini **belum lulus gerbang, belum boleh push, dan belum naik
ke fase 12**.

Sesi lanjutan 2026-12-31 sesudah pengukuran final itu menambah
intrinsic bulk `teks::dari_mem` di kedua compiler dan memakai
satu konversi bulk pada encode WAV: WAV stereo 48 kHz satu
detik median 556 lawan 14566 mikrodetik fase 11 pada A/B sesi
sama pin CPU 2, rasio 26,2x, keluaran identik 192.044 byte cek
80904548. Area WAV kini melewati 5x, tetapi area lain di atas
belum berubah dan uji Termux ARM64 asli belum dijalankan pada
sesi lanjutan itu, jadi kesimpulan gerbang keseluruhan di atas
tetap berlaku.

## Berries

Perubahan di `arsitek-vu/br-cli.vu`, `br-pipeline.vu`,
`br-cache.vu`, `br-sistem.vu`, `br-diagnostik.vu`, dan
`br-ui.vu`:

- `br jalankan berkas.vu` kini menjalankan Perify atas
  seluruh graf modul masukan, bukan hanya berkas utama.
  Modul yang ditolak Perify tidak lagi lolos hanya karena
  dijalankan lewat berkas lain.
- Galat graf modul dibedakan dan diterjemahkan ke
  diagnostik Indonesia yang tepat: kedalaman masukan
  melewati batas 64, masukan modul absolut ditolak, dan
  berkas modul tidak ditemukan atau bukan berkas reguler,
  masing-masing dengan saran perbaikan, bukan pesan
  generik.
- Kunci cache naik ke `vue-cache-3.1-a2` dan kini mengikat
  mode grafis, sidik compiler, dan sidik Perify (termasuk
  pin `BR_PERIFY_BIN`). Cache cepat tanpa sidik compiler
  atau Perify yang nyata, atau dengan direktori cache
  berupa symlink, dianggap meleset fail-closed dan ELF
  cache tidak dipakai.
- Sapuan kuadratik diganti sapuan linear: pencarian daftar,
  pemindaian impor target dan berkas uji, badan audit
  sesudah baris `SUMMARY`, dan penyamaran komentar/literal
  diagnostik yang diakumulasi per blok 4096 byte. Urutan
  dan penolakan dipertahankan.
- Diagnostik menerima semua kode `VUE###` dari compiler,
  bukan hanya VUE001 sampai VUE011 yang dikenal tabel
  lokal; pesan dan saran dari log compiler diteruskan apa
  adanya. Jalur gabungan sementara `sementara/v5_masukan.vu`
  pada pesan eror diganti jalur berkas target pengguna.
- Target yang bergantung pada target tidak dikenal
  dilaporkan apa adanya, bukan sebagai graf melingkar;
  batas putaran pengurutan target menjadi jumlah target
  ditambah dua dan kegagalannya memberi diagnostik.
- `br bangun` akar dari pohon bersih tidak lagi menuntut
  `hasil/libvue_*.so` sudah ada: pustaka native ARM64 dan
  x86_64 dibangkitkan dari sumber Vue `vue-so-dinamis.vu`
  lewat Perify, sama seperti jalur target APK bebas.
  Symlink pustaka native tetap ditolak. Bukti sesi ini di
  salinan pohon: mateng `br bangun` rc 0 pada 94,536 dan
  74,484 detik (69 berkas, skor 100/100), sedangkan fase 11
  rc 1 pada 8,868 dan 8,657 detik karena pustaka itu belum
  tersedia. Itu keberhasilan kebenaran baru, bukan rasio
  kecepatan 5x.

Aturan lama tetap: `br bangun` wajib di direktori proyek
yang punya `berries.vue` dan ditolak tanpanya; `br jalankan
namafile.vu` langsung jalan tanpa `berries.vue` dan tanpa
bangun dulu; Berries bebas mengeksekusi tujuan proyek yang
ditulis jelas tanpa dibatasi jenis proyek.

## Perify

Perubahan di `arsitek-vu/perify-audit.vu` dan biner
`bin/perify-audit-x86_64`:

- Penolakan fail-open ditutup: jalur sepanjang penyangga
  4096 byte atau lebih ditolak sebelum menulis apa pun,
  jalan rekursif dibatasi kedalaman dan panjang jalur, dan
  subpohon yang gagal dibuka menghasilkan penanda galat
  yang wajib diubah pemanggil menjadi eror audit, bukan
  dilewati diam-diam.
- Audit dipercepat tanpa mengubah penolakan: banding byte
  langsung tanpa `teks::potong` per posisi, urut baris
  merge sort bagi-dua, dan akumulasi gabungan per blok
  agar tidak kuadratik di arena teks.
- Keselarasan halaman 16 KB Android dinilai dari segmen
  `PT_LOAD` (`p_align` minimal 16384 dan `p_vaddr`
  kongruen `p_offset` modulo 16384), bukan ukuran berkas
  kelipatan 16 KB, sehingga hasil bangun sendiri tidak
  ditolak audit pada bangun berikutnya.
- `hasil/libvue_*.so` adalah keluaran bangun: belum ada
  sebelum `br bangun` pertama bukan galat, tetapi bila
  sudah ada arsitekturnya tetap diperiksa; biner `bin/`
  tetap wajib berpasangan arsitektur.
- Satu-satunya berkas mentah yang sah adalah `index.html`
  persis di direktori keluaran `hasil-web` berdampingan
  dengan `utama.wasm` bermagic sah, sebagai artefak host
  web hasil generate dari sumber `.vu`. Berkas mentah lain
  tetap ditolak, termasuk `.js`, `.css`, `.py` di dalam
  `hasil-web`, `index.html` tanpa wasm, `index.html` di
  subdirektori, dan symlink apa pun.

Bukti sesi ini: audit mandiri akar salinan pohon mateng
median 0,171 detik, rc 0, `SUMMARY 43 2 1 0 0 100 0`;
fase 11 median 0,283 detik, rc 1, enam temuan. Rasio 1,65x
dengan hasil tidak setara, belum 5x. Klaim audit 13,0
menjadi 1,6 detik tidak terreproduksi pada pengukuran ini
dan tidak dipakai.

Batas terbuka yang ditemukan sesi ini: Perify graf pada
`br jalankan` menolak stdlib sendiri untuk harness JSON
(`stdlib/data/json_cepat.vu`), PNG
(`stdlib/gambar/gambar_cepat.vu`), dan audio
(`stdlib/cherry/audio.vu`), dengan temuan potensi bocor
memori, dua `mem::baca_u64` dalam satu baris, dan celah
double-free. Harness fluida, batch GLB, fib, dan regresi
slice B jalan lewat `br jalankan`. Selama penolakan itu
belum dibereskan atau dibuktikan positif palsu, jalur
pengguna untuk modul stdlib tersebut belum hijau penuh,
dan benchmark final mengompilasi harness langsung dengan
compiler pohon masing-masing agar tetap terukur jujur.
Sesi lanjutan dari_mem: harness audio dan uji audio fase 11
kini jalan lewat `br jalankan` termasuk Perify graf di
salinan pohon, jadi penolakan audio di atas sudah tidak
terreproduksi; JSON dan PNG belum diuji ulang sesi itu.

## Compiler

Perubahan di `arsitek-vu/elf-x86_64.vu` dan
`arsitek-vu/elf-arm64.vu`, dengan biner
`bin/vue-elf64-x86_64` dan `bin/vue-elf64-arm64` dibangun
ulang:

- Kebenaran: perbandingan teks sebagai argumen `arus::baris`
  tidak lagi segfault di x86_64 atau mencetak teksnya di
  ARM64; balik perbandingan teks di fungsi hasil angka
  tidak lagi ditolak palsu di ARM64; literal 19 sampai 20
  digit di sisi kanan perbandingan ARM64 tidak lagi
  terpotong 18 digit diam-diam; grup kurung diikuti
  operator aritmetika, misalnya `(x + 1) * 2 <= 20`,
  dievaluasi sebagai operand kiri perbandingan, bukan
  kondisi yang selalu benar. Regresi ada di
  `uji/compiler/tes_mateng_slice_b.vu` dan jalan hijau
  lewat `br jalankan` sesi ini (keluaran 1, 1, 1, 0, 0,
  rc 0).
- Kecepatan: kali 3, 5, dan 9 menjadi satu `lea` di x86_64
  dan satu add bergeser di ARM64; penolkan blok alokasi
  daur ulang memakai `rep stosq` delapan byte per iterasi
  atas panjang bulat 4 KiB; reservasi arena besar memakai
  `MAP_NORESERVE` agar tidak membebani akuntansi
  overcommit dan hanya halaman tersentuh yang menjadi RAM;
  ukuran mmap di atas 3.000.000.000 ditulis sebagai
  immediate 64 bit.
- Bukti kecepatan sesi ini terbatas: fib35 1,004x fase 11
  (83683 lawan 83988 mikrodetik), pada dasarnya paritas.
  Belum ada bukti 5x compiler, dan ARM64 tidak diukur pada
  sesi ini.
- Sesi lanjutan: intrinsic `teks::dari_mem(ptr, panjang)`
  salin bulk memori mentah menjadi teks baru di kedua
  arsitektur, fail-closed teks kosong untuk panjang nol atau
  negatif, panjang di atas 268435456, ptr tidak kanonis atau
  di bawah 4096, dan ptr tambah panjang meluap; ARM64 juga
  menolak bila sisa arena teks tidak cukup sebelum menyentuh
  sumber. Nama Inggris `text::from_mem` dipetakan kamus.
  Regresi `uji/compiler/tes_teks_dari_mem_bulk.vu`, self-host
  fixed-point stage2 sama stage3 kedua arsitektur, ARM64
  lewat emulasi sandbox bukan perangkat asli.

## Stdlib

Perubahan stdlib terutama kebenaran, dengan kenaikan
kecepatan nyata hanya pada WAV, batch GLB, dan fluida:

- Audio (`stdlib/cherry/audio.vu`): encode WAV teks stereo
  48 kHz satu detik 1,935x fase 11 pada pengukuran final
  (7658 lawan 14818 mikrodetik), keluaran persis sama
  192.044 byte cek 80904548. Sesi lanjutan encode ke buffer
  mem lalu satu `teks::dari_mem` bulk menghasilkan median
  556 lawan 14566 mikrodetik fase 11, rasio 26,2x, keluaran
  dan hash WAV identik termasuk mono dan gain bukan 1000.
- Impor model (`stdlib/cherry/impor_model.vu`): batch GLB
  kemas 10 ribu instance 1,115x fase 11 (307181 lawan
  342526 mikrodetik), keluaran 640.048 byte cek 838126259
  pada fixture buat ulang. `model_f32_milli` tidak lagi
  bergantung semantik geser dan luapan arsitektur; akar
  kuaternion batch dihitung sekali.
- Fluida (`stdlib/cherry/fluida.vu`): satu langkah 20 ribu
  partikel 1,048x fase 11 (20318 lawan 21298 mikrodetik),
  pasangan 250418 dan cek jumlah 11230292426 persis sama.
- JSON (`stdlib/data/json_cepat.vu`, `json_buat.vu`):
  kunci di atas delapan byte lanjut SWAR dari posisi kini,
  bukan pindai ulang dari awal; angka i64 minimum ditulis
  persis `-9223372036854775808`. Kecepatan final datar
  sampai di bawah paritas (0,958x sampai 1,012x fase 11),
  dan lawan Node terbaik 4,31x, belum 5x.
- Gambar (`stdlib/gambar/gambar_cepat.vu`): PNG palet yang
  dulu selalu ditolak karena konstanta chunk PLTE salah
  kini dibuka, bersama tRNS palet/abu/RGB dan kedalaman
  sub-byte 1/2/4 abu dan palet, dengan jumlah piksel persis
  PIL pada uji slice C; indeks palet di luar palet, IHDR
  bukan chunk pertama atau ganda, dan byte kompresi/filter
  IHDR bukan nol ditolak. Kecepatan final PNG 0,975x dan
  resize 512 0,906x fase 11, di bawah paritas; lawan PIL
  terbaik PNG buka pool 1,31x, belum 5x.
- Websocket (`stdlib/situs/websocket.vu`): payload
  memvalidasi UTF-8 teks dan kode tutup; frame rusak
  menghasilkan payload kosong.
- Multiplayer (`stdlib/cherry/multiplayer.vu`): angka i64
  minimum pada snapshot ditulis persis.

Batas stdlib yang tetap: PNG interlace dan kedalaman 16
ditolak fail-closed; CRC chunk dan Adler zlib tidak
divalidasi agar jalur panas tidak dibebani; PLTE sesudah
IDAT masih diterima. JSON cepat maks 16 MiB, kedalaman 128,
kunci berescape tidak cocok jalur cepat `jc_ambil`, angka
milli terpotong. Teks biner besar berulang menumpuk di
arena teks runtime dan bisa segfault pada iterasi banyak;
itu batas runtime, bukan stdlib, dan harness membatasi
iterasi. Eksperimen gabung teks bagi-dua dan magic
bagi-100 fluida terbukti lebih lambat dan dibalikkan;
self-append teks adalah jalur cepat runtime.

## Bukti dan yang belum terbukti

Terbukti pada sesi final ini, sandbox x86_64: A/B tujuh
putaran fib, JSON, PNG, fluida, batch GLB, dan WAV dengan
keluaran persis sama antarvarian; pembanding Node dan PIL
sesi sama; audit Perify mandiri dan `br bangun` akar di
salinan pohon; regresi compiler slice B lewat
`br jalankan`; penolakan Perify graf atas harness JSON,
PNG, dan audio. Uji lama slice C yang dilaporkan hijau:
audio fase 11, GLB instance PBR fase 11, fluida fase 10,
multiplayer fase 7, impor model, JSON cepat, gambar cepat,
dan pool JSON/PNG fase 10.

Belum terbukti dari sesi ini: Termux atau HP ARM64 asli
via MCP, GPU dan browser nyata, kecepatan compiler ARM64,
dan gerbang 5x di area mana pun. Versi tetap 3.3.0.
Tidak ada push pada pematangan ini.
