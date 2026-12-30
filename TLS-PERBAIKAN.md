# Perbaikan TLS/Kripto — K-04, K-05, K-06, T-17, T-18, S-25

Arah bahasa dipertahankan: sistem tepercaya penuh seperti C, self-hosting,
0 GC, tanpa LLVM, tanpa sandbox baru, `sys::`/`mem::`/`sistem::jalankan`
tidak dihapus. CLI Berries tidak diubah. Perify ikut di semua alur uji:
harness uji menjalankan Perify guard penuh + Perify native tiap berkas +
Perify native hasil gabungan sebelum kompilasi, fail-closed, tanpa opsi
melewati Perify.

## Batas eksperimental (jujur, fail-closed)

Validasi rantai X.509 ke trust anchor, masa berlaku, EKU `serverAuth`,
SAN/hostname, dan verifikasi kriptografis CertificateVerify **belum**
tersedia (belum ada primitif Ed25519/ECDSA/RSA-PSS verify di stdlib
kripto). Karena itu TLS ini **belum boleh disebut TLS aman** dan belum
boleh membawa kredensial/data sensitif:

- `tls13_sesi_autentikasi_server` selalu mengembalikan -1 saat ini
  (setelah parse struktural Certificate/CertificateVerify + cek hostname)
  dan menandai sesi gagal.
- `tls13_sesi_boleh_data_aplikasi` selalu 0.
- `tls13_bungkus_data_aplikasi` / `tls13_buka_data_aplikasi` menolak
  sebelum data aplikasi diproses.
- Finished valid saja tidak mengautentikasi server.

## Diperbaiki

1. **X25519 (K-06)** — hasil all-zero/small-order ditolak constant-time,
   keluaran dinolkan, arena dinolkan; `tls13_rahasia_jabat_tangan` juga
   menolak DH nol (pertahanan berlapis).
2. **CSPRNG (K-06)** — `stdlib/kripto/csprng.vu` baru:
   `kripto_acak_isi` fail-closed dari primitif sistem
   `kripto::acak_byte` (getrandom), tanpa fallback deterministik;
   `kripto_kunci_ephemeral_x25519` dan
   `tls13_bangun_client_hello_aman` membuat random + ephemeral segar
   per handshake.
3. **Transkrip (K-05)** — API transkrip inkremental tanpa header
   rekaman, `tls13_hash_ch_sh`, dan transformasi sintetis
   HelloRetryRequest `message_hash`. `tls13_hash_dua_pesan` kini
   berbatas (total <= 24576) dan didokumentasikan wajib tanpa header.
4. **Key schedule (K-05)** — lengkap: Early -> Handshake ->
   `c/s hs traffic` -> Master -> `c/s ap traffic`, kunci/IV per arah.
   API lama `tls13_sesi_kunci_dari_dh` (satu kunci+IV kedua arah =
   nonce berulang) **ditutup fail-closed**: selalu -1 dan menolkan
   keluaran. Pengganti: `tls13_sesi_kunci_jabat_tangan` +
   `tls13_sesi_kunci_aplikasi` (struct 184 byte per fase).
5. **Rekaman/nonce (K-05, S-25)** — tipe dalam 21/22/23, state per arah
   dengan urutan monoton, replay/kegagalan AEAD mematikan state,
   kapasitas arena eksplisit, urutan negatif ditolak, `isi_out`
   dinolkan pada kegagalan.
6. **Finished/EE/Cert/CV (K-04 sebagian)** — verifikasi/bangun Finished
   dari traffic secret, EncryptedExtensions ketat, parser struktural
   Certificate/CertificateVerify, dan pembangun isi tanda tangan CV
   (130 byte) untuk verifier berikutnya.
7. **ServerHello (T-17)** — cipher wajib yang ditawarkan (0x1303),
   session id wajib echo kosong, HelloRetryRequest dan sentinel
   downgrade ditolak, ekstensi duplikat/tidak ditawarkan/trailing byte
   ditolak, versi rekaman 0x0303, pubkey nol ditolak. Hostname SNI
   divalidasi (label LDH, bukan IPv4).
8. **DER (S-25)** — panjang indefinite/non-minimal, tag multi-byte,
   offset negatif, dan isi melewati batas ditolak; cek null keluaran.
9. **HKDF/AEAD** — batas panjang SHA-256/AEAD anti-overflow/counter-wrap,
   `okm_len >= 1`, zeroisasi buffer sementara HKDF/HMAC.
10. **Contoh** — `contoh/uji_sesi_tls13` dan `contoh/uji_x25519`
    ditulis ulang mengimpor modul asli (sebelumnya salinan inline dan
    argumen X25519 tertukar sehingga DH-nya hampa). Contoh TLS lain
    (`uji_jabat_tangan_tls13`, `uji_selesai_tls13`, `uji_tls13_kunci`,
    `uji_tls_hkdf`, `uji_aead`, `uji_chacha20`, `uji_poly1305`) masih
    salinan inline lama dan **tidak** menguji patch ini; perlu
    regenerasi serupa.

## Perubahan perilaku

- `tls13_sesi_kunci_dari_dh` selalu gagal (disengaja, lihat di atas).
- `x25519_skalar` mengembalikan -1 untuk u small-order.
- ServerHello dengan cipher lain, session id tidak kosong, ekstensi
  asing/duplikat, HRR, atau versi rekaman 0x0301 ditolak.
- ClientHello menolak host tidak sah, random nol, dan pubkey nol.
- `hkdf_kembang` menolak `okm_len == 0`; AEAD menolak > 1 MiB.
- Kegagalan buka rekaman state mematikan state (sesi wajib ditutup).

## Verifikasi

`python3 uji/tls/jalankan_uji_tls.py` dari root: Perify guard penuh,
Perify native 15 berkas, invariant statis, resolver modul asli, Perify
hasil gabungan, kompilasi, eksekusi. Hasil: 48 cek
`tes_tls13_keamanan` lulus (`TLS13_KEAMANAN_OK`, vektor key schedule
dihitung independen dengan Python hashlib/hmac, vektor X25519
RFC 7748), contoh X25519 dan sesi eksperimental lulus.

## Sisa / blocker

- Verifier X.509 penuh (rantai, validity, EKU, SAN) + CertificateVerify
  kriptografis (Ed25519/ECDSA P-256/RSA-PSS) + trust anchor: belum ada;
  gerbang data aplikasi tetap tertutup sampai selesai dan lulus vektor
  RFC 8448 + interoperabilitas server asli.
- HelloRetryRequest ditolak (transkrip sintetisnya sudah ada).
- KeyUpdate, PSK/resumption, exporter, alert terenkripsi, fragmentasi
  handshake lintas rekaman: belum ada.
- `stdlib/sistem/acak_lcg.vu:rng_csprng_byte` lama masih partial-read
  dan arsitektur tak dikenal jatuh ke x86_64 (di luar area ini; jalur
  TLS kini memakai `kripto/csprng.vu`).
- Contoh TLS inline lama lain perlu regenerasi impor-modul.

## Addendum 2.2.0 (belum rilis)

Autentikasi server X.509/CertificateVerify yang di dokumen ini
dinyatakan belum tersedia kini terimplementasi di
`stdlib/jaringan/x509_verifikasi.vu` beserta verifier kripto baru
(`sha512.vu`, `bignum.vu`, `rsa_verifikasi.vu`, `p256_ecdsa.vu`,
`ed25519_verifikasi.vu`), dengan cakupan algoritma terbatas yang
dinyatakan jujur dan penolakan fail-closed di luarnya. Gerbang data
aplikasi hanya terbuka lewat `tls13_sesi_autentikasi_server_x509`
setelah Finished terverifikasi. Cakupan persis, keterbatasan
(trust store pemanggil, tanpa CRL/OCSP, tanpa SHA-384/P-384/PSS
rantai), dan pengujian vektor + interoperabilitas server TLS asli
ada di `TLS-X509-2.2.0.md`. Belum terverifikasi Termux ARM64 asli.
