# Laporan Benchmark Fase 15 — Cherry GPU/HD

Tanggal: 2027-01-01. Baseline fase 14 (`~/workspace/vue-lang-fase14`,
tidak diubah), pohon fase 15. Sandbox x86_64 hijau (FASE15_LULUS 49 cek rc0, paritas FASE14_LULUS);
Termux ARM64 asli via MCP hijau (FASE15_LULUS rc0, 1,353 dtk,
RAM avail 1.832.428 kB sesudah uji); macOS via Actions macos-fase15
sesudah push isi (subset macho-alat hanya arus, contoh setara-Cherry,
Cherry asli macOS belum ada). Biner `br-x86_64` identik kedua pohon
(md5 `acfaccbe…`); pembeda murni stdlib `.vu` baru
`stdlib/cherry/gpu_hd.vu` (render3d/efek_lanjutan identik fase 14).
Metode: `taskset -c 2`, waktu internal program
(`waktu::sekarang_ns`), 7 repetisi proses per program, A/B
berselang urutan dibalik tiap repetisi, median. Baseline memakai
salinan stdlib fase 14 di luar pohon (`~/workspace/fase15-base/`,
impor `../cherry/...`) melawan pohon fase 15, program bench lama
yang sama persis. Mentah lengkap: `benchmark/fase15-mentah.txt`.

Ini kernel CPU acuan yang keluarannya penyangga terkemas siap
unggah WebGPU/WebGL2. **Bukan klaim jalan di GPU**; WebGPU/WebGL2
hidup di browser HP belum teruji. Ray tracing tidak disentuh fase
ini dan tetap software adaptif, bukan hardware.

## Audit bottleneck

- `r3_saring_posisi` menyentuh semua instance tiga lintasan
  (klasifikasi, oklusi, kemas), tiap instance panggilan
  `r3_kelas_satu` yang membaca ulang 5-8 bidang konfig dari memori
  plus `r3_lod_dari_jarak`/`r3_sel`/`r3_pelempar`/`r3_sudut_milli`
  (3 modulo per terlihat): 100 ribu instance grid kamera 60
  satuan = 5.257 µs/bingkai padahal terlihat hanya 1.628.
- Adegan statis tetap disaring penuh tiap bingkai; tidak ada
  dirty-flag/rentang unggah, jadi buffer instance GPU diunggah
  ulang seluruhnya walau yang bergerak sedikit.
- Post chain hanya ada per kanal `efek_piksel_kanal`: 5 kali
  `efek_bit` (bagi+modulo) + tonemap/gamma berdivisi per kanal.
  1280×720 masker 59 = 264,5 ms/bingkai CPU.
- Tidak ada sortir transparansi sama sekali di Cherry; pemanggil
  menulis sortir umum sendiri (pembanding sortir cepat di bench:
  18.128 µs untuk 100 ribu kunci).
- Tidak ada culling klaster untuk posisi umum; pita grid hanya
  untuk adegan grid `r3_saring_grid`.

## Lima hal baru fase 15 (`stdlib/cherry/gpu_hd.vu`, full .vu Indo)

1. **`gh_saring_cepat`** — saring posisi satu lintasan: konfig
   diangkat keluar loop, kelas inline (x hanya dibaca bila y
   lolos frustum), lintasan oklusi/kemas hanya atas daftar
   terlihat, sudut dari tabel 100 entri. Hasil kepala/kelas/
   rekaman **byte sama persis** `r3_saring_posisi`.
2. **`gh_inst_*`** — instance slot tetap Smart On-Demand: tandai
   kotor per instance (tanda ganda diabaikan), `gh_inst_perbarui`
   hanya menghitung ulang yang kotor, hitungan kepala dipelihara
   inkremental, rentang slot kotor tergabung untuk unggah parsial
   buffer GPU (`gh_inst_rentang_awal/akhir`), `gh_inst_kemas_terlihat`
   byte sama jalur lama tanpa oklusi. Bendera oklusi ditolak
   fail-closed (okulsi bergantung sel global).
3. **`gh_klaster_*`** — grid spasial statis dibangun sekali; sel
   yang pasti di luar frustum (uji sel konservatif terhadap rumus
   kelas lama) tidak dikunjungi. Kepala dan kelas sama persis
   jalur lama; urutan rekaman dalam LOD urutan sel. Statistik
   sel/instance dikunjungi tersedia.
4. **`gh_pos_*`** — post-chain fusi LUT: tonemap ACES/Reinhard +
   gamma dibangun sekali jadi LUT 32.001 entri per masker/paparan,
   gabung IBL/AO/SSR/bloom satu lintasan SoA u32 keluar RGBA8
   siap unggah tekstur. Tahap mati penunjuknya boleh nol dan tidak
   dibaca; tahap nyala wajib ada (fail-closed). Dalam rentang sah
   hasil persis `efek_piksel_kanal` ×255/1000; masukan di atas
   32.000 dijepit per tahap (jalur lama menolak).
5. **`gh_urut_transparan`** — radix stabil dua lintasan 16 bit,
   kunci kedalaman u32 menurun jauh-ke-dekat untuk blending alfa,
   ruang kerja dipakai ulang antar bingkai.

Pemanggil wajib `masukan <bit>`, `<mem>`, lalu `render3d.vu` dan
`efek_lanjutan.vu` sebelum `gpu_hd.vu` (pola lama). Semua fungsi
bebas hanya boleh dipanggil sekali per objek.

## Angka A/B sesi sama (median 7x)

Adegan: grid 100.000 instance kolom 250 (posisi sama bench
render3d fase 4A), kamera jarak 60.000 milli aspek 1600, LOD
30/70/160 ribu, ukuran 2000, jangkauan bayangan 120.000.
Post: 921.600 piksel (1280×720), masker 59, paparan 1200.
Sortir: 100.000 kunci deterministik 0..200.000.

| Area | Fase 14 | Fase 15 | Rasio |
|---|---:|---:|---:|
| **Instance kotor 1% per bingkai (1.000 bergerak, termasuk ubah posisi+tandai+perbarui) — gerbang fokus** | 4.839 µs/bingkai (`r3_saring_posisi` bendera 13) | 82,7 µs/bingkai | **58,5×** |
| **Klaster frustum+oklusi+LOD+bayang bendera 15** (35/1.000 sel, 3.500/100.000 instance dikunjungi) | 5.257 µs | 325 µs | **16,2×** |
| **Post LUT fusi 720p masker 59** | 264.510 µs | 26.918 µs | **9,8×** |
| **Radix transparansi 100k** (lawan sortir cepat umum, bukan API lama) | 18.128 µs | 2.810 µs | **6,5×** |
| Saring cepat bendera 15 / 13 | 5.257 / 4.839 µs | 1.683 / 1.586 µs | 3,1× / 3,1× (<5×) |
| Saring kamera jauh 400.000 (terlihat 49.655) cepat / klaster | 10.990 µs | 5.965 / 6.232 µs | 1,8× / 1,8× (<5×) |
| Instance kotor semua (tandai semua+perbarui) | 4.839 µs | 6.427 µs | 0,75× **lebih lambat** |
| Biaya bangun sekali: klaster / inst / LUT post | — | 6.169 / 7.159 / 885 µs | teramortisasi |

Vonis jujur: gerbang fokus **lulus jauh di atas 5×** pada empat
area (58,5×, 16,2×, 9,8×, 6,5×). Saring cepat 3,1× dan kamera
jauh 1,8× **di bawah 5×**, tidak diklaim 5×. Kotor semua lebih
lambat dari saring lama — untuk perubahan total pakai
`gh_saring_cepat`, `gh_inst` memang untuk adegan kebanyakan
statis (Smart On-Demand). Keunggulan klaster menyusut saat kamera
melihat hampir semua adegan (55.000 instance dikunjungi).

Mentah median pembentuk (µs, semua repetisi di
`fase15-mentah.txt`): lama saring15 20x = 113847; 115271; 118460;
105131; 104625; 103914; 103869. Baru klaster 100x = 37501; 32186;
32484; 32348; 34545; 32914; 32208. Baru inst kotor1% 100 bingkai
= 8169; 8155; 8268; 8390; 11799; 8203; 8272. Lama post 3x =
786336; 793530; 800460; 779358; 808134; 778336; 811277. Baru post
20x = 554801; 540396; 538369; 542435; 520092; 524300; 528971.
Sortir cepat 20x = 352125; 362550; 367039; 350311; 370740;
350588; 365614. Radix 20x = 56902; 58033; 55371; 56207; 54956;
54281; 57137.

Cek hash keluaran identik lama vs baru di semua repetisi: keluar
bendera 15 `-6773688602341673303`, kelas 15
`-5334180259788295597`, keluar 13 `-4713619761468452082`, keluar
jauh `-8400073691047638828`, post `-6310153760336809458`, kunci
terurut `-3728930664582818250`. Terlihat 1.628 / 1.996 / 49.655
sama kedua sisi.

## Kebenaran dan regresi (sandbox x86_64)

- `uji/tes_fase15_cherry_gpu_hd.vu` **FASE15_LULUS** rc 0, 49 cek:
  sudut tabel vs `r3_sudut_milli`, saring cepat byte sama bendera
  15/13/0 + kamera jauh, inst buat/kemas byte sama, ubah 100
  posisi + tanda ganda + rentang + perbarui byte sama, oklusi
  ditolak, klaster kepala/kelas/himpunan rekaman sama + kunjungi
  sebagian + tanpa frustum/jumlah tak cocok ditolak, post LUT sama
  per kanal masker 59/2/0/9 + penunjuk tahap nyala nol ditolak,
  radix menurun stabil permutasi utuh + lewat maks ditolak.
  Beban RAM uji kecil (20 ribu instance, 4.096 piksel), path
  relatif, masuk akal Termux ARM64.
- Regresi hijau di pohon fase 15: `tes_fase14_json_png_teks_berkas`
  FASE14_LULUS, `tes_cherry_render3d` gagal total 0,
  `tes_cherry_glb_instance_pbr_fase11` GLB11_LULUS,
  `tes_matriks_fase12` rc 0, `contoh/dasar/helo.vu` rc 0,
  `benchmark/fib.vu` 9227465 rc 0.
- `br bangun` tanpa `berries.vue` ditolak rc 1 dengan pesan
  Perify; `br jalankan halo.vu` langsung jalan rc 0. CLI Berries
  tidak diubah.

## Reproduksi persis

```text
cd ~/workspace/vue-lang-fase15
taskset -c 2 ./bin/br-x86_64 jalankan uji/tes_fase15_cherry_gpu_hd.vu
taskset -c 2 ./bin/br-x86_64 jalankan benchmark/fase15/bench_baru.vu
taskset -c 2 ./bin/br-x86_64 jalankan benchmark/fase15/bench_lama.vu
taskset -c 2 ./bin/br-x86_64 jalankan uji/tes_fase14_json_png_teks_berkas.vu
taskset -c 2 ./bin/br-x86_64 jalankan uji/tes_cherry_render3d.vu
taskset -c 2 ./bin/br-x86_64 jalankan uji/tes_cherry_glb_instance_pbr_fase11.vu
taskset -c 2 ./bin/br-x86_64 jalankan uji/tes_matriks_fase12.vu
```

Baseline fase 14: salin `stdlib/cherry/{render3d,efek_lanjutan}.vu`
fase 14 ke direktori luar pohon, arahkan impor bench lama ke
salinan itu (`../../stdlib/cherry/` menjadi `../cherry/`), jalankan
dengan biner fase 14 berselang pohon fase 15, 7 repetisi, median.

## Sisa celah jujur

- Saring cepat hanya 3,1×; klasifikasi per instance masih
  berdivisi (`dz*3/5`, aspek/1000). Tanpa SIMD/akses vektor dari
  bahasa, tembus 5× di jalur menyentuh-semua ini belum terbukti.
- Klaster dan inst mengasumsikan posisi statis/kebanyakan statis;
  kamera jauh melihat mayoritas adegan keunggulan klaster tinggal
  1,8×, kotor semua `gh_inst` 0,75× (lebih lambat).
- `gh_inst` menolak oklusi; sudut slot dari t konfig saat
  klasifikasi (ubah t wajib tandai semua/buat ulang); konfig dan
  posisi dipinjam, pemanggil menjaga tetap hidup.
- Post LUT wajib bangun ulang bila masker/paparan berubah
  (885 µs); alfa keluar tetap 255; masukan di atas 32.000 dijepit
  bukan ditolak seperti jalur lama.
- Radix pembandingnya sortir cepat tulisan bench, bukan API lama
  (Cherry lama memang tidak punya sortir transparansi).
- Fungsi bebas hanya sekali per objek; bebas ganda tidak dijamin
  (membaca magic memori bebas bisa segfault, terbukti saat uji).
- Belum teruji Termux ARM64 asli, macOS, dan WebGPU/WebGL2 hidup
  di browser HP (pekerja lain); belum push.

## Catatan macOS sesudah push

Isi fase 15 ter-push `main` head
`9d62780161007e5eb4a8e5bcb27fd9cbf3eac310f8a574482a1444c141054156`.
GitHub Actions `macos-fase15` run 53036095031 HIJAU di
`macos-latest`: unduh biner raw main, verifikasi tanda tangan
ad-hoc, jalankan native arsitektur runner (keluaran cocok
`cherry-fase15.expected`), angka dasar 100x tanpa klaim rasio,
biner x86_64 jalan lewat Rosetta hanya bukti jalan (bukan
benchmark native Intel). Subset macho-alat hanya arus;
Cherry/stdlib asli dan runtime macOS penuh belum ada.
