# Roadmap Vue-Lang

Roadmap adalah arah, bukan janji tanggal. Status hanya naik setelah
integrasi + uji.

## Sekarang: 3.1 FULL VUE

- Semua alat resmi proyek ditulis dalam Vue (`.vu`). Sisa berkas
  non-Vue dipetakan pemiliknya di `INVENTARIS-SISA-3.1.md`; tidak ada
  berkas yatim tanpa pemilik.
- Compiler program besar diperbaiki di kedua arsitektur (patch
  in-place, tabel hash 65536, paritas bentuk/`kurir`, diagnostik
  `VUE012`). Self-host x86_64 fixed-point gen2 = gen3.
- Gerbang rilis 3.1: integrasi Bagian A/B/C/D oleh koordinator,
  `br bangun` hijau, verifikasi Termux ARM64 asli, changelog final,
  README tanpa klaim yang belum terbukti.

## Arah tetap

- Self-hosting penuh, 0 GC, tanpa LLVM; performa dikejar lewat benchmark
  reproduksibel untuk menemukan penyebab kelambatan dan celah optimasi
  (lihat `benchmark/README.md` — termasuk mode yang saat ini jauh lebih
  lambat dari C, dicatat apa adanya).
- Perify diperkuat dan ikut di mana-mana dalam alur Berries; bentuk CLI
  Berries dipertahankan.
- Web resmi memakai server Vue native; Learn berurutan dari pengenalan,
  Docs hanya fungsi/tools/sintaks/pemakaian.

## Kandidat berikutnya (belum dijanjikan)

- Fetch CRL/OCSP dari jaringan, AES-256-GCM-SHA384, dan penawaran
  grup P-384 untuk TLS; trust store bawaan.
- Batas heap bump runtime yang fail-closed dengan diagnostik, bukan
  segfault, untuk program ekstrem (satu fungsi puluhan ribu pernyataan
  di ARM64 masih bisa menghabiskan heap compiler).
- Spesifikasi formal gadai (borrow) dan aturan overflow `angka`.
- `untuk`/`pilih` hanya masuk bila sintaksnya diputuskan eksplisit
  dan disertai uji yang menguncinya; saat ini ditolak `VUE013`.
  Negasi `bukan` serta `henti`/`lanjut` sudah masuk 3.1 Bagian H.
