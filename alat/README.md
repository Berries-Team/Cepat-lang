# alat

Alat bantu pengembangan dan pembuatan kunci/paket, ditulis dalam Vue
(3.1 FULL VUE). Kompilasi berkas `.vu`-nya dengan compiler
arsitekturmu lalu jalankan binernya dari akar repo.

Hak cipta kode dan aset dilindungi (C) 2026 Viana Studio — lihat
[`COPYRIGHT.md`](../COPYRIGHT.md) di root repositori.

## Berkas

- `buat_kunci_apk.vu` — buat kunci RSA-2048, sertifikat X.509
  self-signed, dan SPKI untuk penandatangan APK v2. OpenSSL hanya
  membangkitkan kunci; validasi CRT/primalitas dan parameter
  Montgomery dilakukan di Vue. Menolak menimpa kunci lama kecuali
  `--timpa`, menolak symlink, keluaran mode 0600 di `sementara/`.
  Catatan jujur: validasi bignum di Vue butuh puluhan detik di x86_64
  dan lebih lama di Termux.
- `tandatangani_apk_v2.vu` — tandatangani APK staging
  (`gles-vk`/`gles`/`probe-v2`) dengan penandatangan native Vue,
  pin sidik jari sertifikat, Perify terikat hash, dan backup berkas
  hasil. Tanpa kunci di `sementara/` program keluar dengan kode 2
  dan panduan.
