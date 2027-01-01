# uji/macos — setara-Berry-Cair macOS fase 18

`berry-cair-fase18.vu` adalah contoh program
setara-Berry-Cair (berry + ui) yang benar-benar bisa
dibangun jadi Mach-O ARM64 + x86_64 oleh subset
`arsitek-vu/macho-alat.vu` saat ini, dan
`.github/workflows/macos-fase18.yml` mengujinya di Mac asli
(`macos-latest`): unduh raw `main` tanpa
`actions/checkout` (repo git SHA-256), `codesign --verify`
semua biner, jalan native dengan keluaran persis
`berry-cair-fase18.expected`, angka dasar 100x tanpa klaim
rasio, x86_64 lewat Rosetta hanya bukti jalan
(`continue-on-error`). Biner `jaringan-fase17-*` fase 17,
`cherry-dunia-fase16-*` fase 16, `cherry-fase15-*` fase 15,
`stdlib-fase14-*` fase 14, dan `br-halo-*`/`br-fib-*` fase
13 ikut diuji sebagai regresi. Workflow baru bisa jalan
sesudah berkas fase 18 ini ter-push ke `main`, karena biner
diunduh dari raw `main`.

## Yang dibuktikan program ini

Aritmetika inti Berry Cair fase 18, atas entitas
deterministik hasil rumus (subset tidak punya daftar
`[...]` dan tidak punya operator bit):

- Pegas liquid: posisi permil menuju target 1000 selama
  120 frame, kekakuan `(1000-x)/8`, redaman `v/4`. Hasil:
  posisi akhir 1004 (`pegas`), overshoot puncak 1283
  (`puncak`), frame setel pertama sesudah frame 10 dengan
  `995 < x < 1005` dan `v*v < 25` pada frame 42 (`setel`).
- Medan cairan: tiga gumpalan di (10,16), (20,12), (16,22)
  pada kisi 32x32, tiap gumpalan menyumbang
  `10000/(jarak2+40)`. Hasil: jumlah medan semua titik
  196917 (`medan`), 439 titik di dalam permukaan cair
  (medan > 180, `dalam`).
- Tepi kaca satu lintasan 64 sampel: buram latar kernel
  1-2-1 melingkar atas sinyal `(i*37)%251` berjumlah 7816
  (`buram`); bias refraksi tepi `24/(jarak_tepi+3)` (kuat
  di tepi, lemah di tengah) berjumlah 96 (`bias`); kilau
  spekular `200-(i-16)^2/4` bila positif berjumlah 6703
  (`kilau`); alpha kaca `(240*160 + latar*95)/255` dengan
  latar `(i*3)%256` berjumlah 11860 (`alpha`).
- Hit-test kapsul: 256 ketukan hasil rumus `(i*53)%220`,
  `(i*91)%140` diuji ke kotak x 20..180, y 40..100,
  jari-jari sudut 24 (jarak ke kotak dalam 44..156,
  64..76 tidak melewati 24). Hasil: 79 di dalam
  (`sentuh-ok`), 177 di luar (`luar`).
- Berry/ui asli: dinyatakan `belum-didukung` apa adanya.

Pola keluaran hanya label literal + angka penutup baris
lewat helper `garis()` (`arus::cetak` + `arus::baris`),
supaya keluaran persis sama di host ELF (terverifikasi
`br-x86_64 jalankan` di sandbox, rc=0, keluaran persis
`berry-cair-fase18.expected`, dan cocok hitung ulang
independen di luar Vue-Lang) dan di Mach-O.

## Batas jujur subset macho saat ini

Subset `macho-alat.vu` hanya menerima `masukan <arus>` dan
`arus::baris`/`arus::cetak` (teks literal/variabel/parameter
dan angka), fungsi/rekursi, variabel angka/teks, `selama`,
`kalau`/`kalau tidak`, ekspresi angka. Terverifikasi ditolak
fail-closed di sandbox x86_64 fase 18 ini (`br-x86_64 bangun`
proyek macho yang sama dengan tambahan `masukan <berry>`,
rc=1, galat "modul <berry> tidak didukung subset macho
(hanya masukan <arus>)", `hasil/` kosong tanpa keluaran
parsial; sama persis untuk tambahan `masukan <ui>`).
Jadi modul berry/ui asli dan jendela/render/GPU/sentuhan
macOS belum didukung subset macho; program ini menulis
ulang aritmetikanya sebagai fungsi pengguna murni, bukan
mengimpor `berry`/`ui`, bukan UI macOS asli, dan bukan
runtime berry/ui macOS. Ini bukti Mach-O hasil bangun jalan
native, bukan bukti Berry Cair jalan di Mac.

- Mach-O hasil alat ini satu halaman `__TEXT` (`__text` +
  `__cstring`, prot r-x) tanpa memori tulis/`__DATA`, jadi
  tidak ada teks runtime, daftar `[...]`, bentuk, atau
  alokasi. Codegen hanya menerbitkan syscall Darwin `write`
  stdout + `exit`; tidak ada syscall jendela/berkas/thread,
  jadi paritas jendela, render liquid glass, GPU, dan
  sentuhan macOS belum ada.
- Batas ukuran satu halaman: kode+data <= 15.744 byte
  ARM64, <= 3.456 byte x86_64. Program ini: `__text` 4.240
  + `__cstring` 121 byte ARM64; `__text` 3.291 +
  `__cstring` 119 byte x86_64 = 3.410 byte (sisa 46 byte
  halaman x86_64 — versi pertama program ini 3.884 byte dan
  versi kedua 3.512 byte ditolak fail-closed, lalu
  diperkecil sampai muat).
- `br` sendiri belum jalan di Mac (ELF Linux); yang
  dibuktikan di Mac adalah Mach-O hasil bangun bertanda
  tangan ad-hoc sah dan jalan native. Benchmark native
  Intel belum ada (Rosetta hanya bukti jalan), dan angka
  waktu di workflow adalah angka dasar tanpa klaim rasio.
  Biner fase 18 ini belum jalan di Mac asli; itu menunggu
  push isi ke `main` lalu workflow `macos-fase18` jalan.
  Jangan klaim hijau Mac asli sebelum Actions itu
  benar-benar jalan sesudah push.

## Bangun ulang biner

Biner dibangun Berries (Perify ketat) dari proyek sementara
backend `macho` arsitektur `ganda`, pola `contoh/macos-halo`,
dengan sumber `berry-cair-fase18.vu` disalin sebagai
`utama.vu` dan `nama "berry_cair_fase18"` di `berries.vue`
(ident tanda tangan), lalu `hasil/app-arm64`/
`hasil/app-x86_64` disalin ke
`uji/macos/berry-cair-fase18-{arm64,x86_64}`. Perintah
persis di sandbox x86_64 (dari akar repo, proyek sementara
di `/tmp/macos-fase18-build` berisi `utama.vu` +
`berries.vue` backend `macho` arsitektur `ganda`):

```sh
cp uji/macos/berry-cair-fase18.vu /tmp/macos-fase18-build/utama.vu
cd /tmp/macos-fase18-build && rm -rf hasil
~/workspace/vue-lang-fase18/bin/br-x86_64 bangun
cp hasil/app-arm64 ~/workspace/vue-lang-fase18/uji/macos/berry-cair-fase18-arm64
cp hasil/app-x86_64 ~/workspace/vue-lang-fase18/uji/macos/berry-cair-fase18-x86_64
```

Bangun ulang di direktori sementara baru dengan sumber dan
nama yang sama menghasilkan SHA-256 yang sama (terverifikasi
di sandbox x86_64, `cmp` identik):

- `berry-cair-fase18-arm64` 16.674 byte, Mach-O 64-bit
  arm64, SHA-256
  `4887898a959968e662ab7aea9a3788ce6accf960a134d90335fadfd1f664d4f4`
- `berry-cair-fase18-x86_64` 4.290 byte, Mach-O 64-bit
  x86_64, SHA-256
  `416ad54cc6b30cea5cf5d22a6225b7f75899c694aec117016073823208f6ad54`
