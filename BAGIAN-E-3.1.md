# Bagian E Vue-Lang 3.1 — bug `tidak kalau`

Baseline salin dari `vue-lang-3.1-d` ke `vue-lang-3.1-e`. Pristine
3.0 dan pohon D tidak diubah. Filosofi/sintaks Indonesia
dipertahankan, Perify fail-closed, tidak menyalin Blood.

## Reproduksi (sebelum fix)

```vue
kalau (a) {
    arus::baris("A")
} tidak kalau (b atau c) {
    arus::baris("B")
}
```

- x86_64: `a=benar, b=c=benar` mencetak `A` **dan** `B`; rantai
  3 cabang + `lain` mencetak semua cabang. `tidak`/`lain` tidak
  dikenal dan dilewati diam-diam: `tidak kalau (...)` menjadi
  `kalau` bebas, `lain { }` menjadi blok bebas yang selalu jalan.
- ARM64: cabang `tidak kalau` tertelan pernyataan sebelumnya
  sehingga `B` tidak pernah tercetak. `tidak kalau`/`lain` yatim
  juga diterima diam-diam di kedua backend.
- Akar: kedua backend hanya mengenal kelanjutan lama
  `kalau tidak { }` (1521 pemakaian di pohon, dipertahankan).
  x86_64 di `compile_blok`, ARM64 di `emit_tutup_cf`; tidak ada
  jalur untuk `tidak kalau`/`lain`, dan kata tak dikenal jatuh ke
  jalur generik yang melewatinya (fail-open).
- Temuan terkait ARM64: loop utama compiler tidak melewati
  komentar `//` secara utuh; kata pertama komentar diproses
  sebagai pernyataan, jadi komentar diawali `tidak`/`lain`/`kalau`
  mengubah arti program. Diperbaiki di loop utama.

## Fix

- `arsitek-vu/elf-x86_64.vu` — `compile_blok`: rantai cabang
  iteratif `kalau` / `tidak kalau` (berulang) / `lain`, plus bentuk
  lama `kalau tidak { }` dan `kalau tidak kalau`. Tiap cabang yang
  selesai melompat ke akhir rantai; placeholder lompatan dirantai
  sebagai daftar tertaut di dalam kode sehingga rantai sepanjang
  apa pun tanpa rekursi/tumpukan tambahan. `tidak`/`lain` yatim
  ditolak `VUE012`.
- `arsitek-vu/elf-arm64.vu` — `emit_tutup_cf`: kelanjutan yang sama
  di kurawal tutup cabang; kepala daftar lompatan akhir disimpan
  di field `p2` entri kontrol yang sebelumnya kosong, jadi
  kedalaman tumpukan kontrol (maks 24) tidak bertambah per cabang.
  Komentar di antara kurawal tutup dan kelanjutan sah. Yatim
  ditolak `VUE012` di `proses_baris`; komentar dilewati utuh.
- Semantik: hanya cabang pertama yang terpenuhi jalan; kondisi
  cabang sesudahnya tidak dievaluasi (terbukti fungsi `efek` di
  regresi tidak terpanggil). `dan`/`atau` tidak menjanjikan hubung
  singkat: x86_64 hubung singkat, ARM64 mengevaluasi kedua sisi —
  dicatat di `docs/SPESIFIKASI-BAHASA.md`, jangan andalkan efek
  samping sisi kanan.
- Negatif fail-closed kedua backend, tanpa ELF keluaran: yatim
  `tidak kalau`, yatim `lain`, kelanjutan sesudah `lain`,
  `tidak kalau` tanpa blok, `tidak kalau` tanpa kurung kondisi —
  semua `VUE012` berbahasa Indonesia dengan posisi.

## Formatter/LSP Vue murni (tanpa Python)

- `tools/vue_format.vu` → `bin/vue-format-x86_64`/`-arm64`:
  indentasi `} tidak kalau (...) {`, `} lain {`, kelanjutan di
  baris sendiri; idempoten; Perify wajib sebelum dan sesudah
  `--tulis` (fail-closed, jalur divalidasi `validasi`).
- `tools/vue_lsp.vu` → `bin/vue-lsp-x86_64`/`-arm64`: LSP stdio
  JSON-RPC (initialize, didOpen/didChange/didSave/didClose,
  publishDiagnostics `VUE012` rantai cabang + kurawal + Perify
  saat buka/simpan, hover `tidak`/`lain`/kata kunci, formatting).
  Belum ada definition/documentSymbol/completion pada port ini.
- `tools/vue_format.py` dan `tools/vue_lsp.py` **dihapus**.
  Ekstensi VSCode kini menjalankan biner `bin/vue-lsp-*` (host
  `extension.js` tetap milik Bagian A untuk keputusan shim), dan
  grammar TextMate mengenal `lain`.
- Runtime baru `arus::baca_byte()` kedua backend (0–255, -1 EOF)
  untuk framing `Content-Length` persis byte; tanpa itu LSP Vue
  murni deadlock dengan klien asli karena body JSON tidak diakhiri
  newline. x86_64 membaca tepat 1 byte per syscall: buffer stdin
  `baca`/`ambil_baris` tumpang tindih tabel cache concat sehingga
  byte belum terbaca rusak oleh konkatenasi (terbukti korupsi).
  Jangan campur `baca_byte` dengan `baca`/`ambil_baris`; di ARM64
  hanya konteks penugasan, paritas `baca`/`ambil_baris`.

## Bukti

- Regresi `uji/compiler/tes_bagian_e_3_1.vu` (+`.expected`):
  semua kombinasi a/b/c untuk `atau` dan `dan`, bentuk lama,
  rantai 12 cabang + `lain`, bersarang, kondisi tak terpilih tidak
  dievaluasi, komentar antar cabang. Keluaran
  `TES_BAGIAN_E_3_1:ok` di x86_64 native dan ARM64 emulasi
  (dikompilasi compiler ARM-hosted di emulasi, dijalankan di
  emulasi). Regresi Bagian D tetap hijau x86_64.
- Self-host fixed-point: x86_64 gen2 = gen3
  (`85e40fc8…`), ARM64 gen1 = gen2 di emulasi Unicorn
  (`95340f44…`). Biner terpasang `bin/vue-elf64-x86_64` dan
  `bin/vue-elf64-arm64` adalah hasil tersebut.
- Formatter: `--tulis` lalu `--cek` bersih dan idempoten pada
  regresi dan contoh mentah `tidak kalau`/`lain`; LSP diuji
  harness JSON-RPC interaktif (initialize, diagnostik sah kosong,
  hover `tidak`/`lain`, formatting, diagnostik yatim `VUE012`,
  shutdown/exit rc 0). Biner ARM64 formatter/LSP terkompilasi;
  LSP ARM64 jalan sampai EOF di emulasi (emulator tidak memberi
  stdin dan tidak mendukung execve, jadi Perify-di-dalam-formatter
  dan framing ARM64 belum terbukti di emulasi — perlu Termux asli).
- Perify lolos pada `tools/vue_format.vu`, `tools/vue_lsp.vu`,
  regresi E; saran komentar pada kedua sumber compiler sama persis
  dengan baseline D (sudah ada sebelumnya, bukan regresi E).

## Sisa jujur / integrasi

- Paket inti 3.1 wajib 0 sumber bahasa lain: di pohon E masih ada
  64 berkas `.sh`/`.py`/`.js`/`.hex` di luar `sementara/`, semuanya
  milik Bagian A/B/C menurut `INVENTARIS-SISA-3.1.md` (pipeline,
  Perify audit, TLS/signing, test runner, diagnostik wrapper,
  cache/silang/registry, host VSCode, emulator ARM, pembanding
  benchmark). Bagian E menghapus formatter/LSP Python dan tidak
  meninggalkan pengenalan `tidak kalau` di Python; menghapus sisa
  milik A/B/C di cabang E akan merusak pipeline dan bertabrakan
  dengan port mereka saat integrasi. Nol akhir tercapai saat
  port A/B/C terintegrasi, bukan dengan penghapusan di E.
- ARM64 satu pernyataan per baris adalah batas lama: contoh bug
  satu baris penuh tetap bisa tertelan pernyataan sebelumnya di
  ARM64 (x86_64 menangani satu baris). Gaya kanonis formatter
  adalah satu pernyataan per baris.
- `br bangun` penuh (APK + suite) tidak dijalankan di Bagian E;
  bukti compiler adalah self-host + regresi kedua arsitektur.
  Uji Termux ARM64 asli masih menunggu perangkat Gagahs.
