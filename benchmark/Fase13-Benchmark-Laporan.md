# Laporan Benchmark Fase 13 — Berries + Perify + target macOS

Tanggal: 2027-01-01. Baseline fase 12 (`98b21cf8…`), pohon fase 13.
Metode sandbox x86_64: `taskset -c 2`, A/B berselang dibalik tiap
repetisi, 1 pemanasan per pohon per skenario, salinan proyek
terpisah per pohon, median. Compiler `vue-elf64-x86_64` identik
kedua pohon (`752dc094…`); pembeda adalah `br` + Perify fase 13
melawan fase 12. Proyek 1000 modul mencetak `55055`, diverifikasi
tiap repetisi (rc, baris cache, keluaran app).

## Angka A/B sesi sama (sandbox x86_64)

| Skenario | Median fase 12 | Median fase 13 | Rasio |
|---|---:|---:|---:|
| **Bangun cache-hit 1000 modul (7x) — gerbang fokus** | 1782,4 ms | 308,4 ms | **5,78x** |
| `br jalankan utama.vu` 1000 modul (5x) | 1505,8 ms | 232,7 ms | 6,47x |
| Bangun dingin 1000 modul (5x) | 1427,4 ms | 382,0 ms | 3,74x |
| Inkremental 1 modul berubah (5x) | 2085,9 ms | 497,1 ms | 4,20x |
| Halo 1 berkas cache-hit (15x cek derau) | 18,2 ms | 17,6 ms | 1,03x paritas |
| Penolakan Perify bocor (7x) | 20,8 ms | 11,7 ms | 1,78x |
| Tanpa `berries.vue` (7x) | 3,1 ms | 2,5 ms | 1,25x |

Mentah gerbang fokus (ms): fase 12 = 1577,1; 1908,3; 1509,3;
1994,6; 1782,4; 1805,9; 1573,6. Fase 13 = 323,9; 282,2; 277,8;
314,2; 395,9; 308,4; 203,5. Rentang tidak tumpang tindih,
min-lawan-min 7,43x. Audit awal sesi yang sama sebelum perbaikan
TOCTOU memo-hit: cache-hit 1000 modul 809,7 -> 140,0 ms = 5,79x,
`jalankan` 7,70x, dingin 4,23x, inkremental 4,38x.

Vonis jujur: gerbang fokus cache-hit **lulus 5,78x >= 5x**.
Dingin 3,74x dan inkremental 4,20x **di bawah 5x**, tidak
diklaim 5x menyeluruh; keduanya tetap jauh lebih cepat dari
fase 12. Area kecil paritas (halo 1,03x pada 15 repetisi;
median 7x sempat kena lonjakan tick host bersama ±55-60 ms di
kedua pohon). Sumber kemenangan: Perify batch satu proses per
128 berkas (dulu satu proses per modul), tabel hash memo/graf
menggantikan pindai kuadratik, sidik graf dipakai ulang, dan
sapuan linear daftar/teks. Perbaikan TOCTOU memo-hit (sidik
ulang berkas sebelum putusan memo dipakai) menambah satu hash
per memo-hit demi keamanan; gerbang tetap lulus sesudahnya.

## Target macOS (kejar paritas fase 13)

- `backend "macho"` di `berries.vue` (`#pembangunan` atau
  `#target`), `arsitektur "ganda"` membangun
  `hasil/app-arm64` + `hasil/app-x86_64` Mach-O 64 bit,
  satu arsitektur memakai nama keluaran apa adanya. Backend
  tak dikenal dan `macho`+`apk`/`pustaka` ditolak fail-closed.
- `br bangun` tetap wajib `berries.vue` dan ditolak tanpa
  berkas itu; `br jalankan namafile.vu` tetap langsung jalan
  di host. Perify memeriksa graf yang sama sebelum jalur
  macho, penolakan yang sama (fixture bocor ditolak identik
  di proyek macho sandbox + Termux), dan keluaran Mach-O
  divalidasi semantik (magic, cputype per arsitektur,
  `LC_CODE_SIGNATURE` wajib) sebelum dipindah ke hasil.
- Cache per-sasaran: kunci + manifest mengikat
  `elf64-<host>`, `macho-arm64`, `macho-x86_64` terpisah
  (versi cache `vue-cache-fase13-a1`); bangun elf64 lalu
  macho dari sumber sama tidak saling memakai cache, dua
  arsitektur macho juga tidak. Kunci macho mengikat isi
  `arsitek-vu/macho-alat.vu`.
- `arsitek-vu/macho-alat.vu` subset compiler full .vu:
  fungsi/rekursi, variabel angka/teks, `selama`, `kalau`,
  `arus::baris`/`arus::cetak`, tanda tangan ad-hoc sendiri.
  Di luar subset (mis. `masukan <jaringan>`) ditolak
  fail-closed dengan alasan jelas, hasil kosong. Batas satu
  halaman `__TEXT`: kode+data <= 15.744 byte ARM64,
  <= 3.456 byte x86_64.
- Contoh: `contoh/macos-halo`. Biner uji hasil `br bangun`:
  `uji/macos/br-halo-{arm64,x86_64}`,
  `uji/macos/br-fib-{arm64,x86_64}` (fib(20)=6765).
- Batas jujur: runtime macOS penuh (berkas, jaringan, TLS,
  thread Darwin) belum ada, `br` sendiri belum jalan di Mac
  (ELF Linux), konkatenasi teks non-literal di subset macho
  ditolak. Gerbang `berries.vue`/Perify/cache dibuktikan di
  sandbox + Termux; di Mac yang dibuktikan adalah Mach-O
  hasil bangun jalan native (workflow `macos-fase13.yml`).

## Hijau platform

- Sandbox x86_64: versi, halo elf64 bangun+jalankan+cache,
  macos-halo ganda + cache-hit sasaran macho, backend
  `machoo` ditolak, macho+apk ditolak, tanpa `berries.vue`
  ditolak, fixture bocor proyek macho ditolak, `masukan
  <jaringan>` proyek macho ditolak subset, `br jalankan
  helo.vu` langsung. Perify baru: 12 fixture negatif ditolak,
  7 positif lolos, `br-sistem.vu` lolos (escape kepemilikan
  ke field bentuk kini dikenali; timpa field tanpa bebas,
  bentuk lokal, dan bebas tanpa kosongkan tetap ditolak).
- Termux ARM64 asli via MCP (RAM tersedia 1.501.368 kB awal):
  sumber final terunggah SHA-256 cocok, biner ARM64 dibangun
  di HP (perify 0,575 dtk, br 2,738 dtk, cache 0,841 dtk,
  diagnostik 0,705 dtk), halo elf64 bangun 0,106 dtk +
  jalankan keluaran benar, macho ganda bangun 0,433 dtk
  (magic `cf fa ed fe` keduanya), cache-hit macho 0,039 dtk,
  tanpa `berries.vue` rc=1, backend `machoo` rc=1, fixture
  bocor macho ditolak Perify, `br jalankan utama.vu` rc=0.
- macOS `macos-latest` HIJAU run 53028790005 (macOS 26.7.3
  arm64): codesign 8 biner valid on disk, native ARM64
  macos-halo, macos-fib 6765, br-halo dua baris persis,
  br-fib 6765; fib native 200x fase 12 306,6 ms
  (1,533 ms/run) lawan fase 13 323,1 ms (1,616 ms/run)
  sesi sama — paritas dalam derau spawn proses, bukan
  klaim lebih cepat. x86_64 jalan Rosetta (bukti jalan,
  bukan benchmark Intel). Run awal 53026832313/53027069712
  merah karena alamat string absolut di biner MH_PIE
  (slide ASLR membuat write teks EFAULT, hanya "15" yang
  tercetak); diperbaiki jadi adrp+add PC-relatif dan
  dibuktikan emulator slide bukan-nol sebelum hijau.

## Sisa celah jujur

- Bangun dingin 3,74x dan inkremental 4,20x belum 5x.
- Paritas `teks::panjang` tengah rantai konkatenasi
  x86_64 vs ARM64 di compiler belum diselaraskan (alat macho
  menghindarinya; pola `k.x = k.x + k.y` field teks juga
  segfault di compiler host x86_64, dihindari di alat).
- Judul blok galat alat macho masih berbunyi "Bangun APK"
  (pembungkus alat toolchain bersama), isi pesannya benar.
- Runtime macOS penuh, `br` di Mac, dan benchmark native
  Intel belum ada.
