<p align="center">
  <img src="assets/vue-logo.png" alt="Vue Lang" width="380">
</p>

# Vue Lang 2.2.0 (VDK 2.1)

Vue Lang adalah bahasa pemrograman sistem dan toolkit aplikasi native berbahasa Indonesia. Program Vue dikompilasi langsung menjadi biner Linux `x86_64` dan Android/Termux `ARM64`, dengan target **self-hosting penuh, 0 GC, dan tanpa LLVM**.

<p align="center">
  <img src="assets/berries-logo.png" alt="Berries" width="140">
</p>

## Status 2.2.0

- `br bangun` terverifikasi di Termux ARM64 asli: **76 berkas, 267 kasus VDK + 52 inti, offline, skor Perify 100/100**.
- Compiler `x86_64` dan `ARM64` self-host fixed-point gen2 = gen3.
- **Perify** ikut di build, test, package, blueprint/cache, signing, dan dispatch paket. Perify tidak bisa dilewati lewat jalur resmi Berries.
- Escape literal teks sama di kedua arsitektur: `\n`, `\t`, `\r`, `\\`, `\"`, dan `\0`. Escape tak dikenal ditolak.
- Aliasing konkatenasi teks diperbaiki; string bersama tidak tertimpa append in-place.
- Handler `mem::`, `sys::`, `bit::`, `kripto::`, jaringan, dan sistem menerima argumen ekspresi penuh.
- Tema warna Berries persisten antar-proses.
- Allocator memakai cache blok terbatas dan tetap 0 GC. Benchmark alloc 2.1.6 sekitar **119× lebih cepat** daripada 2.1.5 pada pengukuran x86_64 yang sama.
- TLS 1.3 mengautentikasi server sebelum data aplikasi: rantai X.509 ke trust anchor eksplisit, masa berlaku, BasicConstraints/pathlen, KeyUsage, EKU `serverAuth`, SAN/hostname, dan CertificateVerify RSA-PSS/ECDSA P-256/Ed25519.
- ELF x86_64 dan ARM64 adalah static PIE dengan W^X, RELRO, NX stack, stack canary, CET x86_64, dan BTI/PAC ARM64.

> Batas TLS: belum ada trust store bawaan atau CRL/OCSP, waktu tepercaya dari pemanggil, dan SHA-384/512 serta kurva selain P-256 belum didukung. Jangan klaim TLS aman tanpa batas ini.

## 5 Perintah Resmi Berries

| Perintah | Fungsi |
| --- | --- |
| `br bangun` | Perify, validasi `berries.vue`, kompilasi, bangun, uji, dan kunci SHA-256 |
| `br jalankan` | Jalankan program atau server hasil bangun sesuai `berries.vue` |
| `br daftar` | Tampilkan isi `hasil/` dan checksum SHA-256 setelah bangun |
| `br warna [tema]` | Atur tema: `ungu`, `biru`, `hijau`, `kuning`, `cyan`, `champagne`, `gold`, `mati` |
| `br versi` | Tampilkan versi, status mode, tema aktif, dan arsitektur |

## Pasang di Termux

Paket rilis Termux dipasang dari home Termux:

```sh
pkg install python unzip
cp ~/storage/downloads/Vue-Lang-Termux-2.2.0.zip ~/
cd ~
unzip -o Vue-Lang-Termux-2.2.0.zip
cd ~/Vue-Lang-Termux-2.2.0
sh install.sh
br versi
cd ~/vue-lang
br bangun
```

Hasil yang diharapkan:

```text
✓ hasil bangun · 76 berkas (267 kasus VDK + 52 inti) · offline · skor 100/100
```

## Kunci Proyek (`berries.vue`)

Tidak ada blok `#perify` maupun `#modepembangunan`: Perify selalu aktif otomatis di mana pun, dan `status` langsung berada di dalam `#identitas`.

```text
#identitas
    nama "vue_vdk"
    versi "2.1.0"
    jenis "apk"            // biner | server | pustaka | apk
    keterangan "Vue! VDK 2.1 murni native x86_64 dan arm64"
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

Vue Lang adalah bahasa sistem tepercaya penuh seperti C. Akses sistem tingkat rendah tetap tersedia untuk program tepercaya; keamanan difokuskan pada kebenaran compiler/runtime, parser input tak tepercaya, integritas build/package/signing, dan Perify di seluruh alur Berries.

## Hak Cipta & Lisensi

Copyright (C) 2026 Viana Studio. Lihat [`COPYRIGHT.md`](COPYRIGHT.md) dan [`LICENSE`](LICENSE).
