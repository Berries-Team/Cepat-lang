# Dokumentasi Vue-Lang — fungsi, alat, sintaks, pemakaian

Halaman ini **hanya** membahas fungsi, alat, sintaks, dan pemakaian.
Pembangunan/internal pengembangan Vue-Lang tidak dibahas di sini.
Katalog penangan di bawah adalah fungsi yang benar-benar dipakai di
`contoh/`, `uji/`, dan `stdlib/` Vue-Lang 3.3.0; yang ditandai ✓
dijalankan langsung di x86_64.

## Alat: Berries (`br`)

Berries adalah perkakas resmi Vue-Lang yang dipanggil dengan perintah
`br`. Perify adalah lapisan pemeriksaan keamanan yang menolak yang
melanggar aturan sebelum dijalankan, dan selalu aktif di alur Berries.
Di bawah ini lima perintah dasarnya; perintah `br` lain ada di bagian
alat resmi sesudahnya.

| Perintah | Fungsi |
| --- | --- |
| `br bangun` | Hanya di direktori proyek ber-`berries.vue` sah: Perify, kompilasi, bangun, uji, kunci SHA-256 |
| `br jalankan` | Jalankan hasil bangun proyek ini, atau satu berkas langsung `br jalankan halo.vu` tanpa `berries.vue` |
| `br daftar` | Isi `hasil/` dan checksum SHA-256 setelah bangun |
| `br warna [tema]` | Tema: `ungu`, `biru`, `hijau`, `kuning`, `cyan`, `champagne`, `gold`, `mati` (persisten antar-proses) |
| `br versi` | Versi, status mode, tema aktif, arsitektur |

`br bangun` hanya sah di direktori proyek yang punya `berries.vue` reguler
tidak kosong (bukan symlink/direktori); tanpa itu ditolak seketika dengan
pesan Indonesia, tidak membangun sembarang dan tidak pindah ke payload
toolchain di share. Payload toolchain tetap punya `berries.vue` sendiri.
Satu berkas bisa langsung jalan tanpa `berries.vue`: `br jalankan halo.vu`.
Format kunci proyek: lihat README
dan `contoh/halo-3.1/berries.vue`. Perify selalu aktif otomatis — tidak ada
blok `#perify`/`#modepembangunan`, dan `status` (`offline` default | `online`)
langsung di dalam `#identitas`.

## Sintaks ringkas

- Titik masuk `fu() hasil angka { ... balik 0 }`
- Fungsi `f nama(param: tipe) hasil tipe { ... }`, `hasil nol` tanpa nilai
- `masukan <modul>` / `masukan "berkas.vu"`; `x := nilai` membuat
  variabel baru (deklarasi), `x = nilai` mengisi ulang variabel yang
  sudah ada (penugasan ulang)
- `kalau (k) { } tidak kalau (k) { } lain { }` (bentuk lama
  `kalau tidak { }` tetap sah), `selama (k) { }`, `benar`/`salah`,
  `dan`/`atau`, `bukan operand` negasi logika
- `henti`/`lanjut` berdiri sendiri di dalam `selama` menghentikan
  loop terdekat / lanjut ke pemeriksaan kondisinya; di luar loop
  ditolak `VUE013`
- Gadai meminjamkan data untuk dibaca/diubah tanpa menyerahkan
  kepemilikannya: `gadai baca` / `gadai ubah` pada parameter dan
  argumen teks; aturan lengkapnya materi lanjutan
- Operator `+ - * / %`, perbandingan `== != < <= > >=`, konkatenasi teks `+`
- Escape literal teks `\n \t \r \\ \" \0` terurai menjadi byte asli
  di kedua arsitektur; escape lain ditolak compiler dan Perify
- Bentuk: `bentuk Nama { field: tipe }`, literal `Nama { field: nilai }`,
  `balik kurir nilai` untuk mengembalikan bentuk dari fungsi
- `kalau tidak` wajib diikuti blok kurawal; rantai tanpa kurawal
  ditolak dengan diagnostik `VUE012`

`untuk` dan `pilih` bukan sintaks Vue-Lang saat ini dan ditolak
fail-closed (`untuk` `VUE014`, `pilih` `VUE013`; pakai `selama`
dan rantai cabang). Batas lain yang belum terspesifikasi dicatat
jujur di [`SPESIFIKASI-BAHASA.md`](SPESIFIKASI-BAHASA.md).

## Katalog diagnostik

| Kode | Arti |
| --- | --- |
| `VUE001` | ukuran sumber melebihi batas 16 MiB |
| `VUE002` | escape teks tidak dikenal |
| `VUE003` | kedalaman blok melebihi batas 128 |
| `VUE004` | kurung kurawal penutup tanpa pembuka |
| `VUE005` | kedalaman kurung/ekspresi melebihi batas 256 |
| `VUE006` | kurung penutup tanpa pembuka |
| `VUE007` | literal desimal melebihi 15 digit berarti |
| `VUE008` | teks tidak ditutup tanda kutip |
| `VUE009` | kurung kurawal tidak seimbang |
| `VUE010` | kurung biasa tidak seimbang |
| `VUE011` | tipe nilai tidak cocok dengan konteksnya |
| `VUE012` | `tidak kalau`/`lain` bukan kelanjutan cabang `kalau` |
| `VUE013` | pernyataan atau kata kunci tidak dikenal/belum didukung |
| `VUE014` | `untuk` belum didukung |
| `VUE015` | nama fungsi atau medan tidak dikenal |
| `VUE016` | argumen atau nilai medan tidak sah |
| `VUE017` | konstruksi di luar irisan backend Mach-O |
| `VUE900` | ditolak Perify |

Diagnostik compiler membawa posisi berkas, baris, dan kolom beserta
saran berbahasa Indonesia. `VUE900` adalah penolakan Perify, bukan
galat sintaks, dan tidak membawa posisi palsu.

## Alat Vue resmi

Alat berikut adalah program `.vu` di repo; kompilasi dengan compiler
arsitekturmu lalu jalankan binernya dari akar repo:

Semua alat resmi adalah biner native hasil kompilasi sumber `.vu`
dan dipanggil lewat `br` (argumen dan kode keluar diteruskan):

| Perintah | Fungsi |
| --- | --- |
| `br format [--cek\|--tulis] <berkas.vu>` | Formatter (Perify wajib) |
| `br lsp` | Server bahasa editor stdio JSON-RPC |
| `br registry <sub>` | Registry lokal bertanda tangan Ed25519 |
| `br pkg <sub>` | Paket Berries bertanda tangan |
| `br silang <sub>` | Kompilasi silang x86_64/ARM64, binding FFI |
| `br kunci-apk` / `br tanda-apk` | Kunci dan penandatanganan APK |
| `br pasang` | Installer native dari home Termux |
| `benchmark/publik.vu` + `benchmark/ukur.vu` | Benchmark publik reproduksibel |
| `benchmark/jalankan.vu` | Runner benchmark native |

Sumber resmi Vue-Lang full `.vu` dan full Indo; satu-satunya
pengecualian yang diizinkan adalah `sh` untuk installer.

## Fungsi penangan bawaan (pemakaian terbukti di repo)

### `arus::` — keluaran/masukan
`baris(x)` ✓ cetak + baris baru · `cetak(x)` ✓ tanpa baris baru ·
`baca()` ✓ · `ambil_baris()` ✓ · `salah(x)` ✓ ke stderr · `kuras()` ✓

### `teks::` — teks
`panjang(gadai baca s)` ✓ · `byte_di(gadai baca s, i)` · `dari_byte(b)` ·
`dari_mem(ptr, panjang)` salin bulk byte memori mentah menjadi teks baru
(fail-closed teks kosong bila panjang nol/negatif, panjang di atas
268435456, ptr tidak kanonis/di bawah 4096, atau ptr+panjang meluap; ptr wajib sah
sepanjang panjang byte) · `potong(s, awal, akhir)` (lihat
`uji/tes_modul_lengkap.vu` + `.expected`)

### `larik::` / `koleksi::` — larik & koleksi
- `larik::baru(n)` ✓
- `larik::ubah(a, i, v)` ✓
- `larik::ambil(a, i)` ✓
- `larik::panjang(a)`
- `koleksi::daftar_baru`
- `koleksi::dorong`
- `koleksi::ambil`
- `koleksi::ubah`
- `koleksi::panjang`
- `koleksi::hapus_akhir`

### `berkas::` — berkas
`tulis(jalur, isi)` · `baca_teks(jalur)` · `baca(...)` · `hapus(jalur)` · `ganti_nama(lama, baru)` (atomik, hasil 0 atau -errno)

### `mem::` / `bit::` / `sys::` — tingkat rendah (program tepercaya)
`mem::alok/bebas/baca_u8/baca_u32/baca_u64/tulis_u8/tulis_u32/tulis_u64` ·
`bit::dan/atau/xatau/bukan/geser_kiri/geser_kanan` (nama Inggris lama `and/or/xor/not` hanya alias kompatibilitas, bukan jalur resmi) · `sys::panggil1/panggil3/panggil6`
Argumen menerima ekspresi penuh. Ini permukaan bahasa sistem tepercaya
penuh seperti C — bukan sandbox untuk kode pihak lain.

### `kripto::` — kriptografi
`sha256` · `acak_byte` · `banding_aman` · `sandi_heksa` (nama lama `hex_encode` hanya alias kompatibilitas) (dipakai luas di
`stdlib/kripto/` dan contoh uji kripto)

### `jaringan::` — jaringan
`sambung` · `server_buka` · `terima` · `kirim` · `baca` · `tutup` ·
`tunggu_siap` · `udp_buka` · `udp_sambung`
TLS 1.3 + autentikasi X.509 cakupan terbatas: trust anchor eksplisit,
rantai RSA/ECDSA P-256/P-384/Ed25519, masa berlaku, BasicConstraints,
KeyUsage, EKU serverAuth, SAN/hostname, CertificateVerify, SHA-384,
HelloRetryRequest, PSK/resumption, KeyUpdate, trust store PEM ter-pin,
CRL issuer-signed dan OCSP fail-closed tanpa fetch jaringan (issuer
langsung atau satu responder delegasi bersertifikat issuer, masih berlaku,
bukan CA, KeyUsage digitalSignature bila ada, EKU OCSPSigning + OCSP
NoCheck wajib); **belum** ada
trust store bawaan, AES-256-GCM-SHA384, atau penawaran grup P-384 —
jangan klaim "TLS aman" tanpa batas itu (lihat `../SECURITY.md`).

### `sistem::` / `matematika::` / `json::` / `waktu::`
`sistem::waktu_ms/arg_jumlah/arg_ambil/jalankan/buat_dir/ada_berkas` ·
`matematika::abs/min/max/klem/pangkat/akar` ·
`json::ambil_angka/ambil_teks` · `waktu::tidur_ms`

### `berry::` — UI Berry
Komponen yang dipakai di contoh UI: `kartu`, `dialog`, `daftar`, `chip`,
`badge`, `slider`, `sakelar`, `progres`, `header`, `toast`, `segment`,
`sheet`, `folder`, `lapisan`, `composer`, `tabbawah`, `tombol_cari`,
`menu_konteks`, `ubin_cc`. Lihat `stdlib/berry/` dan contoh UI.

## Pemakaian

- Pasang Termux & bangun pertama: README.
- Contoh yang terbukti jalan + cara menjalankannya: `../contoh/README.md`.
- Benchmark reproduksibel: `../benchmark/README.md`.
