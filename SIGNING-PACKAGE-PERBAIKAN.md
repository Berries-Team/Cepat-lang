# Batch signing + package/blueprint/symlink (K-07, T-01..T-04)

Filosofi dipertahankan: bahasa sistem tepercaya penuh, self-hosting, 0 GC,
tanpa LLVM, tanpa sandbox baru, `sys::`/`mem::`/`sistem::jalankan` tidak
dihapus, CLI Berries (perintah/tampilan) tidak diubah. Perify wajib di
semua alur yang disentuh dan diperkuat; tidak ada jalur build/package/
signing baru yang melewati Perify.

## Signing
- `arsitek-vu/vue-apk-sign-dyn.vu`: hex ketat (invalid ditolak, bukan 0),
  struktur kunci persis 9x256, validasi CRT (p!=q, top-bit, dp/dq/r2/r3/
  qinv konsisten), p*q dan e=65537 cocok SPKI, SPKI ada di sertifikat,
  self-verify anti-Bellcore (s1^e mod p, s2^e mod q, sig mod p/q)
  sebelum APK ditulis.
- `alat/buat_kunci_apk.py`: O_EXCL|O_NOFOLLOW, fchmod 0600, tolak
  overwrite/symlink (penggantian hanya `--timpa` eksplisit), validasi
  primalitas/CRT/modulus/e, sidik jari sertifikat dicetak untuk pin.
- `alat/tandatangani_apk_v2.sh` + pipeline: kunci reguler non-symlink
  0600, sidik jari tampil, `VDK_CERT_SHA256_PIN` wajib cocok bila dipasang
  (manual non-interaktif wajib pin atau `VDK_SIGN_YA=1`), Perify signer
  dengan hash terikat, keluaran lama dibuang, konfirmasi
  `VUE_DYN_SIGN_OK`, `apksigner verify` bila tersedia.

## Package (tools/berries_pkg/br_pkg.sh)
- Default repo HTTPS; HTTP/file hanya opt-in pengembangan eksplisit.
  curl `--proto/--proto-redir` sesuai skema, maks 3 redirect, batas
  ukuran, unduh ke temp acak.
- Pubkey terbundel jadi default dan di-pin sidik jari DER; override
  wajib `BERRIES_PUBKEY_SHA256`.
- Manifest baru memuat `dibuat`/`kedaluwarsa` bertanda tangan;
  kedaluwarsa/manifest lama ditolak (anti-replay).
- Install: staging acak 0700, Perify semua `.vu/.VU` (nama NUL-aman),
  `.sh` cek sintaks, biner/executable asing dan symlink ditolak,
  hash entry/manifest/pohon diikat ke registry.
- Dispatch: verifikasi ulang signature manifest + hash terikat sebelum
  entry dijalankan; paket lama tanpa hash wajib dipasang ulang.

## Blueprint/pipeline/sementara
- Katalog blueprint selalu diambil ulang via HTTPS (maks 1 MiB, redirect
  dibatasi), kolom opsional kedaluwarsa/versi anti-replay/anti-downgrade,
  cache hanya dipakai bila penanda SHA-256 cocok katalog segar dan lolos
  Perify; ekstraksi ke staging acak, zip dicek, batas unduhan 64 MiB.
- `sementara/` anti-symlink 0700, berkas tetap dicek symlink, Perify
  guard fail-closed (tidak lagi dilewati diam-diam), Perify per berkas
  untuk sumber biner/axml/pack/sign dengan hash terikat sebelum-sesudah.
- Set kunci signing parsial adalah error, bukan diam-diam unsigned.

## Perify diperkuat
- `bin/br-perify-v2.py`: komentar/string escape-aware, panggilan
  multi-line digabung, UTF-8/NUL ketat, gerbang blueprint mencakup
  `bp_cache`, pindai `.VU` case-insensitive, symlink/executable blueprint
  ditolak, cache hash atomik fail-closed dan terikat hash Perify,
  autofix sumber dimatikan di mode penuh (hash terikat).
- `bin/br-perify-guard.sh`: sintaks shell NUL-aman (`.SH` termasuk),
  target native ditambah axml/pack/sign, blueprint+bp_cache dipindai
  native, symlink sementara/biner ditolak, pin `BR_PERIFY_SHA256`.
- `pasang_arm64.sh`: Perify sebelum kompilasi (bootstrap perify-v3.vu
  pengecualian tercatat), hash terikat, anti-symlink.

## Test
`python3 uji/test_signing_package_keamanan.py` (5 test, semua lolos):
kunci overwrite/symlink, signer self-verify kriptografis + tamper hex/dp,
package install/dispatch/tamper/HTTP/biner/replay, Perify multi-line dan
bp_cache, default aman pipeline. Pipeline penuh + guard juga lolos di
salinan terisolasi (71 berkas, skor 100), termasuk signing dengan pin
benar dan penolakan pin salah.

## Sisa/blocker
- Kunci APK masih hex plaintext 0600 (belum keystore terenkripsi/HSM);
  passphrase butuh keputusan format/UX pemilik.
- Katalog blueprint belum bertanda tangan (hash dari katalog HTTPS yang
  sama); expiry/versi opsional sampai server menerbitkannya.
- Berkas `uji/*.vu` lama belum semuanya lolos Perify per-berkas
  (20/48 error di pemindai Python), jadi loop uji pipeline masih
  mengandalkan guard penuh + hash salinan; mengetatkannya butuh
  perbaikan berkas uji lama oleh integrator.
- `arsitek-vu/br-cli.vu` tidak disentuh (CLI/compiler area lain);
  jalur Perify di dalamnya perlu audit integrator.
- Server paket harus menyediakan HTTPS di host yang sama; paket lama
  tanpa expiry/hash wajib dikemas/dipasang ulang.
