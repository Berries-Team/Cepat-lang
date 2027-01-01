# Spesifikasi Bahasa Vue-Lang 3.3.0

Dokumen ini hanya mencatat perilaku yang **terbukti** dijalankan
(x86_64 native; ARM64 lewat compiler ARM64 yang dibangun dari sumber
yang sama dan diperiksa keluaran ELF-nya) atau dinyatakan eksplisit di
README. Yang belum terbukti ditandai **[BELUM TERSPESIFIKASI]** — jangan
dianggap janji bahasa sampai ada uji yang menguncinya.

## Filosofi (tetap)

Bahasa sistem tepercaya penuh seperti C: akses tingkat rendah tersedia
untuk program tepercaya. Keamanan difokuskan pada kebenaran
compiler/runtime, parser input tak tepercaya, integritas
build/package/signing, dan Perify di seluruh alur Berries. Target:
self-hosting penuh, 0 GC, tanpa LLVM.

## Struktur program

- Berkas sumber berekstensi `.vu`, komentar baris diawali `//`.
- Titik masuk: `fu() hasil angka { ... balik 0 }` — nilai `balik`
  menjadi kode keluar proses.
- Fungsi biasa: `f nama(param: tipe) hasil tipe { ... }`; `hasil nol`
  untuk fungsi tanpa nilai balik. Panggilan maju (forward call) dan
  rekursi bersama terbukti jalan di x86_64.
- Modul bawaan dimasukkan dengan `masukan <nama>` (mis. `<arus>`,
  `<teks>`, `<larik>`); berkas lokal dengan `masukan "jalur/relatif.vu"`
  lewat resolver Berries. Memasukkan berkas yang sama berulang kali
  cukup dimuat sekali. Jalur relatif dihitung dari akar proyek pada
  jalur Berries, bukan dari folder berkas.

## Tipe dan nilai (terbukti)

| Tipe | Literal / catatan |
| --- | --- |
| `angka` | bilangan bulat bertanda 64-bit; `7 / 2` = `3`, `7 % 3` = `1`, `0 - 5` = `-5` |
| `teks` | literal `"..."`; konkatenasi dengan `+` (`"halo" + " dunia"`) |
| `desimal` | f32; literal `1.5`, `.5`, paling banyak 15 digit berarti; campuran dengan `angka` ditolak, ubah eksplisit lewat `desimal::dari_angka`/`ke_angka` |
| `logika` | `benar`, `salah` (dipakai di `kalau (aktif)`) |
| `nol` | tipe hasil fungsi tanpa nilai |
| bentuk | `bentuk Nama { field: tipe ... }`, literal `Nama { field: nilai }` |

### Escape literal teks (terbukti 3.1, kedua arsitektur)

Escape yang sah hanya `\n` (10), `\t` (9), `\r` (13), `\\` (92),
`\"` (34), dan `\0` (0). Escape tak dikenal ditolak compiler dan
Perify. Perilaku ini terbukti di semua konteks yang diuji: assignment,
konkatenasi berantai, argumen fungsi, perbandingan literal, field
bentuk, penugasan ulang, tulis/baca berkas, dan pencetakan langsung
`arus::baris("a\tb")` menghasilkan byte tab asli (bukan dua karakter
`\` dan `t`). Uji pengunci: `uji/tes_escape_alias_teks.vu` dan
`uji/compiler/tes_bagian_d_3_1.vu`.

**[BELUM TERSPESIFIKASI]** overflow `angka` di semua operasi
(wrap vs trap) dan karakter/Unicode di luar byte pada inti bahasa;
modul `stdlib/data/unicode.vu` menangani UTF-8 secara eksplisit.

## Variabel, gadai, dan bentuk

- Deklarasi dengan inferensi: `nama := nilai`; penugasan ulang:
  `nama = nilai`.
- Parameter teks diteruskan dengan gadai: `f sapa(gadai baca pesan: teks)`
  dipanggil `sapa(gadai baca salam)`; `gadai ubah` untuk gadai yang
  boleh diubah. `gadai baca` yang sama boleh dibaca dua kali.
- Variabel bentuk terdaftar tipenya dari literal bentuk, dari
  panggilan fungsi hasil bentuk (`h := buat(7)` lalu `h.slot`), dari
  alias variabel bentuk (`h2 := h`), dan dari penugasan ulang ketiganya
  (terbukti 3.1 di kedua arsitektur).
- Fungsi hasil bentuk mengembalikan nilai dengan `balik kurir nilai`
  (terbukti 3.1 di kedua arsitektur; `balik nilai` biasa juga jalan
  untuk literal bentuk).
- **[BELUM TERSPESIFIKASI]** aturan aliasing/lifetime gadai secara
  formal, mutabilitas variabel, akses field langsung dari panggilan
  (`buat(7).slot` ditolak di x86_64), dan cakupan (scope) di luar yang
  terlihat di contoh.

## Kontrol alur (terbukti)

- Rantai cabang `kalau (kondisi) { ... } tidak kalau (kondisi)
  { ... } lain { ... }` — `tidak kalau` adalah kelanjutan cabang
  (else-if, boleh berulang sebanyak apa pun) dan `lain` cabang
  terakhir opsional. Hanya cabang pertama yang terpenuhi yang
  jalan; kondisi cabang sesudahnya tidak dievaluasi. Bentuk lama
  `kalau tidak { ... }` dan `kalau tidak kalau (kondisi) { ... }`
  tetap sah dengan arti yang sama. `tidak kalau`/`lain` yang
  berdiri sendiri, sesudah `lain`, atau tanpa blok kurawal ditolak
  fail-closed dengan diagnostik `VUE012`. Komentar boleh berada di
  antara kurawal tutup dan kelanjutannya. Terbukti kedua backend
  oleh `uji/compiler/tes_bagian_e_3_1.vu` (semua kombinasi a/b/c
  untuk `atau` dan `dan`, rantai 12 cabang, bersarang).
- `arus::baca_byte()` membaca satu byte stdin mentah (0–255, atau
  -1 saat EOF) untuk framing persis byte seperti LSP. Jangan
  dicampur dengan `arus::baca`/`arus::ambil_baris` dalam satu
  program; di ARM64 bentuk ini hanya di konteks penugasan, sama
  seperti `baca`/`ambil_baris` yang sudah ada.
- `selama (kondisi) { ... }` — terbukti menghitung jumlah 1..5 = 15.
- `henti` menghentikan `selama` terdekat yang melingkupinya dan
  `lanjut` melompat ke pemeriksaan kondisi `selama` terdekat
  (3.1 Bagian H, kedua backend). Keduanya wajib berdiri sendiri
  pada satu baris di dalam `selama`; di luar loop atau dengan
  argumen ditolak fail-closed `VUE013`. `lanjut` hanya kata kunci
  bila berdiri sendiri, jadi variabel lama bernama `lanjut`
  (`lanjut := 1`, `lanjut = 0`) tetap sah. Sebelumnya keduanya
  dilewati diam-diam tanpa efek.
- `bukan operand` adalah negasi logika (3.1 Bagian H, kedua
  backend): hasilnya `benar` bila operand nol/`salah` dan
  `salah` bila operand bukan nol. `bukan` mengikat operand
  perbandingan berikutnya lebih kuat daripada `dan`/`atau`, jadi
  `bukan a dan b` berarti `(bukan a) dan b` dan `bukan x == 5`
  berarti `bukan (x == 5)`. Berlaku di kondisi, penugasan,
  `balik`, dan argumen; `bukan bukan a` dan `bukan (a atau b)`
  sah. Operand kosong atau teks ditolak `VUE013`.
- Operator perbandingan `== != < <= > >=`, logika `dan` dan `atau`,
  aritmetika `+ - * / %`.
- `untuk`/for dan `pilih`/match **bukan bahasa Vue-Lang saat ini**
  (keputusan Bagian H): tidak ada sintaks resminya di spesifikasi,
  docs, atau kode lama, `pilih` dipakai sebagai nama variabel di
  kode lama, dan parser lama mengenal `pilihan` bukan `pilih`.
  Keduanya ditolak fail-closed di kedua backend (`untuk`
  `VUE014`, `pilih` `VUE013`), Perify,
  dan LSP — sebelumnya `untuk` men-segfault compiler x86_64 dan
  `pilih` gagal dengan diagnostik menyesatkan. Pakai `selama`
  dengan inisialisasi/langkah manual dan rantai
  `kalau`/`tidak kalau`/`lain`. Menambahkannya kelak butuh
  keputusan sintaks eksplisit lebih dulu, bukan tebakan compiler.
  `pilih` hanya ditolak pada pola blok `pilih (x) { ... }`, jadi
  variabel/panggilan lama bernama `pilih` tetap sah; `untuk`
  dicadangkan dan selalu ditolak sebagai pernyataan.

## Panggilan penangan bawaan

Bentuk `ruang::fungsi(argumen)`; argumen menerima ekspresi penuh untuk
`mem::`, `sys::`, `bit::`, `kripto::`, jaringan, dan sistem. Katalog
fungsi yang benar-benar dipakai di `contoh/`, `uji/`, `stdlib/` ada di
[`DOCS.md`](DOCS.md) — katalog itu daftar pemakaian, bukan jaminan
stabilitas API.

## Batas compiler yang diketahui

- Sumber maksimum 16 MiB (`VUE001`), kedalaman blok maksimum 128
  (`VUE003`), kedalaman kurung/ekspresi maksimum 256 (`VUE005`),
  escape tak dikenal `VUE002`, kelanjutan cabang yatim/sesudah
  `lain`/tanpa blok `VUE012`, pernyataan tak dikenal dan kata
  kunci Bagian H (`henti`/`lanjut` yatim, `bukan` tanpa operand
  logika, `pilih`) `VUE013`, `untuk` `VUE014`, nama tak dikenal
  `VUE015`, argumen/nilai medan tak sah `VUE016`.
  Kode diagnostik `VUE001`–`VUE017` dan `VUE900` (Perify) stabil dan berbahasa Indonesia
  dengan posisi berkas/baris/kolom dan saran.
- Perbandingan dan `dan`/`atau` tingkat teratas adalah nilai
  logika di penugasan, `balik`, dan argumen panggilan kedua
  arsitektur (Bagian F/G); sisa argumen yang tidak sah tetap
  ditolak `VUE016` fail-closed, bukan dibuang diam-diam.
- Tabel nama fungsi 65536 slot: program 9000 fungsi terbukti
  dikompilasi dan jalan di kedua arsitektur. Ribuan `kalau` berurutan
  (10000) dan 50000 pernyataan sederhana terbukti jalan di x86_64;
  10000 `kalau` juga terkompilasi ke ARM64.
- `dan`/`atau` tidak menjanjikan hubung singkat: x86_64 terbukti
  hubung singkat, ARM64 mengevaluasi kedua sisi. Jangan andalkan
  efek samping sisi kanan. Di ARM64 satu pernyataan per baris
  adalah gaya yang didukung; beberapa pernyataan dalam satu baris
  bisa tertelan pernyataan sebelumnya (batas lama, bukan khusus
  rantai cabang).
- Sisa jujur: satu fungsi dengan puluhan ribu pernyataan di ARM64
  masih bisa menghabiskan heap bump compiler dan segfault (teramati
  pada 60000 `arus::baris` dalam satu badan `kalau`; pada 30000 masih
  fail-closed karena jarak branch). Pecah fungsi besar menjadi
  beberapa fungsi.

## Full Vue

Alat resmi proyek ditulis dalam Vue. Fitur bahasa baru hanya masuk
spesifikasi ini bila disertai contoh/uji yang jalan dan dicatat di
`CHANGELOG.md`.
