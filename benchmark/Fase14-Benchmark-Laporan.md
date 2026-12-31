# Laporan Benchmark Fase 14 — stdlib JSON/gambar-PNG/teks/berkas

Tanggal: 2027-01-01. Baseline fase 13 (`~/workspace/vue-lang-fase13`,
tidak diubah), pohon fase 14. Sandbox x86_64 saja; Termux/macOS
pekerja lain. Biner `br-x86_64` identik kedua pohon
(`31d0d27a…`), compiler identik (`752dc094…`); pembeda murni
stdlib `.vu`. Metode: `taskset -c 2`, waktu internal program
(`waktu::sekarang_ns`), 7 repetisi proses per program, A/B
berselang dibalik tiap repetisi, median. Baseline A/B final
memakai salinan stdlib fase 13 di luar pohon (impor relatif
`../base/...`) melawan stdlib fase 14 di pohon, program bench
yang sama persis. Angka baseline awal sesi (sebelum perubahan,
biner fase 13 di pohon fase 14 yang stdlib-nya masih identik
fase 13) konsisten dengan A/B final.

## Audit bottleneck

- `jc_ambil` (json_cepat) jalan rantai saudara tiap panggilan:
  ambil semua kunci objek 5000 kunci = O(n²), terukur 330,6 ms.
  Builtin `json::ambil_angka` memindai ulang teks tiap panggilan.
- `json_buat` konkatenasi per byte (`out = out + ch` +
  `teks::dari_byte` per byte): escape 216.400 byte 3,2 ms.
- Sandi PNG membangun ulang tabel CRC iris-16 (4096 entri) dan
  mengalok keluaran tiap panggilan; untuk PNG kecil 128×128
  itu bagian nyata dari 184 µs/sandi.
- Konkatenasi teks compiler ternyata sudah amortisasi
  (30.000 potong 8 byte = 539 µs, mengalahkan loop pd3
  1.273 µs) — builder arena generik BUKAN kemenangan; yang
  lambat adalah pola berulang per potongan dan tulis berkas
  per baris (buka/tulis/tutup + salin isi tumbuh: 38,7 ms
  untuk 2000 baris, berkas kecil tulis+baca 36,5 ms/2000).
- JSON urai/tulis tape dan PNG buka/sandi besar sudah cepat
  (fase 10/11), tidak disentuh selain refactor inti sandi.

## Lima hal baru fase 14

1. **Indeks hash kunci objek** `jc_indeks_buat/ambil/jumlah/bebas`
   (`stdlib/data/json_cepat.vu`): tabel alamat terbuka beban
   ≤½, FNV-1a+mix, duplikat pertama menang persis `jc_ambil`,
   kunci berescape tidak cocok sama seperti `jc_ambil`,
   fail-closed bukan objek/anak >1.048.576/dokumen mati.
2. **`json_buat` jalur penyangga satu alokasi**
   (`stdlib/data/json_buat.vu`, API sama): run bersih dipindai
   SWAR 16 byte, disimpan u64; kv/objek satu penyangga;
   batas sumber >256 MiB ditolak teks kosong. Kini butuh
   `masukan <mem>` dan `<bit>` sebelum impor (pola json_cepat).
3. **Sandi PNG pool** `gc_png_sandi_rgba_pool/bebas_pool`
   (`stdlib/gambar/gambar_cepat.vu`): tabel CRC dibangun sekali
   disimpan di pool, keluaran arena pool; byte keluaran persis
   jalur biasa. Wajib `gc_png_sandi_bebas_pool`.
4. **Penulis berkas batch** `bc_penulis_*` + `bc_jalur_aman` +
   `bc_baca_batas` (`stdlib/sistem/berkas_cepat.vu` baru):
   tampung arena tumbuh ganda, simpan sekali; maks ≤64 MiB
   fail-closed galat lengket; simpan menolak segmen `..`,
   byte nol, `\`, jalur >4096 (leksikal; symlink urusan
   Perify/OS). `bc_baca_batas` menolak isi lewat maks
   (catatan: `berkas::baca` tetap mengalok dulu).
5. **`pd3_tambah_ulang`** (`stdlib/sistem/penyangga_dinamis.vu`):
   pola disalin sekali lalu digandakan salin u64; total
   >256 MiB dan kali negatif ditolak tanpa mengubah isi.

## Angka A/B sesi sama (median 7x, µs)

| Area | Fase 13 | Fase 14 | Rasio |
|---|---:|---:|---:|
| **Ambil 5000 kunci terbalik objek 68.891 B — gerbang fokus** (`jc_ambil` → `jc_indeks_ambil`) | 330.647 | 600 | **551×** |
| Indeks bangun+ambil 5000 (bangun 444 + ambil 600) | 330.647 | 1.044 | 317× |
| Berkas 2000 baris tulis-ulang-tumbuh → batch simpan sekali (isi akhir 84.000 B hash sama) | 38.693 | 406 | 95× |
| Pola 8 B ×30.000 loop pd3 → `pd3_tambah_ulang` (240.000 B) | 1.273 | 50 | 25× |
| Pola sama lawan konkatenasi compiler | 539 | 50 | 11× |
| `json_kv_teks` nilai 216.400 B ×10 | 143.981 median (min 34.579, derau besar) | 8.155 | 17,7× median, 4,2× lawan min — jangan klaim 17× |
| `json_escape` 216.400 B ×10 (cek hash sama) | 32.129 | 8.565 | 3,75× (<5×) |
| Sandi PNG 128×128 ×200 biasa → pool (cek byte sama) | 36.932 | 33.376 | 1,11× (<5×) |
| JSON urai objek 5000 kunci | 620 | 613 | 1,01× paritas |
| JSON tulis ×100 | 7.902 | 7.795 | 1,01× paritas |
| `jc_ambil` API lama (tidak diubah) | 330.647 | 330.858 | 1,00× paritas |
| Sandi PNG 128 biasa / 1024×1024 ×5 | 36.932 / 78.808 | 37.002 / 78.035 | paritas |
| Buka PNG 128 ×200 | 5.932 | 5.991 | 0,99× paritas |
| Konkatenasi 30k / loop pd3 / berkas tumbuh / berkas kecil (jalur lama) | 539 / 1.273 / 38.693 / 36.456 | 582 / 1.295 / 38.953 / 36.770 | paritas dalam derau |

Vonis jujur: gerbang fokus **lulus jauh di atas 5×** (551×
ambil, 317× termasuk bangun indeks). Escape 3,75× dan sandi
PNG pool 1,11× **di bawah 5×**, tidak diklaim 5×. Semua area
lama lain paritas. Beban: JSON objek 5000 kunci 68.891 byte;
escape sumber 216.400 byte pola huruf + kutip/garis miring
tiap 1000 byte; PNG 128×128 dan 1024×1024 RGBA pola tetap
sandi tersimpan; teks 240.000 byte; berkas 2000 baris 42 byte.

Mentah gerbang fokus (µs): fase 13 `jc_ambil5000` =
328546; 330647; 378139; 329917; 327990; 335587; 345874.
Fase 14 `jc_indeks_ambil5000` = 576; 600; 596; 581; 608;
632; 694. Bangun indeks = 470; 440; 433; 498; 453; 438; 444.

## Kebenaran dan regresi (sandbox x86_64)

- Cek hash keluaran identik sebelum/sesudah: escape
  `7862734339618205411`, kv `-4660341733476186741`, PNG128
  `4660997227772484472`, PNG1024 `3205075912292518873`,
  berkas batch vs tumbuh SHA-256 sama
  `199b05a68fce83b63bd5a0e919b592d312b387255624a4b495fba1a070f3b5f4`.
- `uji/tes_fase14_json_png_teks_berkas.vu` FASE14_LULUS
  (51 cek): escape kosong/khusus/kontrol/unicode, angka
  terkecil/terbesar, indeks duplikat/kunci kosong/hilang/
  bebas ganda/larik ditolak, JSON rusak/kosong/potong
  ditolak, PNG pool byte sama/PNG rusak ditolak/ukuran
  raksasa ditolak, ulang nol/negatif/raksasa/kosong, jalur
  traversal ditolak, penulis lewat maks galat lengket,
  baca batas lewat/hilang kosong.
- Regresi hijau: `uji/tes_modul_json.vu` (Budi/21/-15/
  Pemalang/0), `uji/tes_pool_json_png_fase10.vu` POOL10_LULUS,
  `contoh/dasar/helo.vu`, `benchmark/gambar-json/uji_json_cepat.vu`
  gagal 0, `uji_gambar_cepat.vu` gagal 0. Perify menolak
  impor absolut dan literal traversal di akses berkas
  (terbukti saat menulis uji).

## Reproduksi persis

```text
cd ~/workspace/vue-lang-fase14
taskset -c 2 ./bin/br-x86_64 jalankan benchmark/fase14/bench_json_buat.vu
taskset -c 2 ./bin/br-x86_64 jalankan benchmark/fase14/bench_json_ambil.vu
taskset -c 2 ./bin/br-x86_64 jalankan benchmark/fase14/bench_png.vu
taskset -c 2 ./bin/br-x86_64 jalankan benchmark/fase14/bench_teks_berkas.vu
taskset -c 2 ./bin/br-x86_64 jalankan benchmark/fase14/bench_baru.vu
taskset -c 2 ./bin/br-x86_64 jalankan uji/tes_fase14_json_png_teks_berkas.vu
taskset -c 2 ./bin/br-x86_64 jalankan uji/tes_modul_json.vu
taskset -c 2 ./bin/br-x86_64 jalankan uji/tes_pool_json_png_fase10.vu
```

Baseline fase 13: salin `stdlib/{data,gambar,sistem}` fase 13
ke direktori luar, arahkan impor bench ke salinan itu
(`../../stdlib/` → `../base/`), jalankan dengan biner fase 13,
berselang dengan pohon fase 14, 7 repetisi, median.

## Sisa celah jujur

- Escape dibatasi `teks::byte_di` per byte (3,75×); tanpa
  akses memori teks langsung tidak tembus 5× di jalur ini.
- Sandi PNG pool hanya 1,11×; inti sandi (CRC+Adler+salin)
  mendominasi, bukan tabel. PNG tetap blok tersimpan
  (berkas besar), deflate belum ada.
- Indeks hanya untuk simpul objek yang sudah diurai; kunci
  berescape tetap tidak cocok (sama `jc_ambil`); indeks
  wajib dibebaskan sebelum dokumen.
- `json_buat` kini butuh `masukan <mem>`+`<bit>`; pengimpor
  lama tanpa itu akan gagal kompilasi dengan jelas.
- `bc_baca_batas` mengalok isi dulu baru cek maks;
  `bc_jalur_aman` leksikal, bukan anti-symlink.
- Belum teruji Termux ARM64 asli dan macOS (pekerja lain);
  belum push.
