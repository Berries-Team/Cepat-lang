# Bagian G Vue-Lang 3.1 — diagnostik fail-closed, render_queue, keluaran atomik

Pohon: salinan `vue-lang-3.1-e` ke `vue-lang-3.1-g`. Filosofi tetap:
bahasa sistem tepercaya penuh, self-hosting, 0 GC, tanpa LLVM,
Perify fail-closed, bentuk CLI Berries tidak diganti. Semua
diagnostik dan pesan baru berbahasa Indonesia.

## Verifikasi ulang 1, 2, 7 (tidak rusak)

`tidak kalau (kondisi)`, rantai `kalau`/`tidak kalau`/`lain`, dan
escape `\t` byte 9 diverifikasi ulang di x86_64 native dan ARM64
emulasi: hanya cabang `B` yang jalan, lalu `x<TAB>y` byte tab asli.
Regresi D dan E hijau kedua arsitektur.

## Akar dan perbaikan 3, 4, 5

Baseline terbukti: `selamaa (i < 3) {...}` dan
`untuk (i := 0; i < 3; i = i + 1) {...}` men-segfault compiler
x86_64 (rc 139); variasi `untuk` lain dan pernyataan asing seperti
`xyzzy plugh`/`balikk 0` diterima diam-diam; ARM64 gagal tanpa
diagnostik posisi atau menerima diam-diam.

Akar x86_64: fallthrough `compile_blok` dan loop tingkat atas
melewati kata asing per byte; loop argumen panggilan dan literal
bentuk di `emit_atom` tidak menjamin kemajuan sehingga perbandingan
di argumen mengulang di posisi sama sambil emit `push` sampai heap
habis. Akar ARM64: fallthrough `proses_baris` melewati pernyataan
asing, panggilan tak dikenal baru ketahuan di fixup tanpa posisi.

Perbaikan kedua backend, fail-closed, format lama
`[VUE0xx] berkas:baris:kolom: galat:...` plus `saran:...`:

- `VUE013` pernyataan tidak dikenal, dengan saran kata kunci
  terdekat (jarak sunting maksimum 2), misalnya `selamaa` →
  `selama`, `balikk` → `balik`. Salah ketik berblok ditolak sebagai
  satu konstruk, tanpa diagnostik beruntun.
- `VUE014` `untuk` belum didukung (belum terspesifikasi; bukan fitur
  baru), saran memakai `selama`. Semua variasi bentuk `untuk`
  hasil fuzz ditolak rapi.
- `VUE015` fungsi/nama/field/ruang bawaan tidak dikenal.
- `VUE016` argumen panggilan/nilai field tidak sah, termasuk
  perbandingan dan `;` di argumen.
- Variabel bernama `lain`, `tidak`, `untuk` tetap sah bila diikuti
  `:=`, `=`, `.`, atau panggilan (`lain := mem::alok(64)` tetap
  jalan). Blok bebas `{...}` dan `;` tetap sah.
- Nilai penugasan boleh perbandingan/`dan`/`atau` tingkat teratas,
  misalnya `sama := mem::baca_u64(p, 8) == id` yang dipakai kode
  pohon (batch-ui). Dulu x86_64 menolaknya sebagai pernyataan asing
  sesudah perbaikan ini dan ARM64 diam-diam membuang sisi kanan;
  sekarang kedua backend menghasilkan 0/1 yang benar. Perbandingan
  di argumen panggilan tetap ditolak `VUE016`.

Bukti fuzz 16 kasus negatif × 2 backend: semua rc 1, diagnostik
berkas/baris/kolom/saran, tanpa ELF, tanpa crash/hang, ELF basi
terinvalidasi, berkas pengguna lain utuh.

## Akar dan perbaikan 6 render_queue

Segfault direproduksi: konteks 16×16, `vg_tulis` mengubah lebar dan
tinggi menjadi 2048 lalu `aktif` menjadi 0, kemudian
`rq_eksekusi_cpu` menulis melewati framebuffer kecil. Akar:
`vg_cek_siap_gambar` hanya memvalidasi framebuffer bila
`aktif == 1`, padahal `vg_tulis` boleh mengubah `aktif`, lebar, dan
tinggi. Bukan antreannya sendiri.

Perbaikan: backend CPU wajib `aktif == 1` dan ukuran framebuffer
selalu divalidasi; `vg_cpu_baca_piksel` memeriksa ukuran
framebuffer; `rq_sidik_jari_fb` menolak ctx negatif dan konteks
tidak siap; header antrean 48 byte dengan penanda ajaib yang
dinolkan saat tutup sehingga handle basi ditolak; opcode 3
`CLIP_SET` yang dulu diterima lalu diabaikan kini ditolak
fail-closed; batas rect diperketat; hanya eksekusi yang berhasil
yang dihitung. Regresi `uji/compiler/tes_render_queue_g_3_1.vu`
(digabung modul grafis oleh runner) hijau x86_64 dan ARM64 emulasi;
reproduksi segfault lama kini galat `-25` rapi kedua arsitektur.
Batch-ui dan VDK phase-C pipeline hijau.

Batas jujur: handle sampah yang menunjuk memori tak terpetakan
tetap bisa segfault, sebagaimana bahasa sistem tepercaya; penanda
ajaib hanya menolak memori yang bisa dibaca.

## Perbaikan 8 keluaran atomik

API native baru kedua backend: `berkas::hapus(jalur)` dan
`berkas::ganti_nama(lama, baru)`, hasil 0 atau `-errno`, jalur
dibatasi 4000 byte. Compiler menulis
`sementara/v5_keluaran.elf.tmp` lalu `ganti_nama` atomik hanya bila
utuh; semua jalur gagal (validasi sumber, galat kompilasi, gagal
tulis, gagal ganti nama) menginvalidasi hanya target
`sementara/v5_keluaran.elf` dan `.tmp`-nya. Berkas pengguna lain
tidak disentuh, terbukti dengan berkas penanda yang tetap utuh.

`br bangun` jenis biner/server kini menginvalidasi penanda
`.bangun_selesai`, target jalankan, dan target keluaran
terkonfigurasi sebelum Perify/kompilasi, dan menampilkan diagnostik
compiler ke pengguna (nama `sementara/v5_masukan.vu` adalah salinan
persis berkas sumber, dinyatakan dalam pesan). `bin/br-pipeline.sh`
menginvalidasi hanya target keluaran terkonfigurasi sebelum
Perify/kompilasi (perubahan minimal, milik pipeline).

## FULL INDO

Diagnostik `VUE013`–`VUE016`, pesan gagal tulis/ganti nama, dan
pesan `br bangun` baru berbahasa Indonesia. Audit sisa Inggris
menghadap pengguna di `br-cli.vu`, `bin/br`, `bin/br-ui.sh`,
`bin/br-pipeline.sh`: tidak ditemukan pesan galat/bantuan Inggris;
`--help`/`-h` dipertahankan sebagai alias sampingan di samping
perintah resmi `bantuan`, bukan jalur resmi. Satu pesan Inggris di
runner uji batch-ui diganti Indonesia. Token protokol mesin
`ELF_X86_64:ok`, `ELF_X86_64_GALAT`, `ELF_ARM64_M19:ok`,
`ELF_ARM64_GALAT` dipertahankan karena konsumennya (br-ui,
uji bagian C) mencarinya persis; ini token mesin, bukan pesan
pengguna, dan menggantinya wajib serentak dengan semua konsumen.
Nama API lama seperti `bit::and`/`sys`/`json`/`mem` tidak diganti
sepihak karena mematahkan program lama; alias Indonesia adalah
keputusan integrasi, dicatat sebagai sisa.

## Bukti dan biner

- Regresi baru `uji/compiler/tes_bagian_g_3_1.vu` dan
  `tes_render_queue_g_3_1.vu` hijau x86_64 + ARM64 emulasi.
- Self-host fixed-point x86_64 gen1=gen2=gen3 SHA-256
  `4ede316541b8ca0a4dd094a849c731dc4034dd80932279783ddc028ff3363485`.
- Self-host fixed-point ARM64 emulasi gen1=gen2=gen3 SHA-256
  `e4f19c5a3745b44666ef86ff394903bc97a8c419995bba5186b18e6937ab04a2`.
- `bin/vue-elf64-x86_64`, `bin/vue-elf64-arm64`, `bin/br-cli-x86_64`,
  `bin/br-cli-arm64` dibangun ulang dari sumber Bagian G.
- Perify guard penuh hijau. Emulator host `benchmark/armrun.py`
  ditambah dukungan syscall `renameat` (38) dan lewati segmen
  memsz 0; ini alat host, bukan produk inti.

## Sisa

- Uji Termux ARM64 asli menunggu perangkat pengguna; bukti ARM64
  saat ini emulasi Unicorn.
- `arus::baris(berkas::baca(...))` dan variabel teks dari
  `berkas::baca` di ARM64 adalah keterbatasan lama di luar cakupan G.
- Alias Indonesia untuk API lama Inggris dan penggantian token
  protokol ELF adalah keputusan integrasi antar-bagian.
- Sisa `.sh`/`.py` milik Bagian A/B/C tidak dihapus sepihak di G.
