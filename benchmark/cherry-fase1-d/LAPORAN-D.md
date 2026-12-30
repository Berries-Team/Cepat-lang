# Cherry Fase 1 Bagian D — Benchmark + Optimasi Kecepatan

Pohon kerja `vue-lang-cherry-fase1-d` (salinan Fase 0, baseline tidak
diubah). Semua implementasi native Vue `.vu`, tepat satu `install.sh`,
pembanding eksternal (PIL, Node, C++, Three.js) hanya alat ukur di
`/tmp`, tidak masuk pohon. Host ukur x86_64 bersama (kuota sekitar
1,5 CPU, bagian lain paralel) sehingga angka absolut bising; angka
di CSV adalah best/median pengukuran berdekatan sesi 2026-12-30.
Belum teruji di Termux/Android ARM64 asli dan browser/WebGPU hidup.

## Hasil gerbang (jujur)

- **Cherry CPU adegan besar 10x: LULUS.** Batch inkremental WASM
  20.000 kubus p50 0,0405 ms lawan Three InstancedMesh 3,5329 ms
  (87x CPU update, upload 78,1 KB lawan 1250 KB). Kapasitas naik
  20.000 ke 100.000 kubus (0,2028 ms best). Ini CPU update saja,
  bukan waktu bingkai total/GPU.
- **Gambar 5x: BELUM.** Resize 512 4,69x PIL (dekat), resize 640
  1,56x, blur 0,97x PIL, PNG encode stored 3,43x PIL stored,
  PNG decode 0,43x PIL (2,34x lebih lambat).
- **JSON 5x: BELUM.** Parse setara Node (1,02x), parse+tulis 1,22x,
  tulis saja 2,07x Node. Tulis saja regresi dari 2,7 ms (compiler
  Fase 0 belum terpasang) ke 5,9 ms dengan compiler baru; penyebab
  belum terisolasi (diduga layout/alignment kode), dicatat terbuka.
- **Compiler:** loopdep dan hash paritas C++ -O3, matriks i64
  2,46x lebih lambat dari C++ (dari 7,99x proses dengan compiler
  lama di `bin/`), fib 3,66x, loop sederhana kalah closed-form C++.
- **HTTP konkurensi:** sekitar 2x baseline sesi di konkurensi
  1/10/50, p99 konkurensi 50 turun 46,71 ke 26,11 ms. Server contoh
  tetap sekuensial satu utas, Connection: close, loopback.

## Perbaikan bug compiler yang ditemukan

1. Magic divmod x86_64 lama mengotori r8/r9 sehingga fungsi berdivisi
   kehilangan slot register ext. Ditulis ulang hanya rax/rcx/rdx,
   larangan `/` dan `%` di `pindai_ext_aman` dicabut.
2. Jalur generik `mem::`/`bit::` mengotori rsi/rdi (slot ext 8/9).
   Dialihkan ke rcx/rdx.
3. Bug lama assign-cepat (ada di compiler Fase 0): simpan mem tulis
   slot-slot memakai ModRM register rax bukan rcx, nilai yang
   disimpan sisa rax. Contoh clamp gambar menulis 240 bukan 0,
   resize umum lama salah kanal B/alfa. Diperbaiki ModRM 68 ke 76.
4. Bug lama assign-cepat: konstanta imm64 terpotong imm32
   (`p + 4294967296` jadi `p`), jenis simpul JSON jadi 0. Diperbaiki
   jalur movabs untuk konstanta di luar i32.
5. HTTP: backlog listen 16 ke 1024 (x86_64 dan ARM64), TCP_NODELAY
   di accept x86_64 (ARM64 belum).

## Optimasi stdlib/Cherry

- Blur: inti tanpa panggilan pengguna (lokal panas ke register ext),
  baris di-expand sekali, hasil mendatar expand di arena.
- Resize: inti umum tanpa panggilan pengguna, dua baris sumber
  di-expand sekali per baris keluaran, setengah unroll dua piksel
  simpan u64 gabungan.
- PNG: Paeth per piksel kanal unroll, inflate refill hanya bila
  bitcnt < 15, salin match jarak 1/2/4 pola splat u64.
- JSON: angka pecahan/eksponen sebaris tanpa panggilan
  tutup/sisa/eksponen per angka. SWAR pindai teks dicoba dan dicabut
  (lebih lambat untuk string pendek).
- Cherry WASM: tabel suku kecepatan 100 nilai dibangun sekali per
  panggilan, basis/sisa inkremental tanpa mul/div/rem per instance,
  penunjuk simpan naik, kapasitas 100.000, memori 7 halaman,
  batas Perify disesuaikan.

## Verifikasi

- Self-host compiler x86_64 generasi B = C, SHA-256
  `2e6424eca93b5b6ecbbce438e7093861dcaa5f0862a34e758bbed3c8a4dd3c60`.
  Compiler hasil disimpan di `hasil/compiler-f1d-x64`, **belum
  dipasang ke `bin/`** (integrasi keputusan parent).
- `uji_gambar_cepat.vu` dan `uji_json_cepat.vu`: semua OK, gagal 0
  dengan compiler baru ditukar sementara ke `bin/` lalu dikembalikan.
- Cherry: selisih sudut maks lawan rumus pembanding 2,37e-7 rad,
  checksum batch sama sebelum/sesudah.
- `br bangun` akar: 54 berkas, Perify **100/100**, offline.
  Audit: tepat satu `install.sh`, tidak ada sumber bahasa lain
  (artefak bangun di `sementara/`/`hasil/` dibersihkan).
- Diff terhadap Fase 0 hanya lima berkas sumber di bawah plus
  folder laporan ini.

## Berkas diubah

- `arsitek-vu/elf-x86_64.vu`
- `arsitek-vu/elf-arm64.vu` (backlog saja)
- `stdlib/gambar/gambar_cepat.vu`
- `stdlib/data/json_cepat.vu`
- `cherry-fase0/b-wasm-situs/wasm-situs.vu`
- `benchmark/cherry-fase1-d/` (CSV, laporan ini, compiler hasil)

## Belum lulus / terbuka

- Gerbang gambar 5x dan JSON 5x belum tercapai (lihat angka).
- PNG decode masih 2,34x lebih lambat dari PIL; unfilter
  Paeth/Sub dan inflate skalar adalah bottleneck.
- JSON tulis saja regresi compiler baru belum terisolasi.
- Fib dan matriks i64 belum paritas C++; loop affine belum
  closed-form.
- ARM64: TCP_NODELAY belum, audit bug assign-cepat ARM64 belum,
  belum uji emulasi/perangkat asli.
- Compiler hasil belum terpasang ke `bin/`; `br` biasa masih
  memakai compiler lama sehingga angka sesudah hanya berlaku
  dengan compiler hasil.
- Belum uji Termux/Android ARM64 asli, browser/WebGPU hidup.
- Tidak push, tidak membuat paket.
