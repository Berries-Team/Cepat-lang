# Cepat Slice B — audit dan optimasi celah lambat Vue-Lang

Tanggal: 2026-12-31. Pohon kerja `vue-lang-cepat-b`, baseline utuh
`vue-lang-mateng`. Tidak ada push dan tidak ada uji Termux atau HP
asli pada slice ini. Semua angka sandbox x86_64 kecuali disebut
emulasi ARM64 Unicorn, dan emulasi bukan bukti performa atau
perilaku perangkat asli.

## Metode ukur

A/B sesi sama, urutan selang-seling dibalik, pin satu CPU dengan
`taskset -c 2`, median dan minimum dilaporkan. Host sandbox dipakai
slice paralel sehingga angka absolut berayun besar antarmenit;
rasio sesi sama dan nilai minimum lebih dapat dipercaya daripada
angka absolut. Compiler baru yang diukur adalah hasil bootstrap
stage2 yang identik byte-per-byte dengan stage3.

## Akar lambat yang diperbaiki

### Runtime teks

- Tabel kapasitas gabung x86 linear 16 slot diganti direct-mapped
  128 entri dengan verifikasi penunjuk persis, panjang terekspos,
  kapasitas, dan tumpang tindih operand kanan. Tabrakan atau alias
  jatuh ke alokasi baru, hasil tetap benar.
- Salinan kecil 1 sampai 16 byte memakai muat simpan tumpang
  tindih ekor dalam batas operand, bukan `rep movsb` atau loop byte.
- Helper append khusus untuk penugasan diri teks lokal dan field
  bentuk: literal tanpa header literal, variabel unik hasil scan
  kepemilikan boleh headernya diperpanjang di tempat, selain itu
  header hasil baru. Pemeriksaan gagal jatuh ke gabung lama.
- ARM64 gabung salinan pasangan 16 byte dan ekor kata, banding
  teks pasangan 16 byte, menggantikan loop byte.
- Arena teks dan heap diminta halaman raksasa transparan lewat
  `madvise MADV_HUGEPAGE`, hasil diabaikan agar kernel yang
  menolak tetap jalan.

### Runtime alokasi

- x86 penolkan hanya ukuran yang diminta sesuai kontrak, bukan
  seluruh panjang bulat 4 KiB. Cache tumpukan LIFO hanya memindai
  entri terisi. Double-free yang masih di cache tetap ditolak -22.
- ARM64 penolkan simpan pasangan 64 byte per putaran. Ukuran
  invalid menghasilkan nol, cache meleset mmap panjang bulat.

### Compiler proyek kecil sampai besar

- Hash nama tanpa pembagian modulo per byte, campuran xor geser
  agar nama berurutan tidak bertabrakan.
- Pencarian slot variabel tabel hash 8192 entri tanda generasi per
  fungsi dengan verifikasi nama persis dan fallback linear.
- Bendera tipe teks dan desimal per slot, bukan pindai string dan
  alokasi string cari pada hampir setiap penugasan.
- Pencarian entri daftar bentuk tanpa alokasi string cari dan
  tanpa pindai per posisi byte.
- Pindai keamanan register ext, panggilan pengguna, kata loop, dan
  kandidat lokal panas tanpa `teks::potong` per kata; kandidat
  lokal panas dihitung satu lintasan badan.
- Banding teks literal inline x86 dengan potongan immediate dan
  banding teks umum inline tanpa simpan pulih register ext.
- Penolkan ulang larik hash yang sudah nol dari mmap dihapus.

## Batas jujur

- Alokasi 4096 byte tidak membaik berarti karena penolkan 4 KiB
  adalah kontrak dan mendominasi; hasilnya sekitar paritas.
- Append teks membaik sekitar tiga kali pada sandbox, belum
  terbukti lima kali. Sisa biaya adalah fault buffer yang tumbuh,
  pemeriksaan tabel, dan panggilan helper per append.
- Fib, loop, larik, hash, dan startup sekitar paritas dalam derau
  host; codegen lama di area itu sudah memakai register panas dan
  canary serta cek batas larik tidak dikorbankan demi kecepatan.
- Dua buffer teks panas besar yang hash tabelnya bertabrakan dan
  bergantian append bisa berulang kali alokasi dan salin; hasil
  tetap benar, hanya lambat.
- ARM64 hanya teruji emulasi Unicorn di sandbox, bukan Termux atau
  HP asli. THP, performa, dan perilaku Android belum terbukti.

## Angka A/B sandbox x86_64

Rasio minimum sesi sama, host sedang dipakai slice paralel.
Keluaran program semua sama antara lama dan baru.

| Beban | Rasio min |
|---|---:|
| compile proyek banyak variabel 2000 | 42,7x |
| compile proyek banyak fungsi 2000 | 3,15x |
| compile sumber compiler ARM64 oleh x86 | 2,18x |
| compile Perify audit | 2,01x |
| compile sumber compiler x86_64 | 1,97x |
| compile proyek teks literal | 1,76x |
| compile fungsi raksasa | 1,52x |
| compile proyek modul | 1,24x |
| compile kecil startup | sekitar paritas dalam derau |
| alloc 64 byte 1 juta pasangan | 14,6x |
| teks append 1 byte 1 juta | 3,78x |
| teks append dari_byte 1 juta | 3,34x |
| teks append 8 byte 200 ribu | 2,75x |
| string resmi 30 ribu append | 1,90x |
| larik ubah 50 juta | 1,14x |
| larik ambil 50 juta | 1,02x |
| fib35 | 1,02x |
| loop 200 juta | 1,03x |
| alloc 4096 byte | 0,97x paritas |
| startup proses | 0,98x paritas |

Fokus yang terbukti melewati 5x adalah alokasi kecil dan compile
proyek banyak variabel. Area lain membaik atau paritas, belum
semua fokus mencapai 5x, jadi gerbang keseluruhan tidak diklaim
lulus penuh.

## Bootstrap dan regresi

- x86_64 fixed-point: stage2 dan stage3 identik byte-per-byte,
  SHA-256 `8d5ce0f861fe99db3c21991f2698e29c40c844cc08ffb79e85dd2fbd115acd4b`.
  Biner dipasang ke `bin/vue-elf64-x86_64` pohon ini.
- Regresi x86 lama lawan baru keluaran sama: `tes_mateng_slice_b`,
  `tes_teks_dari_mem_bulk`, `tes_alias_teks_3_1_3`,
  `tes_allocator_cache`, `tes_teks_ekspresi_fase8`,
  `tes_dari_byte_ekspresi_3_2_2`, dan regresi baru
  `tes_cepat_slice_b` dengan nol gagal.
- ARM64 fixed-point emulasi Unicorn: compiler lama ke stage1,
  stage1 ke stage2, stage2 ke stage3, stage2 dan stage3 identik
  byte-per-byte SHA-256
  `ce22265070465520d33b2d1e51d74e51f2060bb52742a4bd0255a6977b5e06ad`.
  Batas instruksi emulator sandbox dinaikkan pada salinan alat
  ukur scratch karena compiler lama melewati batas bawaan.
  Regresi `tes_cepat_slice_b` hasil compiler ARM stage2 jalan nol
  gagal di emulasi. Biner dipasang ke `bin/vue-elf64-arm64` pohon
  ini. Ini bukti emulasi, bukan Termux atau HP asli.
