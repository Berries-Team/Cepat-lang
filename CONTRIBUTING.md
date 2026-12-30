# Panduan Kontribusi Vue-Lang

Terima kasih sudah mau membantu. Vue-Lang dikerjakan lama oleh tim kecil;
kontribusi yang paling membantu adalah yang kecil, teruji, dan jujur soal
statusnya.

## Prinsip yang tidak berubah

- **Filosofi tetap**: bahasa sistem tepercaya penuh seperti C, target
  self-hosting penuh, 0 GC, tanpa LLVM. Jangan ubah logika dasar/filosofi
  bahasa dalam perbaikan; fokus cari celah, audit, debugging, perbaiki bug.
- **Perify ikut di mana-mana** dalam alur Berries dan tidak bisa dilewati
  lewat jalur resmi. **CLI Berries jangan diganti** bentuknya: lima perintah
  `bangun`, `jalankan`, `daftar`, `warna`, `versi`.
- Jangan menyalin kode dari proyek lain tanpa lisensi yang kompatibel dan
  atribusi yang jelas. Lisensi proyek ini GPL-3.0-only (lihat `LICENSE`,
  `COPYRIGHT.md`).

## Alur kontribusi

1. Jelaskan masalah/tujuan dan cakupannya sebelum mengubah banyak berkas.
2. Buat perubahan sekecil mungkin; sertakan contoh/uji yang membuktikan
   perilaku baru (contoh yang diklaim jalan wajib benar-benar dijalankan).
3. Jalankan `br bangun` dan catat hasil persisnya (jumlah berkas/kasus,
   skor Perify, arsitektur). Klaim Termux ARM64 hanya bila diuji di
   perangkat ARM64 asli; emulasi disebut emulasi.
4. Perbarui dokumentasi yang terdampak: `docs/SPESIFIKASI-BAHASA.md` untuk
   perilaku bahasa, `docs/DOCS.md` hanya untuk fungsi/tools/sintaks/
   pemakaian, `CHANGELOG.md` untuk perubahan yang terintegrasi.
5. Benchmark: pakai `benchmark/publik.vu` (lihat `benchmark/README.md`) dan sertakan CSV + metadata;
   jangan kutip angka tanpa mesin/repetisi/versi pembanding.

## Gaya

- Bahasa Indonesia untuk dokumentasi dan pesan pengguna, mengikuti gaya
  yang ada. Nama berkas/fungsi mengikuti konvensi repo.
- Dokumentasi harus jujur: tandai yang belum terintegrasi/belum teruji
  sebagai target, bukan fitur selesai.
