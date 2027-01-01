# uji/macos — setara-jaringan macOS fase 17

`jaringan-fase17.vu` adalah contoh program setara-jaringan
(situs + jaringan) yang benar-benar bisa dibangun jadi Mach-O
ARM64 + x86_64 oleh subset `arsitek-vu/macho-alat.vu` saat
ini, dan `.github/workflows/macos-fase17.yml` mengujinya di
Mac asli (`macos-latest`): unduh raw `main` tanpa
`actions/checkout` (repo git SHA-256), `codesign --verify`
semua biner, jalan native dengan keluaran persis
`jaringan-fase17.expected`, angka dasar 100x tanpa klaim
rasio, x86_64 lewat Rosetta hanya bukti jalan
(`continue-on-error`). Biner `cherry-dunia-fase16-*` fase 16,
`cherry-fase15-*` fase 15, `stdlib-fase14-*` fase 14, dan
`br-halo-*`/`br-fib-*` fase 13 ikut diuji sebagai regresi.
Workflow baru bisa jalan sesudah berkas fase 17 ini ter-push
ke `main`, karena biner diunduh dari raw `main`.

## Yang dibuktikan program ini

Aritmetika inti situs/jaringan fase 17, atas entitas
deterministik hasil rumus (subset tidak punya daftar
`[...]` dan tidak punya operator bit):

- Rute situs: 128 permintaan, hash jalur
  `((i * 37 + 11) % 97) % 8` dipetakan ke 8 rute; rute 7
  tidak terdaftar (404), rute lain cocok. Hasil: 112 cocok
  (`rute-ok`), 16 kali 404, checksum rute 35704.
- Masking WebSocket: 256 byte muatan di-XOR kunci mask
  4 byte bergilir hasil rumus `(55 + (i % 4) * 195) % 256`
  (XOR 8 bit dihitung bit per bit sebagai fungsi pengguna,
  karena subset macho tidak punya operator bit), lalu
  di-XOR lagi. Hasil: 256/256 byte pulih persis
  (`ws-pulih`), checksum byte tersamar 32512 (`ws-sum`).
- Siaran (broadcast): 64 pesan disiarkan ke 32 klien selain
  pengirim; kiriman jatuh bila antrean klien penuh,
  dimodelkan `(klien + pesan) % 17 == 0`, byte per kiriman
  `32 + pesan % 40`. Hasil: 1868 terkirim (`siar-kirim`),
  116 jatuh (`siar-jatuh`), 90596 byte (`siar-byte`).
- Multiplayer otoritatif: 16 pemain, 60 tick server, posisi
  bentuk tertutup per (pemain, tick) di arena 120x120.
  Hasil: checksum snapshot x + y semua tick 113610
  (`mp-snap`), 6 pemain di zona x < 60 dan y < 60 pada tick
  terakhir (`mp-zona`).
- Rekaman TLS: 64 pesan teks biasa hasil rumus
  `200 + (i * 137) % 5000` byte dipecah jadi rekaman muatan
  maks 1024 byte; tiap rekaman di kawat menambah header 5 +
  tag 16 + tipe dalam 1 = 22 byte. Hasil: 183 rekaman
  (`tls-rekam`), 158018 byte di kawat (`tls-kawat`), 4026
  byte overhead (`tls-lebih`).
- Jaringan asli: dinyatakan `belum-didukung` apa adanya.

Pola keluaran hanya label literal + angka penutup baris lewat
helper `garis()` (`arus::cetak` + `arus::baris`), supaya
keluaran persis sama di host ELF (terverifikasi `br-x86_64
jalankan` di sandbox, rc=0, keluaran persis
`jaringan-fase17.expected`, dan cocok hitung ulang independen
di luar Vue-Lang) dan di Mach-O.

## Batas jujur subset macho saat ini

Subset `macho-alat.vu` hanya menerima `masukan <arus>` dan
`arus::baris`/`arus::cetak` (teks literal/variabel/parameter
dan angka), fungsi/rekursi, variabel angka/teks, `selama`,
`kalau`/`kalau tidak`, ekspresi angka. Terverifikasi ditolak
fail-closed di sandbox x86_64 fase 17 ini (`br-x86_64 bangun`
proyek macho yang sama dengan tambahan `masukan <jaringan>`,
rc=1, galat "modul <jaringan> tidak didukung subset macho
(hanya masukan <arus>)", `hasil/` kosong tanpa keluaran
parsial; sama persis untuk tambahan `masukan <situs>`).
Jadi modul jaringan/situs asli dan soket macOS belum
didukung subset macho; program ini menulis ulang
aritmetikanya sebagai fungsi pengguna murni, bukan
mengimpor `jaringan`/`situs`, bukan server macOS asli, dan
bukan runtime jaringan macOS. Ini bukti Mach-O hasil bangun
jalan native, bukan bukti server situs/jaringan jalan di
Mac.

- Mach-O hasil alat ini satu halaman `__TEXT` (`__text` +
  `__cstring`, prot r-x) tanpa memori tulis/`__DATA`, jadi
  tidak ada teks runtime, daftar `[...]`, bentuk, atau
  alokasi. Codegen hanya menerbitkan syscall Darwin `write`
  stdout + `exit`; tidak ada syscall soket/berkas/thread,
  jadi paritas soket, HTTP/WebSocket/TLS asli, dan server
  situs macOS belum ada.
- Batas ukuran satu halaman: kode+data <= 15.744 byte ARM64,
  <= 3.456 byte x86_64. Program ini: `__text` 4.100 +
  `__cstring` 180 byte ARM64; `__text` 3.274 + `__cstring`
  178 byte x86_64 = 3.452 byte (sisa 4 byte halaman x86_64 —
  versi pertama program ini 3.699 byte ditolak fail-closed,
  lalu diperkecil sampai muat).
- `br` sendiri belum jalan di Mac (ELF Linux); yang
  dibuktikan di Mac adalah Mach-O hasil bangun bertanda
  tangan ad-hoc sah dan jalan native. Benchmark native Intel
  belum ada (Rosetta hanya bukti jalan), dan angka waktu di
  workflow adalah angka dasar tanpa klaim rasio. Biner fase
  17 ini belum jalan di Mac asli; itu menunggu push isi ke
  `main` lalu workflow `macos-fase17` jalan. Jangan klaim
  hijau Mac asli sebelum Actions itu benar-benar jalan
  sesudah push.

## Bangun ulang biner

Biner dibangun Berries (Perify ketat) dari proyek sementara
backend `macho` arsitektur `ganda`, pola `contoh/macos-halo`,
dengan sumber `jaringan-fase17.vu` disalin sebagai
`utama.vu` dan `nama "jaringan_fase17"` di `berries.vue`
(ident tanda tangan), lalu `hasil/app-arm64`/
`hasil/app-x86_64` disalin ke
`uji/macos/jaringan-fase17-{arm64,x86_64}`. Perintah persis
di sandbox x86_64 (dari akar repo, proyek sementara di
`/tmp/macos-fase17-build` berisi `utama.vu` + `berries.vue`
backend `macho` arsitektur `ganda`):

```sh
cp uji/macos/jaringan-fase17.vu /tmp/macos-fase17-build/utama.vu
cd /tmp/macos-fase17-build && rm -rf hasil
~/workspace/vue-lang-fase17/bin/br-x86_64 bangun
cp hasil/app-arm64 ~/workspace/vue-lang-fase17/uji/macos/jaringan-fase17-arm64
cp hasil/app-x86_64 ~/workspace/vue-lang-fase17/uji/macos/jaringan-fase17-x86_64
```

Bangun ulang di direktori sementara baru dengan sumber dan
nama yang sama menghasilkan SHA-256 yang sama (terverifikasi
di sandbox x86_64, `cmp` identik):

- `jaringan-fase17-arm64` 16.672 byte, Mach-O 64-bit arm64,
  SHA-256
  `642f7a060fd7a9046f56ca5cb9eb66672dfbff8cda648deb4536a8d3dec14ae6`
- `jaringan-fase17-x86_64` 4.288 byte, Mach-O 64-bit x86_64,
  SHA-256
  `b558ebea2464f6e00d91c91030434332cfa23711c6a24f5785d05ac7199985a3`
