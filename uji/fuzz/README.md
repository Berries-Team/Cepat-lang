# Fuzz dasar Vue-Lang

Korpus benih di `corpus/` adalah berkas hex: sertifikat CA,
CRL, respons OCSP, HelloRetryRequest, NewSessionTicket, dan
bundel PEM trust store. Target membaca hex karena `berkas::baca`
berhenti pada byte NUL.

Jalankan:

```sh
python3 uji/fuzz/jalankan_fuzz.py --iterasi 300
```

Dua target dikompilasi sesudah Perify: `fuzz_target_tls.vu`
(DER X.509, CRL, OCSP, HRR, PSK ServerHello, NewSessionTicket,
KeyUpdate, trust store PEM) dan `fuzz_target_android_ffi.vu`
(tanda tangan JNI, nama kelas, header dan simbol ELF).
Mutasi deterministik dengan benih tetap. Crash, timeout, atau
keluaran tanpa penanda adalah kegagalan; masukan pemicu disimpan
ke `sementara/fuzz-gagal.hex`.

Ini fuzz dasar berbasis mutasi, bukan fuzzer cakupan.
