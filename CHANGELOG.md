# Changelog Vue-Lang

Format longgar mengikuti Keep a Changelog. Entri hanya untuk yang terbukti/
terintegrasi; target ditulis sebagai target.

## [3.1.4] — Gerbang berries.vue dan perbaikan allocator ARM64

- `br bangun` hanya sah di direktori proyek yang punya
  `berries.vue` reguler tidak kosong (bukan symlink/direktori);
  tanpa itu ditolak seketika sebelum kerja berat, tidak membangun
  sembarang, dan tidak pindah ke payload toolchain di share.
  Mode `--bebas` dihapus dari Berries dan Perify.
- `br jalankan halo.vu` menjalankan satu berkas langsung tanpa
  `berries.vue` dan tanpa `br bangun` dulu (Perify tetap aktif).
- Akar toolchain terpisah dari akar proyek: `br` di `$PREFIX/bin`
  menemukan payload `$PREFIX/share/vue-lang` dan memakai biner
  Perify/compiler/alat absolut dari sana; cwd pengguna tidak pindah.
- Allocator ARM64: cabang `b.ne` pemindaian cache `mem::alok`
  kini ke slot cache berikutnya (+19 instruksi), bukan +26 ke
  tengah jalur mmap yang membuat mmap menerima sampah register
  (segfault / `br versi` kosong di Termux ARM64 asli).
- Installer dan postinst `.deb` membuat contoh proyek
  `~/halo-vue` di home (tidak menimpa yang lama), bukan mengarahkan
  bangun di share. Paket `vuelang_3.1.4_aarch64.deb` +
  `Vue-Lang-Termux-3.1.4.zip`.

## [3.1.3] — Perbaikan alias teks ARM64

- Konkatenasi teks ARM64: bila panjang terekspos buffer beda dari
  operand kiri (view hasil `teks::potong`), wajib alokasi baru.
  Cabang lama melompat ke selesai tanpa menyalin operand kanan,
  lalu append berikutnya menimpa view bersama sehingga jalur
  sumber installer `.../bin` berubah menjadi `.../ber` di Termux.
- `larik::ubah` dan `larik_byte::ubah` ARM64 sebagai ekspresi
  assignment kini benar-benar menyimpan nilai; sebelumnya
  `urut_baris` installer menduplikasi baris pertama.
- Paket `.deb` lokal `vuelang_3.1.3_aarch64.deb` dan satu
  `install.sh` sederhana khusus installer atas izin Gagahs;
  inti bahasa dan alat tetap `.vu` full Indo tanpa Python.

## [3.1.2] — Perbaikan jalur sumber Termux

- Normalisasi jalur tidak lagi membuang segmen berulang yang sah.
  Jalur home Termux `/data/data/com.termux/files/home/...` sebelumnya
  berubah menjadi `/data/com.termux/...`, sehingga installer yang
  dipanggil dari home gagal menemukan sumber paket.
- Perbaikan yang sama diterapkan ke semua alat native yang
  menduplikasi pembantu jalur. Pesan galat menampilkan jalur lengkap.
- Installer tetap tanpa `/tmp`, shell, dan Python; folder paket
  tetap di home dan `storage` tidak disentuh.

## [3.1.1] — Perbaikan installer Termux

- Environment dibaca langsung dari proses, tanpa shell dan tanpa
  berkas sementara; tidak ada fallback `/tmp`.
- Direktori sementara memakai `TMPDIR` yang terbukti dapat ditulis,
  selain itu `$HOME/.cache/vue-lang/sementara`, lalu folder
  `sementara` paket di home.
- Installer menemukan sumber dari lokasi executable, sehingga jalan
  dari home maupun folder paket; `bin/br` dan launcher terpasang
  adalah biner native Berries 3.1.1 berwarna.

## [3.1.0] — FULL VUE FULL INDO

Integrasi Bagian A–H dalam satu paket. Paket inti berisi **0 sumber**
`.sh/.py/.c/.cpp/.h/.js/.ts/.html/.css/.hex/.pyc` dan 0 wrapper bahasa
lain; ekstensi VSCode dan emulator ARM64 host (`armrun.py`) berada di
luar paket inti. Folder/manifest/referensi `seed` dihapus; bootstrap
hanya sumber `.vu` + biner native compiler per arsitektur. Perify
bernama **v4** konsisten (`arsitek-vu/perify-v4.vu`,
`bin/perify-v4-<arch>`).

- **Berries native (A)**: `br` berwarna + pipeline/cache/diagnostik
  `.vu` native, kontrak audit Perify + runner uji + registry
  fail-closed. Subperintah alat: `format`, `lsp`, `registry`, `pkg`,
  `silang`, `kunci-apk`, `tanda-apk`, `pasang`.
- **Perify audit + runner (B)**: audit `.vu` native, runner uji dan
  benchmark `.vu`, fixture `.vfx`; suite `.sh`/`.py` dan fixture
  `.hex`/`.pyc` dihapus.
- **Tools + installer (C)**: formatter/LSP/registry/pkg/silang/
  kunci/tanda/pasang `.vu` + biner kedua arsitektur; ekstensi
  VSCode keluar dari paket inti, LSP native tetap jalan di editor
  mana pun. Installer `pasang` native dari home Termux, tanpa
  `install.sh`/Python.
- **Compiler program besar (D)**: patch lompatan in-place, tabel
  hash fungsi 65536 slot, variabel bentuk dari panggilan/alias,
  `balik kurir` x86_64, escape teks terverifikasi kedua arsitektur.
- **Rantai cabang (E)**: `tidak kalau`/`lain` sejati kedua backend,
  yatim ditolak `VUE012`; `arus::baca_byte()` untuk framing LSP.
- **Token bersama + Perify v4 (F)**: satu tabel kata kunci kanonis
  (kini 29 kata termasuk `lain`/`henti`/`lanjut`/`bukan`), resolver
  `masukan "..."` nyata di backend/transpiler/IR, Perify menolak
  sumber bahasa lain dan referensi awal lama, optimasi panggilan
  rekursif fib x86_64, `benchmark/bench.c`/`bench.py` dihapus
  (pembanding C digenerate runtime oleh `benchmark/ukur.vu`).
- **Diagnostik + atomik (G)**: `VUE013` pernyataan tak dikenal,
  `VUE014` `untuk`, `VUE015` nama tak dikenal, `VUE016` argumen
  tak sah — posisi + saran Indonesia, tanpa ELF/crash;
  `berkas::hapus`/`berkas::ganti_nama`, keluaran compiler atomik
  `.tmp` + ganti nama, invalidasi target sebelum bangun,
  perbaikan `render_queue` fail-closed.
- **Kata kunci (H)**: `henti`/`lanjut`/`bukan` bekerja kedua
  backend; `pilih` ditolak `VUE013`, `untuk` `VUE014`; variabel
  lama `lanjut`/`pilih` tetap sah; alias API Indonesia
  `bit::dan/atau/xatau/bukan`, `kripto::sandi_heksa` resmi.
- Perbandingan/`dan`/`atau` sebagai nilai di penugasan, `balik`,
  dan argumen kedua arsitektur; sisa tak sah tetap `VUE016`.
- Self-host fixed-point gen2 = gen3 kedua arsitektur (ARM64 lewat
  emulasi host; verifikasi Termux ARM64 asli menunggu perangkat).
- Bukti integrasi: audit `SUMMARY 43 2 1 0 0 100 0`; regresi
  D/E/G/H kedua arsitektur; korpus F 6/6 sama; runner `semua`
  **549 lolos / 0 gagal / 2 lewati** (lewati = emulasi ARM64 host
  tidak diatur) dan `br bangun` penuh hijau tanpa `python3` di
  PATH (54 berkas, 249 kasus VDK + 53 inti, offline, skor 100/100).
- Perbaikan sisa integrasi: `vg_cek_siap_gambar` kini per backend
  (CPU wajib framebuffer persis, GLES wajib state EGL, lain
  ditolak) dengan `vg_cek_siap_cpu` khusus jalur tulis CPU;
  inisialisasi `vdk_layout_run` tidak lagi menimpa mode
  fill/wrap/persen eksplisit menjadi fixed; runner `br-pkg`
  memakai nama kunci hasil `gen-keys`
  (`ed25519-priv.pem`/`ed25519-pub.pem`); ekspektasi uji VDK
  diselaraskan (jenis touch 5, titik piksel, hitungan dispatch dan
  listener) setelah compiler memperbaiki
  perbandingan/`dan` sebagai nilai yang dulu memotong ekspresi.
  Installer `pasang` kini mengenali pemakaian resmi
  `./bin/pasang-<arch>` dari akar paket (sumber bawaan adalah
  induk `bin/`, bukan `bin/` itu sendiri).
- Batas jujur: pralintas VUE015 dilewati bila tabel fungsi
  >4096 byte (panggilan asing tetap gagal di fixup tanpa posisi
  VUE015); frame lokal ARM64 4080 byte; `dan`/`atau` ARM64
  mengevaluasi kedua sisi.

## [3.0.0] — paket 3.0

Cakupan Bagian A/B/C/D terintegrasi dalam satu paket: Bagian A terintegrasi,
Bagian B terintegrasi, Bagian C terintegrasi.
Status final dicatat di laporan 3.0.

Bagian D (dokumentasi, sudah dikerjakan di cabang D):
- Spesifikasi bahasa jujur (`docs/SPESIFIKASI-BAHASA.md`), Learn berurutan
  (`docs/LEARN.md`), Docs fungsi/tools/sintaks/pemakaian (`docs/DOCS.md`).
- Contoh proyek `contoh/halo-3.0/` terbukti `br bangun`+`br jalankan`.
- Benchmark publik reproduksibel `benchmark/publik.py` + metadata lingkungan.
- `CONTRIBUTING.md`, `SECURITY.md`, `ROADMAP.md`, changelog ini.

## [2.2.0] — baseline

- `br bangun` terverifikasi di Termux ARM64 asli: 76 berkas, 267 kasus VDK +
  52 inti, offline, skor Perify 100/100. Tema kuning Berries persisten.
- ELF: static PIE (ET_DYN), W^X terpisah, GNU_RELRO, NX stack, stack canary
  acak, CET x86_64, BTI/PAC ARM64.
- TLS 1.3 autentikasi server X.509/CertificateVerify cakupan terbatas
  (trust anchor eksplisit; belum trust store bawaan/CRL/OCSP) —
  `TLS-X509-2.2.0.md`.
- Handler `mem::`/`sys::`/`bit::`/`kripto::`/jaringan/sistem menerima
  argumen ekspresi penuh; aliasing konkatenasi teks diperbaiki.
- Catatan escape literal teks pada masa itu belum terverifikasi ulang;
  ditutup di 3.1 (lihat entri 3.1.0).

## [2.1.6] / [2.1.5] / [2.1.4]

- 2.1.6: allocator cache blok terbatas (0 GC), benchmark alloc ±119× lebih
  cepat dari 2.1.5 pada pengukuran x86_64 yang sama; 2.1.6.1 memperbaiki
  mode berkas blueprint (tidak executable; Perify menolak yang executable).
- 2.1.4: `br bangun` terverifikasi Termux ARM64 (71 berkas, 235 VDK + 48
  inti, offline, Perify 100/100). 2.1.5 disampaikan sebagai Zip; verifikasi
  x86_64 native + ARM64 emulasi, belum terkonfirmasi di Termux ARM64 asli.
