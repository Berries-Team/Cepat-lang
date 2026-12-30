# Vue-Lang 3.0 Bagian C

Bagian C menambahkan registry paket lokal, TLS lanjutan, registry
pegangan Android dan JNI dasar, serta cross-compile, FFI dasar,
debug info, dan fuzz corpus. Filosofi bahasa tidak berubah:
bahasa sistem tepercaya penuh, 0 GC, tanpa LLVM, CLI Berries lama
dipertahankan, dan Perify tidak pernah dilewati atau fail-open.

Dokumen ini menyatakan cakupan nyata dan batasnya. Yang tidak
tertulis sebagai terverifikasi berarti belum terverifikasi.

## 5. Registry lokal, lockfile, keystore

Alat: `tools/berries_pkg/registry_lokal.py` (Python stdlib saja,
tanpa jaringan).

- Indeks registry teks kanonis `berries-registry-1` ditandatangani
  Ed25519; verifikasi wajib pin SHA-256 DER kunci publik.
- Setiap entri mengikat nama, versi, nama berkas `.vpkg`, SHA-256
  paket, dan ukuran. Nama dan versi dibaca dari manifest di dalam
  paket, bukan ditebak dari nama berkas.
- Indeks mempunyai masa berlaku dan nomor urutan anti-rollback
  yang dapat disimpan di berkas state. Urutan mundur ditolak;
  urutan sama dengan hash indeks berbeda ditolak.
- Symlink di direktori registry ditolak.
- Lockfile `berries-lock-1` mengikat nama registry, urutan dan
  SHA-256 indeks, serta entri paket terpilih. Pemasangan dengan
  lockfile hanya memasang paket yang terkunci.
- `pasang-lokal` mendelegasikan pemasangan ke `br_pkg_install`
  resmi, sehingga verifikasi manifest bertanda tangan, hash
  terikat, dan Perify saat install dan dispatch tetap berlaku.
- Keystore `berries-keystore-1`: kunci privat Ed25519 terenkripsi
  ChaCha20-Poly1305 (RFC 8439) dengan kunci turunan scrypt
  n=32768, r=8, p=1; header menjadi AAD. Passphrase minimum
  12 byte, hanya dari environment, berkas passphrase, atau prompt
  tty, tidak pernah dari argumen CLI. Berkas dibuat eksklusif
  mode 0600 dan menolak menimpa atau symlink. Kunci hasil
  dekripsi hanya di memori dan diteruskan ke OpenSSL lewat
  `/dev/fd`.

Batas: registry ini lokal/offline; tidak ada protokol registry
jaringan baru. Keystore dasar ini bukan HSM dan tidak mempunyai
rotasi kunci otomatis.

## 9. TLS lanjutan

Modul baru:

- `stdlib/kripto/sha384.vu`: SHA-384, HMAC-SHA-384,
  HKDF-SHA-384, label TLS 1.3 SHA-384.
- `stdlib/kripto/p384_ecdsa.vu`: verifikasi ECDSA P-384/SHA-384.
- `stdlib/kripto/sha1.vu`: SHA-1 hanya untuk identitas CertID
  OCSP dan pencocokan lama; dilarang untuk tanda tangan,
  transkrip TLS, dan integritas paket.
- `stdlib/jaringan/tls13_lanjut.vu`: HelloRetryRequest,
  ClientHello kedua dengan cookie, PSK binder mode `psk_dhe_ke`,
  NewSessionTicket, PSK resumption, KeyUpdate, dan trust store
  konfigurasi PEM.
- `stdlib/jaringan/tls_pencabutan.vu`: verifikasi CRL dan OCSP.

Cakupan nyata:

- HRR hanya menerima cipher ChaCha20-Poly1305 SHA-256 (4867),
  grup x25519 (29), dan `supported_versions` 772. Cookie HRR
  diteruskan ke ClientHello kedua.
- PSK hanya mode `psk_dhe_ke`; PSK-only tidak ditawarkan.
  Ekstensi `pre_shared_key` selalu terakhir dan binder dihitung
  sesuai RFC 8446 pasal 4.2.11.2 untuk binder eksternal dan
  resumption. Early data/0-RTT tidak didukung dan tidak pernah
  ditawarkan.
- NewSessionTicket: lifetime lebih dari 7 hari ditolak;
  `max_early_data_size` hanya dicatat. Resumption master secret
  dan PSK resumption diturunkan dengan label RFC 8446.
- KeyUpdate menurunkan rahasia lalu lintas berikutnya dengan
  label `traffic upd`, membuat kunci dan IV baru, dan menolkan
  rahasia lama bila buffer berbeda.
- Trust store adalah bundel PEM yang dipasok eksplisit oleh
  pemanggil lewat konfigurasi. Tidak ada trust store bawaan dan
  tidak ada AIA fetching. Parser menolak teks non-spasi di luar
  blok, base64 longgar, DER duplikat, DER lebih dari 16384 byte,
  dan jumlah anchor di luar 1 sampai 64. Pin anchor memakai
  SHA-256 DER.
- CRL: DER ketat, issuer persis subject sertifikat issuer,
  issuer wajib CA, KeyUsage `cRLSign` wajib bila KeyUsage hadir,
  `thisUpdate` tidak dari masa depan, `nextUpdate` wajib ada dan
  segar, delta CRL dan Issuing Distribution Point ditolak,
  ekstensi kritis tak dikenal ditolak, tanda tangan diverifikasi
  sebelum status dipercaya. Batas 1 MiB dan 100000 entri.
- OCSP: hanya respons yang ditandatangani langsung oleh issuer.
  Responder terdelegasi belum didukung dan ditolak. Sertifikat
  tertanam hanya diterima bila tepat satu dan byte-identik
  dengan issuer. `responderID` byName dan byKey diperiksa.
  CertID menerima hash SHA-1 dan SHA-256; SHA-1 hanya identitas.
  Status good, revoked, dan unknown diurai. Pemanggil wajib
  menolak semua hasil selain 0 (baik).
- Algoritma tanda tangan CRL/OCSP sama seperti rantai X.509
  yang sudah ada: RSA SHA-256, ECDSA P-256 SHA-256, Ed25519.

Batas yang disengaja, jangan diklaim lebih:

- SHA-384 dan P-384 adalah primitif terverifikasi; ClientHello
  bawaan belum menawarkan `TLS_AES_256_GCM_SHA384` (0x1302)
  karena AES-GCM belum ada, dan belum menawarkan
  `ecdsa_secp384r1_sha384` (0x0503). Negosiasi TLS P-384 penuh
  belum ada.
- Tidak ada fetching CRL/OCSP lewat jaringan; keduanya dipasok
  pemanggil dari konfigurasi, berkas, atau stapling.
- Ini bukan klaim "TLS aman" umum. Cakupan autentikasi tetap
  seperti batas X.509 yang sudah ada ditambah trust store
  konfigurasi dan pencabutan di atas.

## 10. Android handle registry dan JNI dasar

- `stdlib/android/pegangan.vu`: registry handle id+generasi di
  buffer pemanggil, 0 GC, tanpa alokasi. Handle u64 memuat
  generasi 24 bit, indeks slot 24 bit, jenis objek, dan penanda.
  Slot yang dipakai ulang menaikkan generasi sehingga handle
  lama dan ABA ditolak; slot yang generasinya habis dipensiunkan
  permanen. Refcount, ganti nilai, lepas, dan bersihkan semua
  tersedia. Kapasitas 1 sampai 4096 slot.
- `stdlib/android/jni.vu`: validasi versi JNI, indeks dan offset
  `JNINativeInterface` 64-bit, validasi tabel fungsi dan
  `JNIEnv`, nama kelas internal, tanda tangan metode dan bidang,
  pengemasan `jvalue`, aturan pengecualian tertunda, dan
  pembukuan referensi lokal/global/lemah lewat registry handle.

Batas: registry tidak aman antar-utas; pemanggil wajib mengunci
dari luar atau memakai registry per utas. Modul JNI tidak
memanggil ART/JNI sungguhan; pemanggilan nyata membutuhkan FFI
dinamis ke `libart` yang belum ada pada runtime statis. Yang
terverifikasi adalah layout, tanda tangan, aturan pengecualian,
dan pembukuan referensi di host x86_64 dan emulasi ARM64, bukan
di perangkat Android atau Termux asli.

## 11. Cross-compile, FFI, debug info, fuzz

- `tools/silang/silang.py bangun`: target x86_64 atau arm64,
  gabung `masukan "..."` rekursif dengan penolakan siklus dan
  symlink, Perify selalu pada hasil gabungan dengan hash terikat,
  tanpa opsi bypass. Host x86_64 ke arm64 menjalankan compiler
  arm64 bawaan di emulasi Unicorn; host arm64 ke x86_64 ditolak
  jujur sebagai belum didukung. ELF hasil divalidasi: ELF64
  little-endian, mesin sesuai target, PT_LOAD tidak W+X.
- `--debug` menambahkan DWARF5 dasar: `.debug_abbrev`,
  `.debug_info`, `.debug_line`, `.debug_str`, `.symtab`,
  `.strtab`, `.shstrtab`, tanpa mengubah segmen yang dimuat.
  Peta baris hanya mengikat alamat masuk ke baris `fu()` dan
  akhir teks; belum ada peta per instruksi.
- `tools/silang/silang.py ffi-binding`: subset prototipe header
  C menjadi modul `.vu` berisi jumlah argumen, kode tipe, dan
  nama simbol. Variadic dan deklarasi tak didukung ditolak.
- `stdlib/sistem/ffi_abi.vu`: ukuran dan kesejajaran tipe skalar
  C x86_64 System V dan AArch64 AAPCS64, tata letak struct,
  rencana register argumen skalar, parser header ELF64 ketat,
  penolakan PT_LOAD W+X, konversi vaddr, dan pencarian simbol
  dinamis lewat `PT_DYNAMIC`, `DT_SYMTAB`, `DT_STRTAB`,
  `DT_HASH`, dan `DT_GNU_HASH`.
- Fuzz dasar: `uji/fuzz/jalankan_fuzz.py` dengan korpus benih
  hex di `uji/fuzz/corpus/` dan dua target pengurai. Mutasi
  deterministik; crash, timeout, atau keluaran tanpa penanda
  adalah kegagalan.

Batas: belum ada `dlopen` atau pemanggilan pointer fungsi;
runtime Vue-Lang adalah static PIE tanpa dynamic linker. Binding
FFI adalah fondasi ABI dan simbol, bukan FFI dinamis penuh.
Fuzz ini berbasis mutasi, bukan fuzzer cakupan.

## Menjalankan uji

```sh
python3 uji/bagian_c/jalankan_bagian_c.py
python3 uji/fuzz/jalankan_fuzz.py --iterasi 300
python3 uji/tls/jalankan_uji_tls.py
```

Harness Bagian C menjalankan Perify guard, Perify native berkas
baru, program uji .vu x86_64, registry/keystore/lockfile ujung
ke ujung termasuk uji negatif, silang dan DWARF, binding FFI,
lalu cross-compile arm64 dan emulasi Unicorn bila tersedia.
Gagal tertutup pada tahap mana pun.

Program uji .vu dipecah per bidang karena compiler x86_64
segfault pada program gabungan yang sangat besar (semua modul
TLS lama ditambah modul Bagian C dalam satu program). Modul per
bidang lulus; batas compiler itu sisa pekerjaan yang jujur dan
belum diperbaiki di Bagian C.

## Status verifikasi

- x86_64: program uji kripto384, TLS lanjut, trust store,
  pencabutan, Android/FFI, dan ELF simbol FFI lulus.
- Emulasi ARM64: harness menjalankan smoke representatif
  pegangan, JNI, dan FFI lewat Unicorn. Compiler arm64
  emulasi sangat lambat untuk program uji besar, jadi program
  TLS dan kripto penuh belum terverifikasi di emulasi ARM64.
  Komentar berkas baru dibersihkan dari kurung, titik, dan
  simbol yang mengganggu pengurai compiler arm64, variabel
  wajib dideklarasikan dengan :=, dan mem::bebas dipakai sebagai
  pernyataan karena bentuk penugasan menggantung compiler arm64
  emulasi.
- Termux/Android asli: belum diverifikasi untuk Bagian C.
- Interoperabilitas TLS melawan OpenSSL: fixture CRL/OCSP dibuat
  OpenSSL dan diverifikasi modul .vu; jabat tangan HRR/PSK/
  KeyUpdate melawan server OpenSSL belum diuji.
