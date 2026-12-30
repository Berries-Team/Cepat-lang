# Kebijakan Keamanan Vue-Lang

## Model ancaman (jujur)

Vue-Lang adalah bahasa sistem **tepercaya penuh seperti C**: program Vue
yang tepercaya memang punya akses tingkat rendah (`mem::`, `sys::`, dll.).
Vue-Lang **bukan sandbox** untuk menjalankan kode pihak lain yang tak
tepercaya. Keamanan difokuskan pada:

- kebenaran compiler/runtime untuk program tepercaya,
- parser yang aman terhadap input tak tepercaya (berkas, jaringan, TLS/X.509),
- integritas build/package/signing, dan Perify di seluruh alur Berries
  (Perify tidak bisa dilewati lewat jalur resmi Berries).

## Batas yang diketahui

- TLS 1.3/X.509 cakupan terbatas: trust anchor eksplisit dari pemanggil,
  rantai RSA/ECDSA P-256/P-384/Ed25519, masa berlaku, BasicConstraints,
  KeyUsage, EKU serverAuth, SAN/hostname, CertificateVerify, SHA-384,
  HelloRetryRequest, PSK/resumption, KeyUpdate, trust store PEM ter-pin,
  dan CRL/OCSP issuer-signed fail-closed. CRL/OCSP tidak di-fetch dari
  jaringan, belum ada AES-256-GCM-SHA384 atau penawaran grup P-384, dan
  belum ada trust store bawaan — jangan sebut "TLS aman" tanpa batas
  tersebut (`BAGIAN-C-3.0.md`).
- ELF hasil bangun: static PIE, W^X terpisah, GNU_RELRO, NX stack, stack
  canary acak, CET x86_64, BTI/PAC ARM64.

## Melaporkan kerentanan

Jangan buka isu publik untuk kerentanan yang belum diperbaiki. Hubungi
pemelihara Viana Studio secara privat dengan: versi/arsitektur, langkah
reproduksi minimal, dampak, dan apakah Perify/build ikut terpengaruh.
Kami akan mengonfirmasi penerimaan, menilai, dan mengoordinasikan
perbaikan serta pengungkapan. (Alamat kontak privat final diisi
koordinator rilis: `[KONTAK-KEAMANAN: BELUM DIISI]`.)

## Untuk kontributor

Audit super ketat dipersilakan: parser input tak tepercaya, integritas
blueprint/cache/signing, dan jalur Perify adalah permukaan prioritas.
Perbaikan keamanan wajib disertai uji regresi dan tidak mengubah filosofi
bahasa sistem tepercaya penuh.
