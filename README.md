<p align="center">
  <img src="assets/vue-logo.png" alt="Vue Lang" width="380">
</p>

# Vue Lang 3.2.3 — Berry Cair

Vue Lang adalah bahasa pemrograman sistem dan toolkit aplikasi native
berbahasa Indonesia. Program Vue dikompilasi langsung menjadi biner Linux
`x86_64` dan Android/Termux `ARM64`, dengan target **self-hosting penuh,
0 GC, dan tanpa LLVM**.

<p align="center">
  <img src="assets/berries-logo.png" alt="Berries" width="140">
</p>

> **3.2.3 BERRY CAIR FULL VUE FULL INDO** berarti alat resmi proyek ini ditulis
> dalam Vue (`.vu`), bukan shell/Python/JavaScript: paket inti berisi
> 1 berkas `install.sh` khusus installer atas izin Gagahs, 0 sumber `.py/.c/.cpp/.h/.js/.ts/.html/.css/.hex/.pyc/.frag/.glsl` lain dan
> 0 wrapper bahasa lain. Ekstensi VSCode dan emulator ARM64 host
> berada di luar paket inti; lihat
> [`INVENTARIS-SISA-3.1.md`](INVENTARIS-SISA-3.1.md). Verifikasi
> Termux ARM64 asli masih menunggu perangkatnya; jangan klaim hijau
> di perangkat asli sebelum `br bangun` dijalankan di sana.

## Berry Cair 3.2.3

UI bawaan Vue-Lang kini **Berry Cair**: material kaca cair untuk kontrol
mengambang (bilah tab pil + cari lingkaran, bilah atas kapsul, kartu,
menu, pemutar, panel kontrol), renderer CPU asli di
`stdlib/berry/cair.vu`, pembangkit shader Vulkan/GLES dari `.vu` di
`stdlib/berry/cair_shader.vu` dengan fallback CPU, sintaks deklaratif
`tema = berry::cair` full Indonesia. Lihat
[`docs/KITAB-BERRY-CAIR.md`](docs/KITAB-BERRY-CAIR.md),
[`docs/TOKEN-BERRY-CAIR.md`](docs/TOKEN-BERRY-CAIR.md), dan contoh
`contoh/berry_cair/utama.vu` (`br jalankan contoh/berry_cair/utama.vu`
merender tiga layar 390x844 ke PPM).

## Mulai belajar

- [`docs/LEARN.md`](docs/LEARN.md) — pengenalan → variabel → fungsi →
  percabangan → perulangan → teks/larik → proyek Berries.
- [`docs/DOCS.md`](docs/DOCS.md) — hanya fungsi, alat, sintaks, pemakaian.
- [`docs/SPESIFIKASI-BAHASA.md`](docs/SPESIFIKASI-BAHASA.md) — perilaku
  terbukti dan yang belum terspesifikasi.
- [`contoh/halo-3.1/`](contoh/halo-3.1/README.md) — contoh proyek terbukti
  `br bangun` + `br jalankan`; katalog contoh terverifikasi di
  [`contoh/README.md`](contoh/README.md).
- [`benchmark/README.md`](benchmark/README.md) — benchmark publik
  reproduksibel dalam Vue (`benchmark/publik.vu` + `benchmark/ukur.vu`).
- [`CONTRIBUTING.md`](CONTRIBUTING.md) · [`SECURITY.md`](SECURITY.md)

## Yang ada di 3.2.3

Renderer Android native diperbaiki total: `libvueapp.so` ARM64 dan
x86_64 kini memuat runtime NativeActivity nyata (lifecycle, jendela,
antrian masukan looper, sentuh), renderer CPU Berry Cair
framebuffer `ANativeWindow_lock/unlockAndPost`, font goresan sendiri,
tombol pil dan counter, serta konfigurasi dari `sumber/utama.vu` +
`sumber/app_warna.vu` pengguna. Backend yang aktif jujur **CPU**;
GLES/Vulkan belum diklaim sebelum binding nyata terhubung ke APK.
Paritas kedua ABI dibuktikan framebuffer identik pada simulasi host.
Perangkat fisik belum diuji untuk 3.2.3.


Perbaikan Termux: installer dan alat resmi tidak memakai `/tmp`; environment dibaca native, direktori sementara memakai `TMPDIR` sah atau `$HOME/.cache/vue-lang/sementara`, dan sumber paket ditemukan dari lokasi executable, dan segmen jalur berulang yang sah seperti `/data/data` Termux dipertahankan utuh, dan alias teks ARM64 hasil `teks::potong` tidak lagi tertimpa konkatenasi. Folder paket tetap di home setelah pemasangan.


- **Kata kunci `henti`/`lanjut`/`bukan` bekerja di kedua
  arsitektur** (Bagian H): `henti` menghentikan `selama`
  terdekat, `lanjut` ke pemeriksaan kondisi berikutnya, `bukan`
  negasi logika. `untuk`/`pilih` bukan sintaks Vue-Lang saat ini
  dan ditolak fail-closed (`untuk` `VUE014`, `pilih` `VUE013`). Uji:
  `uji/compiler/tes_bagian_h_3_1.vu`.

- **Compiler kedua arsitektur diperbaiki untuk program besar**: patch
  lompatan kini in-place (sebelumnya menyalin seluruh buffer kode pada
  setiap patch sampai heap bump habis dan compiler segfault pada ribuan
  `kalau`), tabel hash nama fungsi naik dari 8192 ke 65536 slot
  (program >8192 fungsi sebelumnya gagal tanpa diagnostik), variabel
  bentuk dari panggilan fungsi dan alias terdaftar tipenya di kedua
  arsitektur, `balik kurir nilai` didukung x86_64 seperti ARM64, dan
  rantai `kalau tidak kalau` tanpa kurawal ditolak fail-closed dengan
  diagnostik `VUE012` (sebelumnya rantai panjang bisa segfault).
  Self-host x86_64 fixed-point gen2 = gen3.
- **Escape literal teks terbukti sama di kedua arsitektur**: `\n`, `\t`,
  `\r`, `\\`, `\"`, `\0` terurai menjadi byte aslinya termasuk lewat
  `arus::baris("a\tb")`; escape tak dikenal ditolak compiler dan Perify.
  Uji: `uji/tes_escape_alias_teks.vu`, `uji/compiler/tes_bagian_d_3_1.vu`.
- **Semua alat native Vue**: Berries berwarna + pipeline/cache/
  diagnostik, Perify v4 + audit, runner uji/benchmark, formatter/
  LSP/registry/pkg/silang/kunci/tanda APK, dan installer `pasang`
  — semua `.vu` + biner x86_64/ARM64, dipanggil lewat `br`
  (`format`, `lsp`, `registry`, `pkg`, `silang`, `kunci-apk`,
  `tanda-apk`, `pasang` di samping 5 perintah resmi lama).
- **Diagnostik fail-closed** `VUE013`–`VUE016`, token bersama
  29 kata kunci, resolver `masukan "..."`, keluaran compiler
  atomik, dan perbandingan sebagai nilai kedua arsitektur.
- Dari 3.0: diagnostik compiler berbahasa Indonesia, cache incremental
  Berries, formatter/LSP dasar, konkurensi kooperatif, registry lokal
  bertanda tangan, stdlib aplikasi dan web full Vue, ray tracing CPU,
  TLS lanjutan, serta handle Android/JNI dasar.

## Status terbukti dan batas jujur

- Baseline 2.2.0 terverifikasi di Termux ARM64 asli: **76 berkas, 267
  kasus VDK + 52 inti, offline, skor Perify 100/100**. Paket 3.0
  terverifikasi `br bangun` x86_64 (77 berkas, 267 VDK + 53 inti, skor
  Perify 100/100) dan ARM64 emulasi. Verifikasi 3.1 di Termux ARM64
  asli masih menunggu perangkatnya.
- Bukti integrasi 3.1 di host x86_64 + emulasi ARM64: self-host
  fixed-point gen2 = gen3 kedua arsitektur, audit Perify
  `SUMMARY 43 2 1 0 0 100 0`, regresi compiler D/E/G/H lolos kedua
  arsitektur, korpus F 6/6 stdout sama x86_64/ARM64, runner
  `semua` **549 lolos / 0 gagal / 2 lewati** dan `br bangun` penuh
  hijau tanpa `python3` di PATH (54 berkas, 249 kasus VDK + 53
  inti, offline, skor Perify 100/100). Dua lewati adalah emulasi
  ARM64 host yang tidak diatur (`VUE_ARM_PYTHON`/`VUE_ARMRUN`),
  bukan kegagalan. Perbaikan sisa integrasi: validasi grafis per
  backend (CPU/GLES), inisialisasi layout tidak menimpa mode
  eksplisit, nama berkas kunci `br-pkg` di runner disamakan dengan
  kontrak `gen-keys`, dan ekspektasi uji VDK diselaraskan dengan
  semantik perbandingan-sebagai-nilai yang kini benar.
- **Perify** ikut di build, test, package, blueprint/cache, signing, dan
  dispatch paket. Perify tidak bisa dilewati lewat jalur resmi Berries.
- ELF: static PIE (ET_DYN), W^X terpisah, GNU_RELRO, NX stack, stack
  canary acak, CET x86_64, BTI/PAC ARM64.
- Allocator memakai cache blok terbatas dan tetap 0 GC.

> TLS 1.3 terautentikasi dalam cakupan terbatas: X.509 ke trust anchor
> eksplisit pemanggil, SAN/hostname, CertificateVerify, SHA-384,
> verifikasi ECDSA P-384, HelloRetryRequest, PSK/resumption, KeyUpdate,
> trust store PEM ter-pin, dan CRL/OCSP issuer-signed fail-closed.
> CRL/OCSP **tidak** di-fetch dari jaringan, dan belum ada
> AES-256-GCM-SHA384 atau penawaran grup P-384. Jangan klaim "TLS aman"
> tanpa batas itu. Lihat [`BAGIAN-C-3.0.md`](BAGIAN-C-3.0.md).

## 5 Perintah Resmi Berries

| Perintah | Fungsi |
| --- | --- |
| `br bangun` | Hanya di direktori proyek ber-`berries.vue` sah: Perify, kompilasi, bangun, uji, kunci SHA-256 |
| `br jalankan` | Jalankan hasil bangun proyek ini, atau satu berkas langsung: `br jalankan halo.vu` (tanpa `berries.vue`) |
| `br daftar` | Tampilkan isi `hasil/` dan checksum SHA-256 setelah bangun |
| `br warna [tema]` | Atur tema: `ungu`, `biru`, `hijau`, `kuning`, `cyan`, `champagne`, `gold`, `mati` |
| `br versi` | Tampilkan versi, status mode, tema aktif, dan arsitektur |

Bentuk CLI Berries ini dipertahankan apa adanya di 3.1.

## Pasang di Termux

Cara utama di Termux adalah paket `.deb` lokal `vuelang`:

```sh
cp ~/storage/downloads/vuelang_3.2.3_aarch64.deb ~/
cd ~
dpkg -i vuelang_3.2.3_aarch64.deb
br versi
cd ~/halo-vue
br bangun && br jalankan
```

Dari Zip, pasang dari home Termux dengan `install.sh` sederhana
(satu-satunya shell di paket, khusus installer) atau biner native
`bin/pasang-arm64`, tanpa Python dan tanpa `/tmp`:

```sh
cp ~/storage/downloads/Vue-Lang-Termux-3.2.3.zip ~/
cd ~
unzip -o Vue-Lang-Termux-3.2.3.zip
sh Vue-Lang-Termux-3.2.3/install.sh
br versi
cd ~/halo-vue
br bangun && br jalankan
```

Keduanya mencadangkan instalasi lama, menormalkan mode berkas,
mempertahankan tema Berries, dan folder paket tetap di home.
Installer juga membuat contoh proyek `~/halo-vue` (ber-`berries.vue`,
`utama.vu`, `halo.vu`) bila belum ada dan tidak menimpa yang lama;
bangunlah di direktori proyek seperti itu, bukan di payload
toolchain share. `br bangun` tanpa `berries.vue` sah di direktori
ini ditolak seketika, sedangkan `br jalankan halo.vu` langsung
jalan tanpa `berries.vue`.

## Kunci Proyek (`berries.vue`)

Tidak ada blok `#perify` maupun `#modepembangunan`: Perify selalu aktif
otomatis di mana pun, dan `status` langsung berada di dalam `#identitas`.

```text
#identitas
    nama "vue_vdk"
    versi "3.2.3"
    jenis "apk"            // biner | server | pustaka | apk
    keterangan "Vue! VDK native x86_64 dan arm64"
    penerbit "Viana Studio"
    status "offline"       // offline (default) | online

#ketergantungan
    bersihkan "tidak"      // iya | tidak (default: tidak)

#penguncian
    versi pasti
    pemeriksaan sidik

#pembangunan
    sumber "arsitek-vu/vue-apk-pack.vu"
    backend "elf64"
    arsitektur "ganda"     // x86_64 | arm64 | ganda
    grafis "auto"          // khusus apk: cpu | gles | vulkan | auto
    hasil "hasil"
```

## Filosofi

Vue Lang adalah bahasa sistem tepercaya penuh seperti C. Akses sistem
tingkat rendah tetap tersedia untuk program tepercaya; keamanan
difokuskan pada kebenaran compiler/runtime, parser input tak tepercaya,
integritas build/package/signing, dan Perify di seluruh alur Berries.

## Hak Cipta & Lisensi

Copyright (C) 2026 Viana Studio. Lihat [`COPYRIGHT.md`](COPYRIGHT.md)
dan [`LICENSE`](LICENSE).
