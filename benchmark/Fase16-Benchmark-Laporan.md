# Laporan Benchmark Fase 16 — Cherry Dunia

Tanggal: 2027-01-01. Baseline fase 15 (`~/workspace/vue-lang-fase15`,
tidak diubah), pohon fase 16. Sandbox x86_64 hijau
(FASE16_LULUS 60 cek rc 0, paritas FASE15_LULUS). Biner
`br-x86_64` identik kedua pohon; modul lama
`fisika/fluida/impor_model/efek_lanjutan/gpu_hd/render3d.vu`
identik fase 15. Pembeda murni stdlib `.vu` baru
`stdlib/cherry/dunia.vu`. Metode: `taskset -c 2`, waktu internal
program (`waktu::sekarang_ns`), 7 repetisi proses per program,
A/B berselang urutan dibalik tiap repetisi, median. Program
bench lama memakai API fase 15 di pohon yang sama karena modul
lama tidak berubah. Mentah lengkap: `benchmark/fase16-mentah.txt`.

Ini kernel CPU acuan Cherry. Bukan klaim GPU; WebGPU/WebGL2
hidup di browser HP belum teruji. Ray tracing tidak disentuh.

## Audit bottleneck

- `fisika_langkah` dunia yang semua badannya tidur tetap
  membangun ulang hash ruang dan memindai semua badan tiap
  sublangkah: 20.000 badan tidur = 892 µs/langkah padahal tidak
  ada yang bergerak. Broadphase aktif memanggil fungsi pembaca
  i32 per kandidat pasangan.
- `flu_langkah` membersihkan seluruh grid arena tiap langkah
  (arena 2.000.000×2.000.000 jari 4.000 = 251.001 sel) dan
  menelusuri sembilan sel per partikel walau tetangga hampir
  tidak berubah antar langkah. Di rezim padat kacau pasangan
  berinteraksi 687.648 untuk 20.000 partikel.
- Partikel non-interaksi (percikan, asap, puing) tidak punya
  pool sendiri; pilihan lama hanya SPH fluida yang membayar
  biaya tetangga penuh.
- `glb_akses_baca_milli` mengurai ulang JSON akses dan
  bufferView pada setiap komponen: 20.000 verteks VEC3 f32
  (60.000 komponen) = 820 ms sekali baca.
- `r3_pbr_kanal` menghitung distribusi GGX, geometri, fresnel,
  difus, dan nada dari nol per piksel per kanal dengan belasan
  pembagian, dan bagi-nol bila penyebut spekular nol (dot
  cahaya dan pandang sangat kecil).

## Lima hal baru fase 16 (`stdlib/cherry/dunia.vu`, full .vu Indo)

1. **`dn_fisika_*`** — pantau pulau tidur plus broadphase grid
   hash inline. Sesudah satu langkah nyata yang membuktikan
   tidak ada badan dinamis aktif, langkah berikutnya O(1):
   hanya pencacah waktu dan kontak terakhir diperbarui persis
   jalur lama. Pembungkus tambah/dorong/bangunkan otomatis
   membangunkan; mutasi langsung lewat API lama wajib
   `dn_fisika_tandai_berubah`. Broadphase aktif himpunan
   pasangannya sama jalur lama, urutan pasangan deterministik
   sendiri sehingga hasil kontak banyak bisa berbeda urutan
   impuls dari jalur lama.
2. **`dn_flu_*`** — cache tetangga Verlet kulit jari/2. Daftar
   pasangan dibangun sekali, dipakai ulang selama tidak ada
   partikel bergerak lebih kulit/2 dari posisi acuan; gaya
   integer sama persis `flu_langkah` karena jumlah gaya tidak
   bergantung urutan pasangan. Adaptif: bila cache terbukti
   terlalu padat (pasangan di atas 16× jumlah partikel),
   langkah berikutnya didelegasikan ke `flu_langkah` lama
   selama 120 langkah lalu cache dicoba lagi.
3. **`dn_partikel_*`** — pool partikel SoA sembilan kolom i32,
   lahir/mati tukar-hapus tanpa alokasi sesudah buat, langkah
   batch gravitasi+redaman+umur, kemas batch delapan i32 per
   partikel siap render. Indeks slot tidak stabil sesudah ada
   yang mati.
4. **`dn_glb_dekode_akses/atribut`** — dekode akses GLB bulk
   satu lintasan, deskriptor diurai sekali, hasil i32 AoS sama
   persis `glb_akses_baca_milli` per elemen termasuk
   ternormal. Penyangga kurang atau data rusak ditolak
   fail-closed tanpa tulis sebagian. Plus `dn_glb_bbox_dekode`.
5. **`dn_pbr_buat/batch/satu`** — tabel LUT material tetap:
   distribusi, geometri, fresnel, difus 1.001 entri dan nada
   20.001 entri dibangun sekali; batch AoS lima i32 per piksel
   keluar u8 sama persis `r3_pbr_kanal` pada masukan yang
   jalur lama definisikan. Penyebut spekular nol yang membuat
   jalur lama bagi-nol dijepit satu di sini.

Pemanggil wajib `masukan <teks>`, `<mem>`, `<bit>`, lalu
`fisika.vu`, `fluida.vu`, `render3d.vu`, `impor_model.vu`
sebelum `dunia.vu`. Semua fungsi bebas hanya sekali per objek.

## Angka A/B sesi sama (median 7x)

Ukuran: fisika 20.000 badan ukuran 1.000 dt 16 ms; fluida
jarang 5.000 partikel arena 2.000.000×2.000.000 jari 4.000,
padat 20.000 partikel arena 400.000×240.000; partikel pool
20.000; GLB akses 20.000 verteks VEC3 f32; PBR 921.600 piksel
(1280×720) satu material.

| Area | Fase 15 | Fase 16 | Rasio |
|---|---:|---:|---:|
| **GLB dekode 20.000 VEC3 — gerbang fokus** | 820.279 µs sekali baca | 1.485 µs/dekode | **552×** |
| **Fisika pulau tidur 20.000 badan** | 892 µs/langkah | 0,02 µs/langkah (2 µs/100 langkah) | **O(1), >40.000× terukur** |
| **Partikel pool 20.000 non-interaksi** (lawan SPH padat lama, beda semantik interaksi) | 34.879 µs/langkah SPH | 794 µs/langkah | **43,9×** |
| PBR LUT batch 720p | 122.302 µs/bingkai | 32.242 µs/bingkai | 3,8× (<5×) |
| Fluida jarang cache Verlet | 1.886 µs/langkah | 899 µs/langkah | 2,1× (<5×) |
| Fisika aktif broadphase 20.000 badan | 15.719 µs/langkah | 13.267 µs/langkah | 1,18× (<5×) |
| Fluida padat cache adaptif jendela 10 langkah | 34.879 µs/langkah | 41.615 µs/langkah | 0,84× **lebih lambat** |

Vonis jujur: gerbang fokus **lulus jauh di atas 5×** pada GLB
dekode, pulau tidur fisika, dan partikel pool. PBR 3,8×,
fluida jarang 2,1×, fisika aktif 1,18× **di bawah 5×**, tidak
diklaim 5×. Fluida padat lebih lambat pada jendela 10 langkah
karena satu bangun cache 2.009.644 pasangan sebelum adaptif
menyerah ke jalur lama; jangka panjang sesudah menyerah
mendekati paritas jalur lama, bukan lebih cepat.

Mentah median pembentuk (µs, semua repetisi di
`fase16-mentah.txt`): lama tidur 100x = 89027; 89423; 90994;
88050; 89242; 88388; 101332. Baru tidur 100x = 2 semua
repetisi. Lama aktif 20x median 314387, baru 265334. Lama flu
jarang 20x median 37727, baru 17976 (bangun ulang 2×, cache
25.143 pasangan, berinteraksi 12.651). Lama flu padat 10x
median 348792, baru 416151 (bangun ulang 1×). Partikel baru
100x median 79401. Lama GLB 1x median 820279, baru dekode 100x
median 148490. Lama PBR 2x median 244604, baru batch 20x
median 644834.

Cek keluaran identik lama vs baru di semua repetisi: hash
fisika tidur `-4359574614153693712`, hash fisika aktif
`6692891543328290352` kontak 0, cek fluida jarang
`2137610030` pasangan 12.651, cek fluida padat `14166316078`
pasangan 687.648, jumlah GLB `30000000`, jumlah PBR per
bingkai `57349843` (lama dua bingkai `114699686`).

## Kebenaran dan regresi (sandbox x86_64)

- `uji/tes_fase16_cherry_dunia.vu` **FASE16_LULUS** rc 0,
  60 cek: tabrak pasangan dan 1.000 badan hash sama persis
  lama, pulau tidur tercapai lalu 100 langkah hemat posisi
  tetap dan pencacah persis, dorong/tambah membangunkan,
  kosong/dt negatif/pantau liar; fluida pasangan tiap langkah
  dan cek jumlah sama persis 30 langkah plus sesudah guncang,
  tambah partikel, jari berubah, kosong/satu/dt liar;
  partikel integrasi persis, mati tukar-hapus, penuh dan
  masukan liar ditolak, 1.000 partikel deterministik hash
  kemas; GLB dekode posisi/indeks/ternormal sama lama per
  elemen, atribut, bbox, kosong, maks kurang ditolak utuh,
  rusak/terpotong/keluar nol ditolak; PBR satu sama lama kisi
  dot, batch 4.096 piksel sama lama, dot nol tidak crash,
  jepit sama lama, batch liar ditolak.
- Regresi hijau di pohon fase 16: `tes_fase15_cherry_gpu_hd`
  FASE15_LULUS, `tes_cherry_fluida_fase10` FLU10_LULUS,
  `tes_cherry_glb_instance_pbr_fase11` GLB11_LULUS,
  `tes_cherry_render3d` gagal total 0, `tes_cherry_fase4b`
  LOLOS SEMUA. CLI Berries tidak diubah.

## Reproduksi persis

```text
cd ~/workspace/vue-lang-fase16
taskset -c 2 ./bin/br-x86_64 jalankan uji/tes_fase16_cherry_dunia.vu
taskset -c 2 ./bin/br-x86_64 jalankan benchmark/fase16/bench_baru.vu
taskset -c 2 ./bin/br-x86_64 jalankan benchmark/fase16/bench_lama.vu
taskset -c 2 ./bin/br-x86_64 jalankan uji/tes_fase15_cherry_gpu_hd.vu
taskset -c 2 ./bin/br-x86_64 jalankan uji/tes_cherry_fluida_fase10.vu
taskset -c 2 ./bin/br-x86_64 jalankan uji/tes_cherry_glb_instance_pbr_fase11.vu
```

## Sisa celah jujur

- Fisika aktif hanya 1,18×; integrasi dan 27 probe sel per
  badan aktif mendominasi. Tanpa SIMD/akses vektor dari bahasa,
  tembus 5× di jalur menyentuh-semua ini belum terbukti.
  Urutan impuls broadphase baru berbeda dari jalur lama saat
  kontak banyak; himpunan pasangan sama, hasil akhir bisa
  berbeda urutan penyelesaian.
- Pulau tidur mengasumsikan mutasi lewat pembungkus
  `dn_fisika_*` atau diikuti `dn_fisika_tandai_berubah`;
  mutasi langsung API lama tanpa tanda membuat bendera tidur
  basi. Statis yang tumpang tindih dinamis tidur dibangunkan
  pada langkah nyata pertama sebelum bendera tidur menyala.
- Fluida cache hanya menang di rezim jarang/tenang (2,1×);
  padat kacau 0,84× pada jendela pendek dan adaptif menyerah
  ke jalur lama. Kulit jari/2 menukar pasangan kandidat lebih
  banyak dengan bangun ulang lebih jarang.
- Partikel pool tidak berinteraksi antar partikel dan tidak
  bertabrakan dengan dunia; pembanding SPH beda semantik.
  Indeks slot berubah sesudah partikel mati.
- PBR LUT wajib buat ulang bila material berubah; material
  per piksel tidak didukung batch ini. Hasil sama lama hanya
  pada masukan yang jalur lama definisikan; dot sangat kecil
  yang membuat lama bagi-nol diberi hasil jepit di sini.
- Dekode GLB menolak penyangga kurang secara utuh; pemanggil
  wajib tanya `dn_glb_akses_hitung` dulu untuk ukuran.
- Fungsi bebas hanya sekali per objek; bebas ganda tidak
  dijamin. Belum teruji Termux ARM64 asli dan macOS (pekerja
  lain); belum push.

## Catatan Termux + macOS sesudah push

Isi fase 16 ter-push `main` head
`a484695811d142c8feda899bc74ced203d6e912176574a4623971794df4c781e`
(12 berkas). Termux ARM64 asli via MCP: FASE16_LULUS 60 cek
rc 0 dalam 4,054 detik, `br bangun` tanpa `berries.vue` rc 1,
`br jalankan halo.vu` langsung rc 0, RAM avail 1.801.356 kB.
GitHub Actions `macos-fase16` run 53048491241 HIJAU di
`macos-latest`: unduh biner raw main, verifikasi tanda tangan
ad-hoc, jalankan native arsitektur runner (keluaran cocok
`cherry-dunia-fase16.expected`), angka dasar 100x tanpa klaim
rasio, biner x86_64 jalan lewat Rosetta hanya bukti jalan
(bukan benchmark native Intel). Subset macho-alat hanya arus;
Cherry asli dan runtime macOS penuh belum ada.
