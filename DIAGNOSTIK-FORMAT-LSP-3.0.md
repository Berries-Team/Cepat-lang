# Vue-Lang 3.0 Bagian A — Diagnostik, Cache Incremental, Formatter, LSP, Optimasi Codegen

Status: kerja di salinan `vue-lang-3.0-a` dari baseline 2.2.0. CLI resmi
Berries tetap 5 perintah (`bangun`, `jalankan`, `daftar`, `warna`,
`versi`). Perify ikut di mana-mana tanpa bypass. Filosofi sistem
tepercaya, self-host 0 GC tanpa LLVM tidak berubah.

## 1. Diagnostik compiler Indonesia

Format stabil kedua backend (`arsitek-vu/elf-x86_64.vu`,
`arsitek-vu/elf-arm64.vu`) dan wrapper (`bin/br-diagnostik.py`,
inti bersama `tools/diagnostik.py`):

```text
[VUE007] contoh/dasar/helo.vu:3:11: galat: literal desimal belum didukung
     3 |     x := 1.5
       |           ^
saran: Vue-Lang memakai angka bulat; tulis nilai bulat atau skala manual, misalnya sen.
```

| Kode | Arti |
| --- | --- |
| VUE001 | ukuran sumber melebihi batas 16 MiB |
| VUE002 | escape teks tidak dikenal |
| VUE003 | kedalaman blok melebihi batas 128 |
| VUE004 | kurung kurawal penutup tanpa pembuka |
| VUE005 | kedalaman kurung/ekspresi melebihi batas 256 |
| VUE006 | kurung penutup tanpa pembuka |
| VUE007 | literal desimal belum didukung |
| VUE008 | teks tidak ditutup dengan tanda kutip (posisi kutip pembuka) |
| VUE009 | kurung kurawal tidak seimbang |
| VUE010 | kurung biasa tidak seimbang |
| VUE011 | balik teks di fungsi hasil angka |
| VUE900 | ditolak Perify (wrapper/LSP/formatter) |

Backend hanya tahu `sementara/v5_masukan.vu`; wrapper memetakan ke
berkas asli (salinan diikat hash oleh pipeline), menambah cuplikan +
penanda, dan tetap membaca log lama `GALAT_SINTAKS:`/`GALAT_TIPE:`
(biner compiler lama) dengan posisi dari pindai sendiri. Pipeline
memanggil wrapper saat kompilasi cabang biner/server dan uji inti
gagal. VUE011 tingkat wrapper juga menangkap `fu()` yang belum
ditangkap backend.

Batas jujur: galat codegen lain yang hanya menaikkan penghitung
`k.galat` (mis. panggilan fungsi tak dikenal) belum berposisi/kode;
itu pekerjaan lanjutan, bukan diklaim selesai.

## 2. Cache incremental Berries

- `tools/vue_cache.py`: kunci = SHA-256 atas versi format, arsitektur,
  hash compiler, hash Perify, dan hash setiap modul graf
  `masukan "..."` transitif. Satu modul berubah → hanya target itu
  MISS. Manifest + hash ELF diverifikasi sebelum HIT; rusak/basi →
  MISS bangun ulang. Perify per modul sebelum HIT/simpan; bila Perify
  per-berkas menolak (lebih ketat dari guard proyek, mis. sebagian uji
  lama) cache tidak dipakai dan alur normal + guard Perify penuh yang
  memutuskan — bukan bypass.
- Pipeline cabang biner/server memakai jalur python (graf modul).
  Uji inti tanpa `masukan "..."` memakai jalur cepat shell
  (kunci hash sumber+compiler+Perify+arch, verifikasi `sha256sum`),
  karena spawn python per berkas terukur lebih lambat dari kompilasi
  berkas kecil. Uji yang membaca/menulis berkas luar atau jaringan
  tidak di-cache hasil ujinya.
- Cache di `sementara/cache_berries/` (700, ELF 700, manifest 600,
  symlink ditolak), boleh dihapus kapan pun.
- Batas jujur: integritas terhadap basi/rusak/tukar-isi, bukan melawan
  penyerang lokal yang menulis manifest+ELF sekaligus.

Benchmark `br bangun` x86_64 mesin ini (77 berkas, 267 VDK + 53 inti):
dingin 7,25 d; hangat 5,16 d / 5,06 d. Baseline 2.2.0 di salinan
terpisah (76 berkas): 5,55 d / 5,34 d. Jadi hangat sedikit lebih cepat
meski satu berkas uji lebih banyak; dingin lebih lambat karena
pengisian cache. Suite VDK belum di-cache.

## 3. Formatter resmi + LSP + VSCode

- `bin/vue-format-x86_64 [--cek|--tulis] berkas.vu` (ARM64:
  `bin/vue-format-arm64`), sumber `tools/vue_format.vu` Vue murni
  sejak 3.1 Bagian E — indentasi 4 spasi termasuk baris
  `} tidak kalau (...) {`, `} lain {`, dan kelanjutan di baris
  sendiri; spasi operator/koma/`::`; idempoten; isi teks/komentar
  tidak disentuh. Perify wajib lolos dulu; sesudah `--tulis` Perify
  ulang.
- `bin/vue-lsp-x86_64` (ARM64: `bin/vue-lsp-arm64`), sumber
  `tools/vue_lsp.vu` Vue murni sejak 3.1 Bagian E — LSP stdio
  JSON-RPC: initialize, didOpen/didChange (penuh)/didSave/didClose,
  publishDiagnostics (rantai cabang `VUE012` + kurawal + Perify
  saat buka/simpan), hover kata kunci termasuk `tidak`/`lain`,
  formatting. Belum ada completion/rename/references/semantic
  tokens/definition/documentSymbol pada port Vue ini.
- `tools/vscode-vue-lang/` — ekstensi VSCode tanpa dependensi npm:
  grammar TextMate, language configuration, klien LSP minimal stdio.
  Pasang manual: salin folder ke `~/.vscode/extensions/` atau
  `code --extensionDevelopmentPath=tools/vscode-vue-lang`, atur
  `vueLang.root` bila workspace bukan root repo. Belum dipaketkan
  .vsix dan belum diuji di VSCode asli.

## 4. Optimasi codegen terukur aman

x86_64 (`elf-x86_64.vu`): imm negatif imm32 `mov r64,imm32` (7 B,
bukan movabs 10 B) untuk rax/rdi; `add/sub reg,1` → `inc/dec`;
`cmp reg,0` → `test reg,reg`; kali pangkat dua kecil → `shl`;
kali −1 → `neg`. ARM64 (`elf-arm64.vu`): `emit_mov_imm64` nilai
negatif kecil satu instruksi `movn` (sebelumnya jalur movz/movk tidak
menangani negatif), potongan 16-bit nol dilewati, negatif besar
fail-closed menaikkan `galat` alih-alih emit salah.

Catatan `inc/dec`: tidak mengubah CF; pemanggilnya peephole
pernyataan dan perbandingan berikutnya selalu emit `cmp` sendiri.
Regresi `uji/tes_codegen_opt.vu` + `.expected` lolos di compiler lama
dan baru.

Benchmark median 7×, compiler baseline vs gen2 baru, keluaran sama
persis semua mode (detail `benchmark/hasil-3.0-a.csv`): loop −2,1%,
loopdep −0,8%, fib −2,9%, hash +0,2%, array +4,0%, alloc +1,4%,
string +0,1%, startup +10,8% (0,28→0,31 ms, derau proses). Ukuran ELF
sama (padding halaman). Klaim jujur: loop/fib sedikit lebih cepat,
mode lain dalam derau; bukan lompatan besar.

## Verifikasi

- Self-host x86_64: gen1 dari biner terpasang, gen2 = gen3
  (fixed-point, `cmp` identik). Biner `bin/` tidak diganti di diff ini;
  rilis perlu rebuild biner dari sumber baru.
- `br bangun` x86_64: 77 berkas (267 kasus VDK + 53 inti), offline,
  skor Perify 100/100, dingin dan hangat.
- `python3 uji/tes_bagian_a.py`: 35 lolos (diagnostik, formatter,
  LSP, cache termasuk integritas ELF rusak → MISS).
- ARM64: tidak ada qemu/unicorn di mesin ini, jadi biner ARM64 tidak
  dibangun/dijalankan ulang. Sumber ARM64 lolos Perify dan perubahan
  cermin x86; wajib rebuild + uji di Termux ARM64 asli
  (`bangun_arm64_termux.sh`) sebelum klaim rilis.
