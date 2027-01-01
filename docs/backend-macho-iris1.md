# Backend Mach-O compiler penuh — irisan pertama

Dokumen ini adalah peta dan keputusan kontrak final irisan pertama
backend Mach-O compiler penuh Vue-Lang. Implementasi dan catatan ini
sengaja disimpan bersama agar tidak bercabang.

## Arah

- Sasaran adalah **compiler penuh** (`arsitek-vu/elf-arm64.vu` dan
  `arsitek-vu/elf-x86_64.vu`) yang menerbitkan Mach-O, bukan
  memperluas subset `arsitek-vu/macho-alat.vu`.
- Konsumen pertama kontrak backend adalah **Mach-O saja**.
- Jalur ELF lama tetap bawaan dan tidak dipindah pada irisan ini:
  tanpa berkas permintaan backend, kedua monolit berperilaku persis
  seperti sebelumnya dan menulis `sementara/v5_keluaran.elf`.

## Kontrak `sementara/backend-permintaan.txt`

Berries menulis berkas permintaan ini di direktori proyek pengguna,
lalu menjalankan compiler penuh arsitektur sasaran sebagai alat host.
Formatnya baris `kunci=nilai`:

```text
versi=1
backend=macho
arsitektur=arm64
sumber=sementara/v5_masukan.vu
keluaran=sementara/macho-keluaran-arm64
ident=nama-target
```

Untuk x86_64, `arsitektur=x86_64` dan
`keluaran=sementara/macho-keluaran-x86_64`.

Pagar kontrak:

- `backend` dan `arsitektur` hanya dari daftar dikenal
  (`macho`; `arm64` atau `x86_64`), dan arsitektur permintaan wajib
  cocok dengan monolit compiler yang menjalankannya.
- `sumber` hanya berkas gabungan sementara Berries
  `sementara/v5_masukan.vu`.
- `keluaran` hanya berkas sementara Mach-O
  `sementara/macho-keluaran-<arsitektur>` dan wajib cocok
  arsitekturnya.
- `ident` tersaring: 1–64 aksara huruf, angka, `_`, atau `-`.
- Berkas permintaan tidak boleh symlink; Berries memeriksanya
  sebelum menulis dan sebelum menjalankan alat.
- Kunci tidak dikenal ditolak. Kunci dobel ditolak. Kunci wajib
  yang hilang ditolak.
- `versi` selain `1` gagal tertutup.
- Permintaan tidak sah gagal tertutup: tidak jatuh ke ELF, tidak
  jatuh ke subset `macho-alat.vu`, dan tidak meninggalkan artefak
  parsial (keluaran Mach-O sementara dan keluaran ELF dihapus).
- Permintaan lama diinvalidasi sebelum kompilasi non-Mach-O dan
  sesudah alat Mach-O selesai, agar permintaan basi tidak pernah
  mengubah kompilasi berikutnya.

## Irisan fitur pertama

Hanya konstruksi berikut yang diterbitkan ke Mach-O:

- `masukan <arus>`
- satu `fu() hasil angka`
- variabel angka/logika sederhana, perbandingan, `dan`/`atau`/`bukan`
- aritmetika `+`, `-`, `*`
- percabangan resmi `kalau` / `tidak kalau` / `lain`
- `arus::baris("literal teks")`
- `balik` ekspresi angka/logika

Di luar itu — termasuk konkatenasi non-literal, larik/koleksi,
berkas, jaringan, TLS, thread, Berry, Cherry, fungsi `f`, perulangan,
pembagian/sisa bagi — ditolak gerbang fitur sebelum keluaran ditulis,
dengan diagnostik `VUE017` yang menyebut konstruksi atau modulnya.

Runtime Darwin irisan ini minimal: titik masuk `LC_MAIN`, tulis
literal dan baris baru ke stdout, lalu exit dengan kode `fu`.
Startup heap/arena/canary dan helper runtime Linux tidak diterbitkan.

## Batas jujur

- Kode dan data wajib muat satu halaman `__TEXT`: ARM64 16384 byte,
  x86_64 4096 byte, kode mulai offset 640. Lewat batas ditolak
  gagal tertutup, bukan dipotong. Memperluas `__TEXT` adalah
  pekerjaan irisan kedua.
- Bukti jalan native ARM64 dan x86_64 lewat Rosetta ada di workflow
  Mac; Rosetta bukan bukti Intel native dan tidak diklaim demikian.
- Cache Berries untuk sasaran ini memuat backend, arsitektur, graf
  sumber, dan sidik alat compiler penuh, sehingga cache subset lama
  tidak terpakai untuk compiler penuh.
