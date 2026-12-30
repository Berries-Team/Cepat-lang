# Bagian C Vue-Lang 3.1 FULL VUE — Tools + Installer

Semua alat di bawah ini ditulis ulang sebagai sumber `.vu` native
(self-hosting, 0 GC, tanpa LLVM) dan dibangun menjadi biner per
arsitektur di `bin/`. Filosofi tetap bahasa sistem tepercaya penuh
seperti C, Perify fail-closed tanpa bypass, dan CLI Berries lama
(`bangun`, `jalankan`, `daftar`, `warna`, `versi`) tidak diubah
bentuknya. Tidak ada kode atau desain yang disalin dari bahasa Blood.

## Antarmuka untuk Berries (integrasi help = Bagian A)

Bagian A cukup memetakan subcommand berikut ke biner native sesuai
arsitektur host (`x86_64` atau `arm64`), meneruskan argumen apa
adanya, dan meneruskan kode keluar apa adanya. `bin/br` tidak diubah
oleh Bagian C.

| Subcommand Berries | Sumber `.vu` | Biner |
|---|---|---|
| `br format [--cek\|--tulis] <berkas.vu>` | `tools/vue_format.vu` | `bin/br-format-<arch>` |
| `br lsp` (stdio JSON-RPC) | `tools/vue_lsp.vu` | `bin/br-lsp-<arch>` |
| `br registry <subcommand> ...` | `tools/berries_pkg/registry_lokal.vu` | `bin/br-registry-<arch>` |
| `br pkg <subcommand> ...` | `tools/berries_pkg/br_pkg.vu` | `bin/br-pkg-<arch>` |
| `br silang <subcommand> ...` | `tools/silang/silang.vu` | `bin/br-silang-<arch>` |
| `br kunci-apk [subject] [days] [--timpa]` | `alat/buat_kunci_apk.vu` | `bin/br-kunci-apk-<arch>` |
| `br tanda-apk [gles-vk\|gles\|probe-v2]` | `alat/tandatangani_apk_v2.vu` | `bin/br-tanda-apk-<arch>` |
| `br pasang [--prefix PREFIX] [--sumber DIR]` | `pasang.vu` | `bin/pasang-<arch>` |
| `br pasang bangun-ulang` | `pasang.vu` | `bin/pasang-<arch>` |

Uji asap semua alat: `tools/native/uji_alat.vu` →
`bin/br-uji-alat-<arch> [root]`.

### Formatter — `br format`

Sama seperti `vue_format.py` lama: indentasi 4, spasi operator,
komentar dan literal teks tidak disentuh, maksimal satu baris kosong.
Perify dijalankan dulu di semua mode. Tanpa flag mencetak hasil ke
stdout, `--cek` keluar bukan-nol bila belum terformat, `--tulis`
menulis di tempat mempertahankan mode berkas lalu Perify ulang.
Diagnostik VUE001–VUE011 sama teksnya dengan versi lama.

### LSP — `br lsp`

Server stdio JSON-RPC (Content-Length eksak): `initialize`,
`initialized`, `shutdown`, `exit`, `textDocument/didOpen`,
`didChange` (sinkron penuh), `didSave`, `didClose`,
`publishDiagnostics` (pindai lokal + Perify dari disk saat
open/save, kode VUE900 untuk penolakan Perify), `hover`,
`definition` (lokal + graf `masukan "..."` rekursif),
`documentSymbol`, `formatting`. Metode tak didukung menjawab
`-32601`. Belum ada completion/rename/references/semantic tokens,
sama seperti versi lama. Parser JSON ditulis sendiri di `.vu`
(termasuk escape `\u` dan surrogate pair).

### Registry lokal — `br registry`

Subcommand sama seperti `registry_lokal.py` lama: `buat-keystore`,
`buat-indeks`, `verifikasi-indeks`, `buat-lock`, `verifikasi-lock`,
`pasang-lokal`. Indeks `berries-registry-1` ditandatangani Ed25519,
pin SHA-256 DER kunci publik wajib 64 hex kecil, kedaluwarsa dan
urutan anti-rollback lewat berkas state, symlink ditolak di
mana-mana. Lockfile `berries-lock-1` mengikat nama registry, urutan,
hash indeks, dan entri. `pasang-lokal` mendelegasikan ke
`br-pkg install` resmi sehingga Perify dan verifikasi manifest tidak
pernah dilewati. Keystore `berries-keystore-1` (JSON) memakai scrypt
n=32768 r=8 p=1 dan ChaCha20-Poly1305 yang diimplementasikan murni
di `.vu`; parameter menyimpang ditolak. Passphrase minimal 12 byte
hanya dari `BERRIES_KEYSTORE_PASSPHRASE`, `--passphrase-file`, atau
prompt tty — tidak pernah dari argumen CLI. Berkas keluaran baru
eksklusif mode 0600; kunci plaintext wajib mode 0600. Keystore yang
dibuat versi native dapat dibuka versi Python lama dan sebaliknya
(terverifikasi dua arah sebelum Python dihapus).

### Paket Berries — `br pkg`

Subcommand: `gen-keys <dir>`, `pack <src> <nama> <versi>
<entry_cmd> <entry_script> <privkey> <out.vpkg>`,
`verify <vpkg> [pubkey]`, `install <vpkg> [pubkey] [nama_harapan]`,
`fetch <nama> [pubkey]`, `dispatch <cmd> [args...]`,
`is-installed <nama>`, `auto-resolve <berkas.vu> [stdlib] [pubkey]`,
`tree-hash <dir>`, `check-pubkey [pubkey]`, `fingerprint [pubkey]`,
`ensure-home`.

Env sama seperti `br_pkg.sh` lama: `BERRIES_HOME` (default
`~/.berries`, mode 0700, `terpasang.list` 0600), `BERRIES_REPO_URL`
(default `https://viana.xmpdns.com:6045/paket`; HTTP/file hanya
opt-in `BERRIES_ALLOW_HTTP=1` / `BERRIES_ALLOW_FILE=1`),
`BERRIES_PUBKEY`, `BERRIES_PUBKEY_SHA256` (wajib untuk kunci
non-terbundel), `BR_PKG_DIR`, `BERRIES_PKG_TTL_HARI` (default 365),
`BERRIES_MAX_EXTRACT_BYTES`, `BERRIES_MAX_ENTRIES`,
`BERRIES_ALLOW_LEGACY_MANIFEST=1`, `BERRIES_ALLOW_DOWNGRADE=1`,
`BERRIES_ALLOW_BIN=1`. Kunci publik terbundel tetap
`tools/berries_pkg/viana-ed25519-pub.pem` dengan pin DER yang sama.

Install fail-closed: tanda tangan manifest Ed25519, hash payload,
anti-replay kedaluwarsa, anti-hijack `entry_cmd`, anti-downgrade,
ekstrak tar aman (tanpa path absolut/`..`/symlink/link/device/fifo),
stage atomik, Perify native atas semua `.vu`, cek pola berbahaya +
`sh -n` untuk `.sh`, biner/ELF/eksekusi asing ditolak kecuali
opt-in, hash terikat sebelum/sesudah pemeriksaan. Dispatch
memverifikasi ulang tanda tangan, hash entry/manifest/pohon, dan
Perify stage sebelum menjalankan entry. Fallback Perify Python pada
versi lama **dibuang** — hanya Perify native, lebih ketat.

### Cross-compile — `br silang`

`bangun --sumber <berkas.vu> --target x86_64|arm64 --keluar
<berkas.elf> [--debug] [--emulasi]`, `ffi-binding --header
<berkas.h> --keluar <binding.vu>`, `info`. Gabungan `masukan "..."`
rekursif dengan penolakan siklus dan symlink, backup/restore
`sementara/v5_masukan.vu` dan `v5_keluaran.elf`, Perify hash-terikat,
validasi ELF (mesin cocok, segmen PT_LOAD W+X ditolak), DWARF5 +
symtab untuk `--debug`, binding FFI subset header C (variadic
ditolak). Host arm64 ke target x86_64 ditolak jujur karena compiler
x86_64 tidak dapat berjalan di host arm64.

### Kunci dan signing APK — `br kunci-apk`, `br tanda-apk`

`br kunci-apk [subject] [days] [--timpa]` membuat RSA-2048 +
sertifikat X.509 self-signed + SPKI di `sementara/`
(`vdk_rsa_key.hex` 0600 9×256 hex little-endian, `vdk_cert_der.hex`,
`vdk_spki_der.hex`), menolak menimpa/symlink kecuali `--timpa`
eksplisit, dan mencetak sidik jari SHA-256 sertifikat untuk pin
`VDK_CERT_SHA256_PIN`. Validasi CRT penuh di bignum `.vu` sendiri
(p≠q, bitlen tepat 1024, p·q = modulus, e=65537, dp/dq/qinv
konsisten, parameter Montgomery r2/r3, SPKI di dalam sertifikat).

`br tanda-apk [gles-vk|gles|probe-v2]` menandatangani APK staging
di `hasil/` dengan penandatangan native `vue-apk-sign-dyn.vu`:
set kunci wajib lengkap 0 atau 3 berkas, mode kunci 0600/0400,
pin sidik jari wajib cocok atau konfirmasi tty atau
`VDK_SIGN_YA=1`, Perify penandatangan hash-terikat
(`BR_PERIFY_BIN`/`BR_PERIFY_SHA256` dihormati), backup/restore
berkas `hasil/` tetap, wajib penanda `VUE_DYN_SIGN_OK`,
`apksigner verify` bila tersedia. Tanpa kunci: panduan + keluar 2.

### Installer — `br pasang`

Menggantikan `install.sh` dan `pasang_arm64.sh`. Biner installer
per arsitektur: `bin/pasang-x86_64`, `bin/pasang-arm64`.

- `pasang [--prefix PREFIX] [--sumber DIR]` — prefix default dari
  env `PREFIX` atau `/data/data/com.termux/files/usr`; sumber
  default direktori biner installer. Mendukung layout paket
  (`vue-lang/` + `bin/br`) dan layout repo (`berries.vue` + `bin/`).
- Pasang wajib dari home Termux: sumber di `storage/downloads`,
  `storage/emulated`, `sdcard`, atau `Download` ditolak dengan
  pesan untuk menyalin paket ke home dan mengekstrak di home.
- Symlink di sumber/tujuan ditolak. Instalasi lama di
  `$PREFIX/share/vue-lang` dicadangkan ke
  `vue-lang.cadangan-<timestamp>-<acak>`, tidak dihapus paksa;
  kegagalan salin memulihkan cadangan.
- Mode berkas dinormalkan: direktori 0755, `sementara/` 0700,
  data/sumber/blueprint 0644, biner di `bin/` dan `libvue_*.so`
  0755, berkas di `sementara/` 0600 (`v5_keluaran.elf` 0700),
  launcher `$PREFIX/bin/br` (dan `vue-lang` bila ada) 0755.
- Tema `~/.berries_tema` yang sah (ungu/biru/hijau/kuning/cyan/
  champagne/gold/mati) dipertahankan antar-upgrade; tema tidak sah
  dicadangkan lalu dibuat `ungu` 0600; belum ada dibuat `ungu` 0600.
- Verifikasi akhir: Perify native terpasang dapat dieksekusi, mode
  `sementara/` 0700, mode berkas data 0644, `br versi` berjalan.
- `pasang bangun-ulang` — pengganti `pasang_arm64.sh` untuk
  arsitektur host: membangun ulang `perify-v3`, `br-cli`, dan
  `berry-desugar` dari `arsitek-vu/` dengan Perify sebelum
  kompilasi (bootstrap sumber Perify sendiri adalah pengecualian
  yang dicatat), hash terikat, lalu uji singkat yang sama.

## Ekstensi VSCode

Ekstensi VSCode (`extension.js`, `package.json`,
`language-configuration.json`, grammar TextMate) **dihapus dari
paket inti**. VSCode mewajibkan ekstensi ditulis JavaScript/
TypeScript, jadi bagian itu memang tidak bisa menjadi `.vu` murni;
ia harus hidup sebagai paket terpisah di luar inti FULL VUE bila
masih diinginkan. Server LSP-nya sendiri sudah `.vu` native
(`bin/br-lsp-<arch>`, stdio), sehingga klien editor mana pun —
termasuk ekstensi VSCode terpisah — cukup menjalankan biner itu
langsung tanpa Python.

## Delegasi eksternal yang dipertahankan

Sama seperti implementasi lama, alat-alat ini mendelegasikan
primitif eksternal berikut; semua logika validasi, parsing, dan
kriptografi keystore berada di `.vu`:

- `openssl` — Ed25519 sign/verify dan sidik jari DER, RSA-2048 +
  sertifikat X.509, dan pemeriksaan keprimaan p/q
  (`openssl prime -checks 12`; Miller-Rabin bignum murni terlalu
  lambat di interpreter saat ini, jadi keprimaan didelegasikan ke
  alat yang sama yang membuat kuncinya).
- `tar` — membaca/menulis arsip `.vpkg` dan payload (daftar entri
  selalu divalidasi di `.vu` sebelum ekstrak).
- `curl` — `br pkg fetch` dengan `--proto` terkunci skema,
  redirect, timeout, dan batas ukuran yang sama.
- Compiler dan Perify native Vue-Lang sendiri.
- Unicorn hanya di host pengembangan x86_64 untuk cross-compile
  ARM64 dan emulasi uji; tidak ikut terpasang.

Perbedaan jujur dari versi lama: kunci PEM hasil dekripsi keystore
diserahkan ke openssl lewat berkas sementara 0600 di direktori
sementara privat lalu ditimpa nol dan dihapus, bukan lewat
`/dev/fd` seperti versi Python. Ini sedikit lebih lemah (berkas
sesaat di disk) dan dicatat apa adanya.

## Sisa jujur

- Biner ARM64 dibangun lewat cross-compile Unicorn di host x86_64
  dan diuji asap lewat emulasi untuk jalur logika murni; jalur
  delegasi shell (openssl/tar/curl) di bawah Unicorn tidak dapat
  berjalan karena execve/fork palsu. Verifikasi di Termux ARM64
  asli masih menunggu perangkat Gagahs.
- scrypt keystore native butuh ±3 detik (Python ±0,1 detik);
  benar secara kriptografi (vektor uji persis), hanya lambat.
- `tools/diagnostik.py`, `tools/vue_cache.py`, dan
  `tools/berries_pkg/br_ui.sh` masih ada — wilayah Bagian A/UI,
  tidak disentuh Bagian C.
- Hover LSP hanya simbol lokal seperti versi lama; belum ada
  completion/rename/references/semantic tokens.
- `br silang` dari host arm64 ke target x86_64 ditolak.
- Klaim keamanan dibatasi cakupan di atas; tidak ada klaim TLS
  atau keamanan menyeluruh dari Bagian C.

## Status biner dan penegasan 0 sumber bahasa lain (2026-12-30)

Kesembilan alat terkompilasi untuk **kedua** arsitektur dan lolos
Perify atas sumber `.vu`-nya:

| Biner | x86_64 | arm64 |
|---|---:|---:|
| `br-format` | 68.365 | 199.021 |
| `br-lsp` | 111.445 | 397.346 |
| `br-silang` | 86.750 | 266.449 |
| `br-registry` | 141.642 | 401.136 |
| `br-pkg` | 92.115 | 267.689 |
| `br-kunci-apk` | 72.605 | 199.230 |
| `br-tanda-apk` | 61.299 | 134.716 |
| `pasang` | 65.655 | 200.422 |
| `br-uji-alat` | 55.557 | 198.573 |

Uji terakhir di x86_64: `bin/br-uji-alat-x86_64` →
`SEMUA UJI ALAT LOLOS` (±7 detik), mencakup format, silang, LSP
(biner ada), pkg gen-keys/pack/install/dispatch, registry
keystore/indeks, kunci-apk, tanda-apk tanpa staging, dan
`pasang --help`. Protokol LSP juga diuji langsung
(initialize/didOpen/publishDiagnostics/shutdown/exit, rc 0).

Sumber bahasa lain di wilayah Bagian C **dihapus**: 
`tools/vue_format.py`, `tools/vue_lsp.py`,
`tools/berries_pkg/registry_lokal.py`, `tools/berries_pkg/br_pkg.sh`,
`tools/silang/silang.py`, `alat/buat_kunci_apk.py`,
`alat/tandatangani_apk_v2.sh`, `pasang_arm64.sh`,
`tools/vscode-vue-lang/` (seluruhnya), dan `__pycache__` di
`tools/` + `tools/berries_pkg/`. Tidak ada wrapper bahasa lain;
subcommand Berries memanggil biner native langsung. Berkas
`.hex` keluaran `br kunci-apk` adalah hasil generate runtime di
`sementara/`, bukan sumber paket.

Di luar wilayah Bagian C masih ada sumber
`.sh/.py/.c/.hex/.pyc` milik Bagian A/B, benchmark, dan test
runner (`bin/br-*.sh`, `bin/br-*.py`, `benchmark/*`, `uji/*`,
`bangun_arm64_termux.sh`, `test_live_viana.sh`,
`tools/diagnostik.py`, `tools/vue_cache.py`,
`tools/berries_pkg/br_ui.sh`). Bagian C tidak menyentuhnya sesuai
pembagian tugas; penghapusannya adalah pekerjaan pemilik wilayah
masing-masing agar paket inti mencapai 0 sumber bahasa lain.
