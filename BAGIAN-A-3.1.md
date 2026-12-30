# Bagian A Vue-Lang 3.1 — UI Berries native

Salinan kerja `vue-lang-3.1-a` dari baseline `vue-lang-3.0` (pristine tidak
diubah). Filosofi tetap: bahasa sistem tepercaya penuh, Perify fail-closed
di mana-mana, CLI Berries tetap 5 perintah dengan bentuk lama
(`bangun`, `jalankan`, `daftar`, `warna`, `versi`), self-hosting 0 GC
tanpa LLVM, tidak ada kode/desain dari bahasa Blood.

## Yang diport ke .vu native

| Lama | Baru |
| --- | --- |
| `bin/br` (shell) | `arsitek-vu/br-cli.vu` |
| `bin/br-ui.sh` | `arsitek-vu/br-ui.vu` |
| `bin/br-pipeline.sh` | `arsitek-vu/br-pipeline.vu` |
| `bin/br-perify-guard.sh` (orkestrasi) | `pipe_guard` di `arsitek-vu/br-pipeline.vu` |
| `tools/vue_cache.py` | `arsitek-vu/br-cache.vu` |
| `tools/diagnostik.py` + `bin/br-diagnostik.py` | `arsitek-vu/br-diagnostik.vu` |
| (baru) lapisan syscall | `arsitek-vu/br-sistem.vu` |

Berkas shell/Python lama di jalur resmi dihapus: `bin/br`,
`bin/br-pipeline.sh`, `bin/br-ui.sh`, `bin/br-perify-guard.sh`,
`bin/br-diagnostik.py`. Tidak ada shell di jalur resmi Bagian A:
proses anak dijalankan dengan fork/clone + execve + wait4 langsung
(tanpa `sistem::jalankan`), lingkungan dibaca dari `/proc/self/environ`,
TTY/lebar terminal lewat ioctl, tema dari `$HOME/.berries_tema`.

Catatan jujur: `tools/vue_cache.py` dan `tools/diagnostik.py` **masih ada**
karena diimpor formatter/LSP (`tools/vue_format.py`, `tools/vue_lsp.py`,
bagian lain). Jalur Berries tidak lagi memakainya; penghapusan menunggu
port formatter/LSP. `bin/br-perify-v2.py` juga masih ada: itu audit
Perify Python yang diport Bagian B menjadi `bin/perify-audit-<arch>`.

## Biner

- `bin/br-x86_64` dan `bin/br-arm64`: Berries native penuh per arsitektur.
- `bin/br-cli-x86_64` / `bin/br-cli-arm64`: salinan biner yang sama
  (kompatibilitas nama lama).
- Nama `br` dibuat installer (bagian lain) dengan menyalin/menautkan
  `bin/br-<arch>` ke `br`; satu berkas tidak bisa menjadi ELF dua
  arsitektur sekaligus.

Cara membangun biner dari sumber (bootstrap; sesudah itu Berries bisa
membangun dirinya lewat `br bangun` dengan `sumber
"arsitek-vu/br-cli.vu"` karena pipeline me-resolve `masukan "..."`):

1. Gabung modul urutan `br-sistem`, `br-ui`, `br-diagnostik`, `br-cache`,
   `br-pipeline`, `br-cli` sambil membuang baris `masukan "..."` ke
   `sementara/v5_masukan.vu` (persis yang dilakukan resolver pipeline).
2. Perify tiap modul: `bin/perify-v3-<arch> arsitek-vu/br-*.vu`.
3. Kompilasi: `bin/vue-elf64-<arch>` lalu salin
   `sementara/v5_keluaran.elf` ke `bin/br-<arch>`, chmod 700.
   Di host x86_64, compiler ARM64 dijalankan lewat emulasi
   `benchmark/armrun.py bin/vue-elf64-arm64 <root> vue-elf64-arm64`.

## Kontrak dengan bagian lain (fail-closed)

- **Audit Perify (Bagian B):** pipeline memanggil
  `bin/perify-audit-<arch> penuh --saran` dengan env `BR_THEME`,
  `COLUMNS`, dan `BR_FORCE_COLOR=1` bila TTY. Baris pertama keluaran
  wajib `SUMMARY <vu> <so> <apk> <err> <adv> <skor> <dirapikan>`
  (format lama `br-perify-v2.py`), badan sesudahnya adalah
  saran/eror. Biner tidak ada / bukan eksekutabel / symlink / header
  rusak → pembangunan berhenti, skor tidak dipalsukan.
- **Test runner VDK:** pipeline menjalankan `bin/br-uji-<arch>` bila ada;
  keluaran dihitung dari baris `OK:`/`FAIL:` dan baris opsional
  `BERKAS: <n>` untuk jumlah berkas suite. Suite `uji/vdk_*.sh` yang
  masih ada **tidak** dijalankan lewat shell; tanpa runner native
  pembangunan berhenti fail-closed. Uji inti `uji/*.vu` tetap
  dikompilasi+dijalankan native dengan cache incremental.
- **Registry online:** blueprint jarak jauh diambil lewat
  `bin/br-registry-<arch> <nama>` bila ada, lalu hasilnya dipindai
  Perify; tanpa biner itu mode online berhenti fail-closed. Blueprint
  lokal tetap dipindai Perify rekursif seperti sebelumnya.

## Perilaku UI

- Versi 3.1.0; help memuat 5 perintah + fitur 3.0/3.1 (Perify,
  diagnostik, cache, formatter/LSP, registry, web, TLS).
- Warna penuh mengikuti tema aktif di help/perintah/sukses/galat/daftar
  tema; menghormati TTY stdout dan stderr terpisah, `NO_COLOR`,
  `TERM=dumb`, tema `mati`. Pipe tidak berwarna.
- Perintah/tema salah memberi saran mirip (jarak edit ≤ 2 / awalan).
- Lebar HP: help membungkus mengikuti lebar terminal (min 32 kolom),
  progres satu baris anti-wrap seperti sebelumnya.
- Tema persisten `$HOME/.berries_tema` + sinkron `.berries_tema` lokal.
- `daftar` menghitung SHA-256 `hasil/` langsung (tidak bergantung
  `sementara/.perify_sha256.json` basi).
- Pipeline me-resolve graf `masukan "..."` rekursif (dedupe, tolak
  absolut/symlink/hilang), Perify tiap modul dengan hash terikat,
  cache incremental graf modul + jalur cepat uji inti, diagnostik
  Indonesia VUE001–VUE011/VUE900 dengan cuplikan dan saran.

## Batas jujur

- `br bangun` penuh di akar repo belum bisa hijau di cabang ini saja:
  menunggu `perify-audit-<arch>` (Bagian B) dan `br-uji-<arch>`
  (test runner). Orkestrasi teruji dengan stub native keduanya di
  proyek sementara (dilaporkan apa adanya, stub tidak dikirim).
- Biner ARM64 dibangun lewat emulasi Unicorn dan help/versi diuji di
  emulator; belum terverifikasi di Termux ARM64 asli. Emulator tidak
  mendukung clone/execve/wait4/ioctl/getdents secara nyata, jadi
  `br bangun` ARM64 hanya bisa dibuktikan di perangkat asli.
- Compiler ARM64 menolak beberapa pola yang diterima x86_64
  (`berkas::baca` bersarang/assign ulang, `teks::panjang(fungsi(...))`,
  assign field teks struct ke variabel). Sumber Bagian A sudah
  menyesuaikan pola-pola itu; ini catatan untuk bagian compiler.
