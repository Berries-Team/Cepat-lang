# Laporan Benchmark Fase 18 — Berry Cair dan UI

Tanggal: 2027-01-01. Baseline fase 17 (`~/workspace/vue-lang-fase17`,
tidak diubah), pohon fase 18. Sandbox x86_64 hijau
(FASE18_LULUS 26 cek rc 0, paritas FASE17_LULUS 47 cek rc 0).
Pembeda murni stdlib `.vu`: modul baru `stdlib/ui/cepat18.vu`
(1.193 baris) plus optimasi in-place `bc_kabur_satu` dan
`bc_tangkap` di `stdlib/berry/cair.vu` dan
`stdlib/ui/berry_cair.vu`, serta `kg_kotak_bulat` interval
baris di `stdlib/berry/kanvas_gambar.vu`. CLI Berries tidak
diubah, Perify wajib, alias `bit::dan`/`bit::atau` tidak
dipakai (hanya `bit::and`/`or`/`xor`).

Metode: `taskset -c 2`, waktu internal program
(`waktu::sekarang_ns`), 21 repetisi proses per program, A/B
berselang urutan dibalik tiap repetisi, median. Program lama
`benchmark/fase18/bench_lama.vu` mengimpor stdlib fase 17
langsung (dijalankan dari akar workspace agar masukan lintas
pohon diizinkan Perify), program baru
`benchmark/fase18/bench_baru.vu` beban dan cek keluaran sama.
Mentah lengkap: `benchmark/fase18-mentah.txt`.

Catatan jujur variansi: sandbox bersama sangat bising selama
pengukuran (load sempat 8–12 di 4 core dari pekerja lain,
rentang repetisi sampai 3–7× median pada beberapa area).
Median dipakai angka utama, rasio lawan repetisi lama
tercepat dan rasio min/min juga dilaporkan agar tidak
menggelembungkan klaim. Angka absolut tidak bisa dibandingkan
dengan sesi lain; rasio A/B sesi sama yang berarti.

## Audit bottleneck

- `bc_kabur_satu` lama menjumlah 11 ketukan per piksel kabur
  dengan `bc_klem` dan tiga `mem::baca_u8` per ketukan, empat
  putaran per `bc_tangkap`; turun resolusi `f×f` ketukan
  dengan klem per ketukan. Tangkap 480×800 f4 lama median
  70,3 ms per tangkap.
- `bc_kaca` lama menghitung SDF plus akar Newton, sampel
  bilinier 12 baca u8, saturasi/tint dengan pembagian per
  saluran per piksel, termasuk pedalaman yang liputannya
  pasti penuh, geser bias pasti nol, dan rim pasti nol.
  Panel kaca 400×300 lama median 58,4 ms per panel.
- `bc_isi_bulat` dan `bc_bayangan` lama SDF per piksel
  termasuk pedalaman liputan/jatuh penuh; bayangan
  mengkuadratkan jatuh per piksel di seluruh kotak
  diperluas 28 piksel.
- `kg_kotak_bulat` lama memanggil `kg_titik_blend` per piksel
  dan fungsi itu memvalidasi kanvas (`kg_valid`, empat baca
  u64) per piksel.
- Sentuh lama memindai semua kotak `hk_dalam_titik` per titik
  sentuh, linear terhadap jumlah komponen; 4.096 kotak
  lookup terakhir+miss lama median 69,4 µs per titik.
- Tata letak lama memanggil `tl_tumpuk_v_next` (tiga
  `tl_jepit`) plus `tl_bantalan_x`/`tl_bantalan_w` per item
  per frame; gulir lama `dg_indeks_awal`/`dg_indeks_akhir`
  plus `dg_offset_item` per item terlihat; pegas lama
  `pegas_v_baru` per pegas per frame termasuk yang diam.
- Bukan jalur per frame, tidak dioptimasi fase ini:
  `cair_shader.vu`/`shader_cair.vu` membangkitkan teks shader
  dengan 97 penggabungan teks bertumbuh (sekali saat
  startup/cache program GPU host), `cair_jalur.vu`/
  `jalur_render.vu` probe berkas backend sekali jalan,
  `gula_berry.vu` desugar saat bangun, `komponen_ios.vu`
  menulis struct panel murah, `render.vu` pindai kata kecil.
  Duplikasi `stdlib/berry/cair.vu` vs `stdlib/ui/berry_cair.vu`
  dan pasangan jalur/shader tetap ada; versi ui punya jalan
  pintas pedalaman dan rim gelap latar terang, versi berry
  tidak — paritas `u18_kaca` mengikuti versi ui.

## Yang baru fase 18

1. **`u18_tangkap` / `u18_kabur_satu` + in-place
   `bc_tangkap`/`bc_kabur_satu`** — kabur kotak radius 5
   jendela geser jumlah berjalan dua ketukan per piksel,
   saluran RB terkemas satu kata, bagi 11 sihir
   `(v*2979)>>15` tepat untuk jumlah maks 2.805; turun
   resolusi terkemas tanpa klem di blok penuh, jalur khusus
   f=4, tepi klem duplikat sama persis lama. Hasil kabur dan
   sementara identik, termasuk tukar peran penyangga.
2. **`u18_kaca`** — pedalaman margin 18 (terbukti jarak SDF
   maks −148, jadi liputan penuh, geser bias nol, rim nol)
   sampel bilinier RB terkemas, tabel ta per abu, beda
   saturasi per selisih, terang per nilai, kolom sampel
   sekali hitung, cache sampel sama berurutan; tepi segmen
   SDF inkremental px naik 8 dengan tabel sama, termasuk rim
   gelap latar terang versi ui. Wajib tangkap dulu sama
   `bc_kaca` lama.
3. **`u18_isi_bulat` / `u18_bayangan`** — rentang pedalaman
   margin 1 (jarak maks −12) dan margin 26 (jarak maks
   −212, jatuh penuh) campuran SWAR tiga lajur 16 bit, isi
   opak dua piksel satu tulis u64, alfa tujuan dipertahankan;
   tepi SDF inkremental persis. Alfa di luar 0–256, warna di
   luar 24 bit, bentuk kecil: jalur persis lama.
4. **`kg_kotak_bulat` in-place** — interval baris dari
   dx maks akar(r²−dy²), campuran SWAR bagi 255 sihir
   `(v*32897)>>23` tepat untuk jumlah maks 65.025, alfa
   ≥255 isi langsung, alfa ≤0 tidak menulis, rgb di luar
   24 bit jalur lama per piksel.
5. **`u18_sentuh_*`** — indeks kisi sel (bawaan contoh 64),
   kotak menutup >64 sel atau keluar area masuk daftar besar
   yang selalu diperiksa, kotak lebar/tinggi nol tidak
   pernah kena; hasil sama pindai balik `hk_dalam_titik`,
   kotak terakhir daftar menang. Kapasitas sampai 65.536.
6. **`u18_tata_baris` / `u18_gulir_jendela` /
   `u18_pegas_batch`** — satu lintasan batch ke larik mem,
   hitungan jepit sama persis `tl_*`/`dg_*`, offset gulir
   inkremental, pegas diam di target vel nol dilewati tanpa
   ubah nilai, vel baru sama persis `pegas_v_baru`.

Pemanggil wajib `masukan <mem> <bit>` lalu
`stdlib/ui/berry_cair.vu` sebelum `cepat18.vu`. Semua
pegangan bebas hanya sekali. Kanvas/pegangan rusak ditolak
−1 fail-closed, lebih ketat dari lama yang membaca kepala
tanpa periksa.

## Angka A/B sesi sama (median 21×, µs)

Beban: tangkap 480×800 f4 10×; bayangan/kaca panel
400×300 rad 36 20×; isi bulat 400×200 rad 36 opak dan
alfa 128 20×; kg kotak 400×300 alfa 200 20× di kanvas
480×800; sentuh 4.096 kotak kisi lookup terakhir+miss
2.000×2; tata 10.000 item 200×; gulir jendela 100 item
terlihat dari 100.000 item 20.000×; pegas 10.000 pegas
200 langkah berurutan (10% awal diam, sisanya menuju
target 400; sebagian besar tidak pernah diam persis karena
osilasi bilangan bulat, jadi keuntungan lewati-diam kecil).

| Area | Fase 17 median | Fase 18 median | Rasio median | Lawan lama tercepat | Min/min |
|---|---:|---:|---:|---:|---:|
| **Sentuh 4.096 kotak 2.000×2** | 277.417 | 287 | **966,6×** | 711,2× | 773,1× |
| **Gulir jendela 20.000×** | 111.448 | 6.932 | **16,1×** | 12,7× | 13,2× |
| **Tangkap blur/kaca 10×** | 702.560 | 108.068 | **6,5×** | 3,9× | 9,6× |
| Kg kotak bulat 20× | 389.434 | 98.196 | 4,0× | 2,3× | 5,8× |
| Tata baris 10.000×200 | 223.890 | 76.010 | 2,9× | 1,9× | 6,6× |
| Isi bulat opak 20× | 192.845 | 64.729 | 3,0× | 1,9× | 8,9× |
| Bayangan 20× | 579.584 | 220.502 | 2,6× | 1,7× | 2,1× |
| Isi bulat alfa 128 20× | 213.262 | 94.862 | 2,3× | 1,2× | 3,5× |
| Kaca panel 20× | 1.167.779 | 567.079 | 2,1× | 1,5× | 2,0× |
| Pegas 10.000×200 langkah | 92.729 | 72.817 | 1,3× | 0,4× | 1,8× |

Vonis jujur: gerbang fokus **lulus di atas 5×** pada
tangkap blur/kaca (render), gulir, dan sentuh, median sesi
sama. Kaca panel sendiri **belum 5×** (2,1× median):
pedalaman sudah rentang+tabel+cache, tetapi sampel bilinier
dan saturasi/tint per piksel CPU tetap dominan dan pita tepi
18 piksel masih SDF per piksel. Bayangan, isi alfa, kg
kotak, tata, dan pegas juga di bawah 5× median pada sesi
bising ini; beberapa melewati 5× pada min/min (kg, tata,
isi opak) tetapi itu tidak diklaim sebagai gerbang.
`bc_tangkap` in-place fase 18 (API lama, tanpa `u18_`)
median 172.447 µs untuk beban tangkap sama, rasio 4,1×
lawan median lama; selisihnya dari `u18_tangkap` adalah
turun resolusi khusus f=4 dan blok tepi.

Cek keluaran identik lama vs baru di semua repetisi:
tangkap −6607362902901432312, bayangan −7446842581078268735,
kaca 897849897358140551, isi opak −1094811099074245865,
isi alfa 8990324302774810336, kg −1805783604614569215,
sentuh 8188000, tata 121003600, gulir 2017840000,
pegas 3994342. Rentang mentah semua repetisi ada di
`fase18-mentah.txt`.

## Kebenaran dan regresi (sandbox x86_64)

- `uji/tes_fase18_berry_cair.vu` **FASE18_LULUS 26 cek**
  rc 0: akar dan SDF sama lama sapuan; checksum tangkap dan
  adegan baku sama acuan yang ditanam dari kode lama fase 17
  (kabur −6607362902901432312, adegan 727067439914691728,
  kg 6922477845828774927); adegan lawan lama sembilan
  geometri (baku, latar terang rim gelap, kecil f2, klip
  negatif f3, rad besar f1, rad nol f8, rad raksasa tint
  alfa besar, ganjil f7, panel sempit); kabur satu putaran
  mendatar/tegak/nilai lain; alfa isi/bayangan sapuan
  −5..300; kanvas nol ditolak; kg kotak lawan referensi
  titik blend per piksel delapan kasus termasuk alfa
  0/255/300, rad 0/500, klip negatif, rgb di luar 24 bit,
  lebar nol; indeks sentuh lawan pindai balik 500 titik
  termasuk kotak besar, luar area, ukuran nol, penuh
  fail-closed; tata/gulir/pegas batch sama lama termasuk
  parameter rusak.
- Regresi: `tes_fase17_situs_jaringan` FASE17_LULUS 47 cek
  rc 0 di pohon fase 18.
- CLI: `br-x86_64 bangun` di direktori tanpa `berries.vue`
  rc 1 dengan saran jalankan langsung; `br-x86_64 jalankan
  halo.vu` langsung mencetak halo rc 0. Di sandbox ini
  `bin/br` adalah biner ARM64, jadi uji sandbox memakai
  `bin/br-x86_64` sama laporan fase 17.

## Reproduksi persis

```text
cd ~/workspace/vue-lang-fase18
taskset -c 2 ./bin/br-x86_64 jalankan uji/tes_fase18_berry_cair.vu
taskset -c 2 ./bin/br-x86_64 jalankan uji/tes_fase17_situs_jaringan.vu
cd ~/workspace
taskset -c 2 ./vue-lang-fase18/bin/br-x86_64 jalankan vue-lang-fase18/benchmark/fase18/bench_baru.vu
taskset -c 2 ./vue-lang-fase18/bin/br-x86_64 jalankan vue-lang-fase18/benchmark/fase18/bench_lama.vu
```

## Sisa celah jujur

- Ini render CPU sandbox x86_64 saja. Bukan klaim 120 fps,
  bukan klaim liquid glass 99% mirip iOS, bukan klaim HD di
  HP. WebGPU/WebGL2 hidup di browser HP belum teruji;
  jalur GPU shader/jalur tidak disentuh fase ini.
- Kaca panel CPU masih ~28 ms per panel 400×300 pada median
  sesi bising ini (baru), jauh dari anggaran frame 8,3 ms
  untuk 120 fps; tanpa GPU atau cache latar yang tidak
  berubah antar frame, kaca penuh per frame belum layak.
  Cache kotor/dirty-region antar frame belum ada: tangkap
  dan kaca tetap dihitung ulang penuh tiap panggilan.
- Duplikasi cair berry vs ui tetap ada dan perilakunya
  beda tipis (rim gelap, jalan pintas pedalaman);
  `u18_kaca` paritas versi ui, bukan versi berry.
  Menyatukan keduanya pekerjaan terpisah berisiko paritas.
- Indeks sentuh statis: kotak tidak bisa dipindah/dihapus
  sesudah daftar, daftar ulang perlu indeks baru; kotak
  besar selalu dipindai linear dari daftar besar.
- Pegas batch tetap memindai semua pegas tiap langkah;
  pegas yang berosilasi bilangan bulat tidak pernah diam
  persis sehingga lewati-diam jarang kena. Daftar aktif
  persisten belum dibuat.
- Tata batch hanya baris vertikal satu kolom; tata grid/
  fleksibel multi-kolom belum ada. Gulir jendela hanya
  tinggi item seragam sama `dg_*` lama.
- Belum push, belum uji Termux ARM64 asli dari pekerja ini,
  workflow macOS bukan bagian pekerjaan ini.
