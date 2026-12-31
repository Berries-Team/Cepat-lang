# uji/macos — setara-Cherry-dunia macOS fase 16

`cherry-dunia-fase16.vu` adalah contoh program
setara-Cherry-dunia yang benar-benar bisa dibangun jadi Mach-O
ARM64 + x86_64 oleh subset `arsitek-vu/macho-alat.vu` saat ini,
dan `.github/workflows/macos-fase16.yml` mengujinya di Mac asli
(`macos-latest`): unduh raw `main` tanpa `actions/checkout`
(repo git SHA-256), `codesign --verify`, jalan native dengan
keluaran persis `cherry-dunia-fase16.expected`, x86_64 lewat
Rosetta hanya bukti jalan. Biner `cherry-fase15-*` fase 15,
`stdlib-fase14-*` fase 14, dan `br-halo-*`/`br-fib-*` fase 13
ikut diuji sebagai regresi. Workflow baru bisa jalan sesudah
berkas fase 16 ini ter-push ke `main`, karena biner diunduh
dari raw `main`.

## Yang dibuktikan program ini

Aritmetika inti dunia Cherry, atas entitas deterministik hasil
rumus (subset tidak punya daftar `[...]`):

- Fisika: 96 benda, 48 langkah Euler semi-implisit, gravitasi
  -1/langkah, lantai y=0 restitusi 3/4. Hasil: 285 pantulan,
  jumlah y akhir 2011, jumlah |vy| akhir 289.
- Fluida SPH: 128 partikel, semua pasangan i<j, tetangga bila
  jarak kuadrat < 144 (radius 12), kerapatan kernel linear
  (144 - d2). Hasil: 793 pasangan tetangga, kerapatan 81552.
- Partikel emitter: 256 partikel balistik bentuk tertutup,
  umur t = i % 40, hidup bila t < 32. Hasil: 208 hidup, 201 di
  atas tanah, checksum posisi 74208.
- GLB + PBR: 64 simpul, penyangga posisi+normal+uv 32
  byte/simpul plus indeks 4 byte x 3 per segitiga (2 segitiga
  per simpul) = 3584 byte; bayangan milli dari dot
  normal-cahaya, kekasaran, dan F0 logam. Hasil: 29 simpul
  terang (dot > 500), checksum PBR 29158.
- Cherry asli: dinyatakan `belum-didukung` apa adanya.

Pola keluaran hanya label literal + angka penutup baris lewat
helper `garis()` (`arus::cetak` + `arus::baris`), supaya
keluaran persis sama di host ELF (terverifikasi `br-x86_64
jalankan` di sandbox, rc=0, keluaran persis
`cherry-dunia-fase16.expected`, dan cocok hitung ulang
independen di luar Vue-Lang) dan di Mach-O.

## Batas jujur subset macho saat ini

Subset `macho-alat.vu` hanya menerima `masukan <arus>` dan
`arus::baris`/`arus::cetak` (teks literal/variabel/parameter dan
angka), fungsi/rekursi, variabel angka/teks, `selama`,
`kalau`/`kalau tidak`, ekspresi angka. Terverifikasi ditolak
fail-closed di sandbox x86_64 fase 16 ini (`br-x86_64 bangun`
proyek macho dengan tambahan `masukan <cherry>`, rc=1, galat
"modul <cherry> tidak didukung subset macho (hanya masukan
<arus>)", `hasil/` kosong tanpa keluaran parsial). Jadi modul
Cherry/stdlib asli belum bisa dipakai di target macOS; program
ini menulis ulang aritmetikanya sebagai fungsi pengguna murni,
bukan mengimpor Cherry, dan bukan runtime Cherry macOS.

- Mach-O hasil alat ini satu halaman `__TEXT` (`__text` +
  `__cstring`, prot r-x) tanpa memori tulis/`__DATA`, jadi
  tidak ada teks runtime, daftar `[...]`, bentuk, atau alokasi.
  Codegen hanya menerbitkan syscall Darwin `write` stdout +
  `exit`; tidak ada syscall berkas/jaringan/thread, jadi
  paritas berkas, jaringan, TLS, dan rendering Cherry macOS
  belum ada.
- Batas ukuran satu halaman: kode+data <= 15.744 byte ARM64,
  <= 3.456 byte x86_64. Program ini: `__text` 4.024 +
  `__cstring` 301 byte ARM64; `__text` 3.151 + `__cstring` 299
  byte x86_64 (sisa 6 byte halaman x86_64 — versi pertama
  program ini 4.246 byte ditolak fail-closed, lalu diperkecil
  dengan helper `garis()` dan pemangkasan hitungan sampai
  muat).
- `br` sendiri belum jalan di Mac (ELF Linux); yang dibuktikan
  di Mac adalah Mach-O hasil bangun bertanda tangan ad-hoc sah
  dan jalan native. Benchmark native Intel belum ada (Rosetta
  hanya bukti jalan), dan angka waktu di workflow adalah angka
  dasar tanpa klaim rasio. Biner fase 16 ini belum jalan di Mac
  asli; itu menunggu push isi ke `main` lalu workflow
  `macos-fase16` jalan. Jangan klaim hijau Mac asli sebelum
  Actions itu benar-benar jalan sesudah push.

## Bangun ulang biner

Biner dibangun Berries (Perify ketat) dari proyek backend
`macho` arsitektur `ganda`, pola `contoh/macos-halo`, dengan
sumber `cherry-dunia-fase16.vu` sebagai `utama.vu` dan `nama
"cherry_dunia_fase16"` di `berries.vue` (ident tanda tangan),
lalu `hasil/app-arm64`/`hasil/app-x86_64` disalin ke
`uji/macos/cherry-dunia-fase16-{arm64,x86_64}`. Bangun ulang
dengan sumber dan nama yang sama menghasilkan SHA-256 yang
sama (terverifikasi di sandbox x86_64):

- `cherry-dunia-fase16-arm64` 16.676 byte, Mach-O 64-bit
  arm64, SHA-256
  `ad4c579c0ffac6469fc7f08036f7dd1fc49c9ed7ac1c171bd573394171f2b930`
- `cherry-dunia-fase16-x86_64` 4.292 byte, Mach-O 64-bit
  x86_64, SHA-256
  `57b455c3d97c446704a766dca5a6d2e8db61d7b2859cac8819a2ea21fc66dc49`
