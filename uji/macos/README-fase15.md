# uji/macos — setara-Cherry macOS fase 15

`cherry-fase15.vu` adalah contoh program setara-Cherry yang
benar-benar bisa dibangun jadi Mach-O ARM64 + x86_64 oleh subset
`arsitek-vu/macho-alat.vu` saat ini, dan
`.github/workflows/macos-fase15.yml` mengujinya di Mac asli
(`macos-latest`): unduh raw `main` tanpa `actions/checkout`
(repo git SHA-256), `codesign --verify`, jalan native dengan
keluaran persis `cherry-fase15.expected`, x86_64 lewat Rosetta
hanya bukti jalan. Biner `stdlib-fase14-*` fase 14 dan
`br-halo-*`/`br-fib-*` fase 13 ikut diuji sebagai regresi.
Workflow baru bisa jalan sesudah berkas fase 15 ini ter-push ke
`main`, karena biner diunduh dari raw `main`.

## Yang dibuktikan program ini

Aritmetika inti yang relevan dengan Cherry, atas 256 entitas
deterministik hasil rumus (subset tidak punya daftar `[...]`):

- Frustum culling: kamera di titik asal menghadap +z, dekat 1,
  jauh 100, bukaan `2*|x| <= z+r` dan `2*|y| <= z+r`, bola
  pembatas berjari-jari `r`. Hasil: 171 terlihat, 85 terbuang,
  jumlah indeks terlihat 21933.
- LOD dari jarak kuadrat: ambang 900/3600 memberi
  lod0/lod1/lod2 = 13/63/95, jumlah jarak kuadrat 789373.
- Instancing: entitas terlihat dikelompokkan per mesh
  (`i % 4` = 43/39/45/44), jadi 4 draw call instans lawan 171
  draw call tanpa instancing; checksum transform instans
  sederhana (skala 1..5 pada x digeser z) = 10426.
- Cherry asli: dinyatakan `belum-didukung` apa adanya.

Pola keluaran hanya `arus::cetak(literal teks)` +
`arus::baris(angka)` penutup baris, sama seperti
`stdlib-fase14.vu`, supaya keluaran persis sama di host ELF
(terverifikasi `br-x86_64 jalankan` di sandbox, rc=0, keluaran
persis `cherry-fase15.expected`) dan di Mach-O.

## Batas jujur subset macho saat ini

Subset `macho-alat.vu` hanya menerima `masukan <arus>` dan
`arus::baris`/`arus::cetak` (teks literal/variabel/parameter dan
angka), fungsi/rekursi, variabel angka/teks, `selama`,
`kalau`/`kalau tidak`, ekspresi angka. Terverifikasi ditolak
fail-closed di sandbox x86_64 fase 15 ini (`br-x86_64 bangun`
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
  <= 3.456 byte x86_64. Program ini: `__text` 3.752 +
  `__cstring` 271 byte ARM64; `__text` 3.084 + `__cstring` 269
  byte x86_64 (sisa 103 byte halaman x86_64).
- `br` sendiri belum jalan di Mac (ELF Linux); yang dibuktikan
  di Mac adalah Mach-O hasil bangun bertanda tangan ad-hoc sah
  dan jalan native. Benchmark native Intel belum ada (Rosetta
  hanya bukti jalan), dan angka waktu di workflow adalah angka
  dasar tanpa klaim rasio. Biner fase 15 ini belum jalan di Mac
  asli; itu menunggu push isi ke `main` lalu workflow
  `macos-fase15` jalan.

## Bangun ulang biner

Biner dibangun Berries (Perify ketat) dari proyek backend
`macho` arsitektur `ganda`, pola `contoh/macos-halo`, dengan
sumber `cherry-fase15.vu` sebagai `utama.vu` dan `nama
"cherry_fase15"` di `berries.vue` (ident tanda tangan), lalu
`hasil/app-arm64`/`hasil/app-x86_64` disalin ke
`uji/macos/cherry-fase15-{arm64,x86_64}`. Bangun ulang dengan
sumber dan nama yang sama menghasilkan SHA-256 yang sama
(terverifikasi di sandbox x86_64):

- `cherry-fase15-arm64` 16.670 byte, Mach-O 64-bit arm64,
  SHA-256 `ae02bfebfa690bb48507e1990a46d3bca2d197b989255001b2543a332ebb2931`
- `cherry-fase15-x86_64` 4.286 byte, Mach-O 64-bit x86_64,
  SHA-256 `6aa77daad18e97af43584046a403d78ddc0840ad624fe1d6db687851031444d5`
