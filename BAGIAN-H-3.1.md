# Bagian H Vue-Lang 3.1 — kata kunci `henti`/`lanjut`/`bukan`/`pilih`/`untuk`

Baseline salin dari `vue-lang-3.1-e` ke `vue-lang-3.1-h`. Pristine
3.0 dan pohon E tidak diubah. Filosofi/sintaks Indonesia
dipertahankan, Perify fail-closed, tidak menyalin Blood.

## Audit status resmi sebelum fix

| Kata | Bukti resmi lama | Perilaku lama terukur |
| --- | --- | --- |
| `henti` | tidak ada di spec/docs/kode/grammar | pernyataan bebas dilewati diam-diam: loop jalan terus (total 55, bukan 3) kedua backend |
| `lanjut` | spec: `lanjut`/`berhenti` **[BELUM TERSPESIFIKASI]**; dipakai sebagai nama variabel di `contoh/uji_vue20/22/23/27...` (`lanjut := 1`) | no-op diam-diam (total 15, bukan 12) kedua backend |
| `bukan` | spec: negasi unary belum, `bukan salah` gagal; kode lama `arsitek/komponen/rentang.vu` memakai `bukan layak` | galat kompilasi tanpa diagnostik jelas kedua backend |
| `pilih` | spec: `pilih`/match **[BELUM]**; tidak ada sintaks di mana pun; parser lama mengenal `pilihan` bukan `pilih`; `pilih` nama variabel di `arsitek-vu/native/grafis/inti/vdk_grafis_config.vu` | gagal `VUE012` menyesatkan (seolah soal `lain`) |
| `untuk` | spec/ROADMAP: **[BELUM]** jangan dipakai; hanya diklaim kata kunci di grammar VSCode + spasi formatter/LSP, tanpa sintaks pernah didefinisikan | **segfault compiler x86_64**; galat diam ARM64 |

## Keputusan

- `henti`/`lanjut`: didukung penuh kedua backend (perintah tugas).
  `henti` menghentikan `selama` terdekat, `lanjut` melompat ke
  pemeriksaan kondisi `selama` terdekat. Wajib berdiri sendiri
  pada satu baris di dalam `selama`. `lanjut` hanya kata kunci
  bila berdiri sendiri sehingga variabel lama `lanjut` tetap sah.
- `bukan`: didukung penuh kedua backend (kode lama memakainya).
  Negasi logika, mengikat operand perbandingan berikutnya lebih
  kuat daripada `dan`/`atau`: `bukan a dan b` = `(bukan a) dan b`,
  `bukan x == 5` = `bukan (x == 5)`. Kondisi, penugasan, `balik`,
  argumen, `bukan bukan a`, `bukan (a atau b)` sah. Operand
  kosong/teks ditolak.
- `pilih`/`untuk`: **ditolak fail-closed `VUE013`**, bukan bahasa
  saat ini. Tidak ada sintaks resmi untuk didukung tanpa mengarang
  desain bahasa; keputusan sintaksnya milik Gagahs. `pilih` hanya
  ditolak pada pola blok `pilih (x) { ... }` sehingga variabel/
  panggilan lama tetap sah; `untuk` dicadangkan. Alternatif resmi:
  `selama` manual dan rantai `kalau`/`tidak kalau`/`lain`.
- Semua penolakan di atas `VUE013` berbahasa Indonesia dengan
  posisi, tanpa ELF keluaran, tanpa crash/diam: yatim
  `henti`/`lanjut` (termasuk di dalam `kalau` tanpa loop),
  `henti` berargumen, `bukan` tanpa operand, `bukan` operand
  teks literal/variabel, `untuk` gaya C dan gaya `dalam`,
  `pilih` bersarang di loop — terverifikasi kedua backend.

## Implementasi

- `arsitek-vu/elf-x86_64.vu`: konteks loop di `KeadaanX64`
  (`henti_kepala` daftar tertaut placeholder di dalam kode seperti
  rantai akhir Bagian E, `lanjut_target`, `dalam_loop`), simpan/
  pulih per `selama` rekursif; `bukan` di `emit_cmp_val` +
  `emit_atom`; klaim pernyataan `henti`/`lanjut`/`untuk`/`pilih`
  di `compile_blok` dengan lewati blok yang ditolak.
- `arsitek-vu/elf-arm64.vu`: field `bh0..bh23` di akhir
  `KeadaanELF` (offset lama tidak bergeser) sebagai kepala rantai
  `henti` per entri tumpukan kontrol (maks 24 tidak bertambah);
  `lanjut` lompat langsung ke kepala loop entri tipe 1 terdekat;
  `bukan` membalik kode kondisi di `emit_banding_dasar` dan helper
  nilai `emit_bukan_nilai` sesudah `emit_banding_arm` (panggilan
  maju hasil-bentuk belum terdaftar di single-pass ARM64 — itu
  akar 10 galat self-compile pertama, bukan panggilan bersarang).
- Lexer (`arsitek-vu/lexer.vu`): klasifikasi `KataKunci:` resmi
  tanpa `untuk`/`pilih`. Parser (`arsitek-vu/parser.vu`): hitungan
  `henti`/`lanjut`/`bukan`, `untuk`/`pilih` dihitung galat
  `AST:galat-VUE013`.
- Perify: `perify-v3.vu` cek baru `cek_kata_kunci_h` fail-closed
  (untuk/pola pilih/henti-lanjut yatim, string/komentar disamarkan;
  0 positif palsu di 509 berkas `.vu` pohon); `perify-sec.vu`
  daftar kata kunci disamakan. Biner `bin/perify-v3-*` dibangun
  ulang + manifest `.source.sha256` diperbarui.
- Formatter/LSP Vue murni: spasi `bukan (`, hover
  `henti`/`lanjut`/`bukan`/`untuk`/`pilih`, diagnostik `VUE013`
  LSP (tumpukan blok kini menyimpan jenis `selama`), versi LSP
  `3.1-h`. Bug lama formatter `i <10` diperbaiki (`<` hanya tanpa
  spasi sesudah `masukan`); satu baris regresi E yang mengikuti
  gaya bug itu dikanoniskan. Grammar VSCode: `untuk` diganti
  `henti|lanjut|bukan`.
- Docs: `docs/SPESIFIKASI-BAHASA.md` (kontrol alur + `VUE013`),
  `docs/LEARN.md` (contoh `henti`/`lanjut`/`bukan` terverifikasi
  total 16 kedua backend), `docs/DOCS.md`, `ROADMAP.md`,
  `CHANGELOG.md`, README.

## Audit FULL INDO (sisa Inggris menghadap pengguna)

- Kata kunci/diagnostik resmi: semua Indonesia. Tidak ada dialek
  Inggris (`if`/`while`/`break`/`not` dsb tidak dikenal compiler).
  Pesan `VUE001`–`VUE013` Indonesia.
- API: alias Indonesia resmi ditambah kedua backend
  `bit::dan/atau/xatau/bukan` dan `kripto::sandi_heksa`
  (terverifikasi 8/14/6/-1 dan `6162` kedua backend); nama lama
  `bit::and/or/xor/not`, `kripto::hex_encode` tinggal alias
  kompatibilitas tersembunyi, docs hanya mengajarkan nama
  Indonesia. Judul docs diindonesiakan (Belajar/Dokumentasi/Alat/
  penangan); nama berkas `LEARN.md`/`DOCS.md` dipertahankan agar
  tautan tidak putus.
- Sisa yang **belum** diindonesiakan dan butuh keputusan
  koordinator/Gagahs, bukan diubah diam-diam di cabang H:
  alias CLI `--help`/`--version` di samping `bantuan`/`versi`
  (jalur resmi Berries sudah Indonesia), singkatan baku
  `mem::`/`sys::`/`json::`/`udp`/`sha256`, `matematika::abs/min/max`,
  istilah protokol LSP/JSON/ELF (standar eksternal), slogan
  `FULL VUE`, dan identifier internal/VDK berbahasa Inggris yang
  tidak menghadap pengguna bahasa.

## Bukti

- Regresi `uji/compiler/tes_bagian_h_3_1.vu` (+`.expected`):
  henti/lanjut dasar, gabungan, bersarang (hanya loop dalam),
  di cabang `tidak kalau`, variabel lama `lanjut`/`pilih`,
  `bukan` dasar/ganda/perbandingan/presedensi/grup/nilai/balik/
  gaya `rentang.vu`/kondisi `selama`. `TES_BAGIAN_H_3_1:ok`
  x86_64 native dan ARM64 emulasi. Regresi D dan E tetap hijau
  kedua backend; formatter `--cek` bersih pada regresi E dan H.
- Self-host fixed-point: x86_64 gen2 = gen3 (`23b0a5c2…`),
  ARM64 gen1 = gen2 di emulasi Unicorn (`431cb664…`, compiler
  ARM-hosted mengompilasi sumbernya sendiri di emulasi).
  Biner terpasang `bin/vue-elf64-x86_64`, `bin/vue-elf64-arm64`,
  `bin/vue-format-*`, `bin/vue-lsp-*`, `bin/perify-v3-*`.
- LSP harness JSON-RPC: diagnostik sah kosong, `VUE013` untuk
  `untuk`/`pilih`/henti yatim, hover kelima kata, shutdown rc 0.
- Perify terpasang: regresi H lolos; `pilih`/`untuk`/henti yatim
  ditolak rc 1. Saran/eror lama Perify pada sumber compiler dan
  `perify-v3.vu` sendiri sama dengan baseline E (sudah ada
  sebelumnya, bukan regresi H).

## Sisa jujur / integrasi

- `br bangun` penuh tidak dijalankan di Bagian H; bukti compiler
  adalah self-host + regresi kedua arsitektur. Uji Termux ARM64
  asli masih menunggu perangkat Gagahs.
- Program ARM64 tanpa literal teks sama sekali menghasilkan ELF
  yang tidak bisa dimuat emulator Unicorn `benchmark/armrun.py`
  (segmen RO ukuran 0 tumpang tindih RW; sudah ada sebelum H,
  bukan cacat ELF untuk kernel asli). Regresi H mempunyai literal
  teks sehingga terbukti di emulasi.
- Sisa non-Vue milik Bagian A/B/C tidak disentuh (lihat
  `INVENTARIS-SISA-3.1.md`); Bagian H tidak menambah berkas
  non-Vue.
