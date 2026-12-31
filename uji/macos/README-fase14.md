# uji/macos — paritas stdlib macOS fase 14

`stdlib-fase14.vu` adalah contoh program setara-stdlib yang
benar-benar bisa dibangun jadi Mach-O ARM64 + x86_64 oleh subset
`arsitek-vu/macho-alat.vu` saat ini, dan
`.github/workflows/macos-fase14.yml` mengujinya di Mac asli
(`macos-latest`): unduh raw `main` tanpa `actions/checkout`
(repo git SHA-256), `codesign --verify`, jalan native dengan
keluaran persis `stdlib-fase14.expected`, x86_64 lewat Rosetta
hanya bukti jalan. Biner `br-halo-*`/`br-fib-*` fase 13 ikut
diuji sebagai regresi.

## Yang dibuktikan program ini

- Teks: panjang, checksum djb2, dan huruf besar atas kata
  terkemas basis-128 ("Budi" -> kode 66, 85, 68, 73).
- JSON: urai angka desimal digit demi digit (21, -15), buat
  objek JSON dari nilai hasil urai, dan cek byte wajib-escape.
- Gambar: header PPM P3 2x2 dan kanal piksel gradien dihitung,
  jumlah piksel 1528.
- Berkas: dinyatakan `belum-didukung` apa adanya.

Pola keluaran hanya `arus::cetak(literal teks)` +
`arus::baris(...)` penutup baris, supaya keluaran persis sama
di host ELF dan di Mach-O (lihat celah di bawah).

## Batas jujur subset macho saat ini

Subset `macho-alat.vu` hanya menerima `masukan <arus>` dan
`arus::baris`/`arus::cetak` (teks literal/variabel/parameter dan
angka), fungsi/rekursi, variabel angka/teks, `selama`,
`kalau`/`kalau tidak`, ekspresi angka. Terverifikasi ditolak
fail-closed di sandbox x86_64 (`br bangun` proyek macho, rc=1,
tanpa keluaran):

- `masukan <json>`, `masukan <teks>`, `masukan <berkas>`,
  `masukan <gambar>` — "modul <...> tidak didukung subset
  macho (hanya masukan <arus>)". Jadi modul stdlib asli
  (termasuk `json::ambil_teks`/`json::ambil_angka` dan
  `berkas::baca` seperti `uji/tes_modul_json.vu`) belum bisa
  dipakai di target macOS; program ini menulis ulang logikanya
  sebagai fungsi pengguna murni, bukan mengimpor stdlib.
- `teks::panjang(...)` tanpa impor pun ditolak ("hanya
  arus::baris dan arus::cetak").
- Konkatenasi teks non-literal ditolak: Mach-O hasil alat ini
  satu halaman `__TEXT` (`__text` + `__cstring`, prot r-x)
  tanpa memori tulis/`__DATA`, jadi tidak ada teks runtime,
  daftar `[...]`, bentuk, atau alokasi. Codegen hanya
  menerbitkan syscall Darwin `write` stdout + `exit`; tidak
  ada syscall berkas/jaringan/thread, jadi paritas berkas,
  jaringan, dan TLS macOS belum ada.
- Batas ukuran satu halaman: kode+data <= 15.744 byte ARM64,
  <= 3.456 byte x86_64. Program ini: `__text` 3.464 +
  `__cstring` 224 byte ARM64; `__text` 2.805 + `__cstring` 220
  byte x86_64 (sisa 431 byte halaman x86_64).
- Celah paritas host yang ditemukan audit ini (bukan diperbaiki
  di sini): di host ELF x86_64 `arus::cetak(angka)` menambah
  newline dan `arus::baris()` kosong mencetak sisa nilai
  (teramati `3`), sedangkan subset macho tidak. Program ini
  menghindarinya; menyelaraskan semantik `arus` host vs macho
  adalah pekerjaan compiler inti.
- `br` sendiri belum jalan di Mac (ELF Linux); yang dibuktikan
  di Mac adalah Mach-O hasil bangun bertanda tangan ad-hoc sah
  dan jalan native. Benchmark native Intel belum ada (Rosetta
  hanya bukti jalan), dan angka waktu stdlib di workflow adalah
  angka dasar tanpa klaim rasio.

## Bangun ulang biner

Biner dibangun Berries (Perify ketat) dari proyek backend
`macho` arsitektur `ganda`, pola `contoh/macos-halo`, dengan
sumber `stdlib-fase14.vu` sebagai `utama.vu` dan `nama
"stdlib_fase14"` di `berries.vue` (ident tanda tangan), lalu
`hasil/app-arm64`/`hasil/app-x86_64` disalin ke
`uji/macos/stdlib-fase14-{arm64,x86_64}`. Bangun ulang dengan
sumber dan nama yang sama menghasilkan SHA-256 yang sama.
