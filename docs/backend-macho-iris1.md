# Backend Mach-O compiler penuh — irisan pertama dan kedua

Dokumen ini adalah peta dan keputusan kontrak final irisan pertama
backend Mach-O compiler penuh Vue-Lang, ditambah tata letak
multi-halaman irisan kedua. Implementasi dan catatan ini sengaja
disimpan bersama agar tidak bercabang.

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

## Tata letak multi-halaman (irisan kedua)

Irisan kedua murni tata letak: batas satu halaman `__TEXT` diangkat,
gerbang fitur irisan pertama tidak melebar.

- `__TEXT` multi-halaman: `vmsize` dan `filesize` dibulatkan ke
  kelipatan halaman arsitektur (ARM64 16384 byte, x86_64 4096 byte),
  kode mulai offset 640, `__text` lalu `__cstring` tepat sesudahnya.
- `__LINKEDIT` mulai tepat sesudah `__TEXT` (`fileoff` sama dengan
  ukuran `__TEXT`, `vmaddr` bergeser sejauh itu), berisi tanda
  tangan ad-hoc; `LC_CODE_SIGNATURE` menunjuk ke sana dan hash
  codesign mencakup seluruh `__TEXT` per potongan 4096 byte.
- `LC_MAIN` dan `MH_PIE` tidak berubah. Relokasi literal teks sudah
  relatif terhadap tata letak ini di kedua arsitektur (disp32 RIP
  di x86_64, ADRP+ADD di ARM64), jadi byte kode tidak berubah.
- Program kecil yang muat satu halaman mempertahankan tata letak
  lama persis, byte-per-byte.
- Fixture batas workflow: 800 `arus::baris` literal unik pola
  `batas-NNNN-aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa` di cabang pertama
  yang tidak diambil (`nilai := 2`), dihasilkan deterministik oleh
  harness workflow ke proyek sementara. Pada x86_64 terukur
  `__text` 19395 byte, `__cstring` 35225 byte, `__TEXT` 57344 byte
  (14 halaman 4096); asersi workflow mewajibkan `__text` dan
  `__cstring` masing-masing melewati 16384 byte di kedua
  arsitektur, `__TEXT` sejajar halaman, `__LINKEDIT` sesudah
  `__TEXT`, codesign sah, `MH_PIE`, stdout `cabang kedua`
  byte-persis, dan kode keluar 0 di Mac ARM64 native serta x86_64
  Rosetta.

## Batas jujur

- Belum ada `__DATA`/BSS, simbol, atau relokasi Mach-O; runtime
  tetap minimal irisan pertama dan konstruksi di luar gerbang
  fitur tetap ditolak fail-closed.
- Bukti jalan native ARM64 dan x86_64 lewat Rosetta ada di workflow
  Mac; Rosetta bukan bukti Intel native dan tidak diklaim demikian.
- Cache Berries untuk sasaran ini memuat backend, arsitektur, graf
  sumber, dan sidik alat compiler penuh, sehingga cache subset lama
  tidak terpakai untuk compiler penuh.
