# Laporan Cherry Fase 4 Bagian B

Baseline disalin dari `~/workspace/vue-lang-cherry-fase3` ke
`~/workspace/vue-lang-cherry-fase4-b`. Semua sumber baru native
Vue `.vu`, sintaks biasa Vue full Indo, Smart On-Demand
Execution, dan Perify fail-closed. Tidak ada push dan tidak
ada paket rilis.

## Yang dibangun

### Impor model GLB/OBJ/STL diperluas

`stdlib/cherry/impor_model.vu` (1560 baris):

- Deteksi format `model_jenis` untuk OBJ, GLB, STL ASCII,
  dan STL biner, plus jumlah verteks dan segitiga.
- OBJ: normal, UV, grup, material, mtllib, triangulasi kipas
  muka bersudut banyak, indeks negatif relatif, bbox, dan
  `obj_sah` fail-closed. Desimal milli mendukung tanda,
  spasi/tab, dan eksponen.
- STL: ASCII dan biner, jumlah segitiga, verteks, normal,
  sidik, bbox, dan `stl_sah`. Biner diperiksa ukuran tepat
  `84 + count*50`.
- GLB: jumlah mesh, node, material, skin, animasi, tekstur,
  gambar, kamera, accessor, dan bufferView; atribut posisi,
  normal, UV, sendi, bobot, warna, tangen; pembaca accessor
  f32 dan bilangan bulat dengan `byteStride` dan
  `normalized`; bbox posisi dan batas accessor; sendi skin
  dan matriks inverse-bind; mesh/skin node; saluran, sampel,
  kunci, dan interpolasi animasi; warna material
  `baseColorFactor`; dan `glb_sah_ketat` yang memeriksa
  semua accessor dan batas indeks.

Batas jujur: parser GLB masih berbasis pencarian JSON teks
dan accessor pertama untuk atribut, belum loader scene graph
penuh. Blok web `model::dasar` adalah deklarasi anggaran
format/verteks/muka yang diperiksa Perify plus ekspor
`model_info`; berkas model belum di-fetch atau di-parse di
browser. FBX tidak dikerjakan karena tugas hanya
GLB/OBJ/STL.

### Fisika rigid body

Native `stdlib/cherry/fisika.vu`:

- Bola dan kotak AABB, satuan milli tetap, gravitasi,
  lantai, dinding, atap, pantul, gesek, massa terbalik,
  badan statis, dan tidur.
- Integrasi semi-implicit Euler, dt dijepit dan dipecah
  sublangkah sekitar 16 ms.
- Broadphase hash ruang seragam 27 sel tetangga yang
  dialokasikan malas saat langkah pertama membutuhkan
  tabrak pasangan; ember terpakai dibersihkan selektif.
- Narrowphase bola-bola, kotak-kotak AABB sumbu penetrasi
  minimum, dan bola-kotak titik terdekat termasuk pusat
  bola di dalam kotak.
- Impuls massa terbalik, restitusi, gesek tangensial,
  koreksi posisi, spawn massal deterministik, dan kemas
  batch.

WASM di `cherry-fase0/b-wasm-situs/wasm-situs.vu`:

- Blok `fisika::dasar` dengan properti `kapasitas`,
  `jumlah`, `benih`, `gravitasi`, `pantul`, `ukuran`.
- API `fisika::guncang()` dan `fisika::tabrak()`.
- Ekspor `fisika_mulai`, `fisika_langkah`, `fisika_jumlah`,
  `fisika_ptr`, `fisika_guncang` hanya diterbitkan bila
  blok dipakai.
- Spawn kisi deterministik bola/kotak bergantian, integrasi
  gravitasi, lantai/dinding/atap, hash ruang sel pangkat
  dua, tolak AABB awal, narrowphase bola/AABB/bola-kotak,
  impuls massa sama, pantul, gesek, tidur tumpukan, batas
  8 kontak terselesaikan per badan per langkah, dan batch
  f32 8 field per badan untuk host.
- Host menggambar bola sebagai lingkaran dan kotak sebagai
  persegi di kanvas CPU, mencatat tabrak ke profiler.

### Animasi tulang dan skinning

Native `stdlib/cherry/tulang.vu`:

- Hierarki sendi, keyframe translasi dan rotasi Euler,
  interpolasi linear, mode langkah, putar membungkus, FK,
  inverse-bind rigid, dan skin matrix.
- Skinning CPU sampai 4 pengaruh per verteks, bobot
  dinormalisasi, penyangga verteks dialokasikan malas.
- `tulang_langkah(dunia, 0)` tidak menghitung ulang bila
  waktu tidak berubah dan tidak kotor.

WASM:

- Blok `tulang::dasar` dengan properti `sendi`, `verteks`,
  `durasi`; API `tulang::waktu()`.
- Ekspor `tulang_mulai`, `tulang_langkah`, `tulang_ptr`,
  `tulang_waktu` hanya bila blok dipakai.
- Rantai prosedural 2D, 4 keyframe sudut per sendi,
  interpolasi linear, FK, cos/sin per sendi, skinning
  2 pengaruh, batch f32 4 field per verteks.
- Host menggambar verteks tulang sebagai titik.

Batas jujur: interpolasi rotasi native adalah Euler linear,
bukan quaternion slerp. WASM memakai rantai 2D prosedural
dan 2 pengaruh; native 3D Euler dan 4 pengaruh.

## Contoh

`contoh/game_fisika_cherry/` berisi `utama.vu`, `server.vu`,
`berries.vue`, `README.md`, dan hasil web. Adegan 720x405,
1200 badan fisika, 12 sendi, 6000 verteks tulang, deklarasi
model GLB 12000 verteks dan 8000 muka, profiler aktif, dan
tombol Guncang.

## Uji

Host x86_64, Berries/Vue-Lang 3.2.3:

- `uji/tes_cherry_fase4b.vu`: 99 pemeriksaan lolos,
  `UJI CHERRY FASE4B LOLOS SEMUA`. Mencakup jatuh gravitasi,
  tumbukan bola, tumpukan kotak, pantul bola-kotak, tidur
  dan dorong, dinding, penolakan masukan buruk, spawn dan
  kemas 2000 badan; sin/cos, rotasi 90 derajat, pose ikat,
  interpolasi 45 derajat, blend 50/50, putar membungkus,
  rantai 8 sendi 2000 verteks; OBJ quad/UV/normal/material/
  grup/indeks negatif/bbox/rusak/eksponen, STL ASCII dan
  biner, GLB kaya dengan skin, animasi, material, kamera,
  inverse-bind, dan sah ketat.
- Regresi `tes_cherry_impor_model`, `tes_cherry_ecs_aset2d`,
  dan `tes_cherry_profiler_overlay` lolos semua.
- WASM contoh fisika valid, 13510 byte. Ekspor dijalankan
  di Node: mulai 1200 badan dan 6000 verteks, 180 langkah,
  minY tepat di lantai, waktu tulang maju, `model_info`
  mengembalikan format 2, verteks 12000, muka 8000, dan
  guncang membangunkan 1200 badan.
- Tanpa blok fase 4, WASM `game_web` dan `game2d_cherry`
  identik byte-per-byte dengan compiler fase 3 dan valid.
- Perify menolak kapasitas fisika 100001, jumlah melebihi
  kapasitas, sendi tulang 1, format `model::fbx`, dan API
  `fisika::terbang`; keluaran tidak ditulis.
- JS host hasil generate lolos `node --check`.
- Server contoh lokal: `/` 200, `/utama.wasm` 200,
  `/api/sehat` hidup, `/api/skor` menjawab.
- Tepat satu `install.sh` di pohon; alat Node hanya di
  `/tmp`, bukan sumber atau paket.

## Benchmark

Metode: native `.vu` memakai `sistem::waktu_ms`, pemanasan
30 langkah fisika, lalu langkah 16 ms sampai minimal
300 ms dan 5 iterasi. WASM diukur di Node sebagai alat
eksternal di `/tmp`, pemanasan 30 langkah, median putaran
langkah 16 ms. Host bersama 1,5 CPU dan bising; angka WASM
fisika berubah besar antarputaran, jadi angka di bawah
adalah satu putaran median yang dicatat di `hasil.csv`,
bukan janji perangkat pengguna.

| Kategori | Jumlah | Mikro/langkah | Catatan |
| --- | ---: | ---: | --- |
| Fisika native | 10.000 | 8.571 | tabrak terakhir 11.808 |
| Fisika native | 100.000 | 362.800 | tabrak 507.244, tumpukan padat |
| Tulang native | 10.000 | 2.475 | 32 sendi, maks 4 pengaruh |
| Tulang native | 100.000 | 24.384 | 32 sendi, maks 4 pengaruh |
| Fisika WASM 720x405 | 10.000 | 13.170 | tabrak 16.941 |
| Fisika WASM 720x405 | 100.000 | 650.044 | tabrak 680.841, bukan realtime |
| Fisika WASM 2880x1620 | 100.000 | 343.472 | tabrak 472.518 |
| Tulang WASM | 10.000 | 191 | 32 sendi, 2 pengaruh |
| Tulang WASM | 100.000 | 1.888 | 32 sendi, 2 pengaruh |

Kesimpulan jujur: skinning WASM 100k verteks masuk anggaran
frame 16,7 ms dengan longgar, dan tulang native 100k
sekitar 24 ms. Fisika 10k badan padat berada di sekitar
9-13 ms. Fisika 100k badan dalam kotak kecil adalah
tumpukan sangat padat dengan ratusan ribu kontak per
langkah dan belum realtime di native maupun WASM; itu
bukan klaim 10x. Optimasi berikutnya yang masuk akal
adalah broadphase sort-based, pulau tidur yang lebih
agresif, dan solver kontak yang lebih ramping.

## Belum teruji

- Browser hidup WebGPU/WebGL2/Canvas2D untuk host fisika
  dan tulang.
- Termux/Android asli Gagahs.
- Pemuatan berkas GLB/OBJ/STL nyata dari web/host.
- FBX.
