# Slice A Berries Perify build cepat

Pengukuran sandbox x86_64 pin CPU 2 sesi sama selang-seling
urutan dibalik melawan salinan baseline vue-lang-mateng.
Angka mutlak dipengaruhi beban host bersama. Rasio sesi sama
yang dipakai. Tidak ada push dan tidak ada uji Termux pada
slice ini.

## Akar lambat yang ditemukan

- Br bangun akar baseline 61 sampai 100 detik pada bangun
  ulangan. Sekitar 96 persen waktu adalah runner uji VDK
  yang tidak memakai cache sama sekali dan menjalankan
  ratusan kasus dari awal walau pohon tidak berubah.
- Cache proyek pengguna kena pun tetap menjalankan Perify
  dua kali per modul, membangun graf modul berulang, dan
  pada meleset menjalankan Perify ketiga kali saat simpan.
- Perify memulai proses per modul dan memindai subteks
  dengan alokasi potongan di setiap posisi untuk setiap pola.
- Berkas sementara dan penanda bangun di-fsync satu per satu.
  Pada filesystem sandbox satu fsync sekitar 28 milidetik dan
  mendominasi bangun proyek kecil.

## Perbaikan

- Graf modul dan Perify cukup sekali per bangun. Kunci cache
  diturunkan dari graf yang sama. Simpan memakai kunci
  sebelum kompilasi dan sumber yang berubah selama kompilasi
  tidak mewarisi ELF lama.
- Perify mode batch satu proses untuk banyak berkas dengan
  putusan dan pesan per berkas yang sama. Bila batch gagal
  setiap berkas diperiksa ulang satu per satu sebagai penentu
  akhir sehingga biner Perify lama tetap fail-closed.
- Memo putusan Perify lolos dalam satu proses terikat jalur,
  sidik isi, dan sidik biner Perify. Sidik kompilator dan
  Perify dihitung sekali per proses. Pin sidik lingkungan
  tetap memaksa hitung segar.
- Pindai subteks byte demi byte tanpa alokasi per posisi di
  Perify dan Berries, saringan pola se-berkas di Perify, dan
  salin segmen utuh pada pembersihan baris kode.
- Cache runner uji VDK terikat sidik isi seluruh pohon
  masukan. Guard Perify, audit penuh, bangun APK, dan uji
  inti tetap jalan setiap bangun akar. Pohon yang berubah,
  symlink, atau berkas tidak terbaca membatalkan cache dan
  runner jalan penuh. Hasil hanya disimpan sesudah lolos
  penuh dan pohon terbukti tidak berubah selama runner.
- Kompilasi alat APK, perintah kustom, sumber APK pengguna,
  dan jalankan satu berkas kini memakai cache incremental
  sesudah Perify graf lolos. Kode penolakan Perify dipisah
  dari kode meleset cache.
- Tulis berkas sementara dan penanda tanpa fsync. Berkas
  kunci tema, manifest cache, dan ELF cache tetap fsync.
- Versi cache naik ke vue-cache-3.1-a4 dan kunci mengikat
  sidik berry-desugar selain kompilator, Perify, arsitektur,
  mode grafis, dan sidik semua modul.

## Hasil A B

Proyek uji kecil satu berkas, sedang 20 modul, besar 100
modul. Setiap modul 60 baris. Median lima putaran untuk
kena cache dan tiga putaran untuk meleset.

| Operasi | Baseline detik | Baru detik | Rasio |
|---|---:|---:|---:|
| proyek kecil kena cache | 0,078 | 0,028 | 2,82x |
| proyek sedang kena cache | 0,600 | 0,038 | 15,63x |
| proyek besar kena cache | 1,490 | 0,060 | 25,00x |
| proyek besar meleset | 2,346 | 0,227 | 10,34x |
| proyek kecil meleset | 0,214 | 0,081 | 2,65x |
| Perify br-pipeline.vu | 0,127 | 0,020 | 6,37x |
| Perify perify-audit.vu | 0,165 | 0,061 | 2,68x |
| br bangun akar ulangan | 97,158 | 3,153 | 30,81x |

Bangun akar pertama sesudah perubahan pohon tetap menjalankan
runner penuh. Pada sesi ini 90,727 detik rc 0 dengan 69 berkas,
249 kasus VDK, 68 inti, skor 100. Bangun ulangan berikutnya
2,356 detik dan pada A B median 3,153 detik.

## Kebenaran dan batas

- Perify baru lawan lama sama persis rc dan keluaran pada 116
  berkas arsitek-vu, fixture Perify, dan uji inti, ditambah
  11 kasus negatif buatan termasuk http polos, kredensial,
  double-free, bocor, use-after-free, kata kunci terlarang,
  escape buruk, perintah berbahaya, dan path traversal.
- Tanpa berries.vue ditolak. Symlink berries.vue dan modul
  ditolak. Modul berkredensial ditolak Perify dan cache lama
  tidak teracuni. Isi modul yang berubah tidak memakai cache
  lama. ELF cache yang dirusak terdeteksi sidik manifest dan
  dikompilasi ulang. Jalankan berkas dan jalankan hasil jalan.
- Perubahan satu berkas docs membatalkan cache runner dan
  runner jalan lagi. Pemulihan isi mengembalikan kena cache.
- Bantuan dan versi CLI Berries sama persis dengan baseline.
- Biner x86_64 br, br-cli, dan perify-v4 dibangun ulang dari
  sumber .vu. Biner ARM64 belum dibangun ulang pada slice ini.
  Pasangan br dan Perify ARM64 lama tetap konsisten dan
  manifest sumber Perify ARM64 lama membuat Perify dibangun
  ulang dari sumber baru pada bangun akar di perangkat.
  Kecepatan dan perilaku ARM64 serta Termux asli belum
  terbukti dari slice ini.
- Proyek kecil belum mencapai 5x karena lantai biaya mulai
  proses, sidik alat, dan tulis hasil. Area fokus proyek
  sedang, besar, dan bangun akar ulangan melewati 5x.
