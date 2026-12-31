# Benchmark pematangan stdlib (slice C)

Harness `.vu` di direktori ini mengukur stdlib pohon ini lawan
stdlib fase 11 pada sesi yang sama. Compiler kedua varian sama
persis (`br-x86_64` dan `vue-elf64-x86_64` identik antarpohon),
jadi selisih hanya dari stdlib. Varian fase 11 dibuat penggerak
ukur dengan mengganti awalan impor `../../stdlib/` menjadi
`../../../vue-lang-fase11/stdlib/` pada salinan harness sementara;
berkas harness di repo selalu mengimpor stdlib pohon ini.

Metode: ELF hasil kompilasi dijalankan bergantian urutan dibalik
tiap putaran, dipin satu CPU, tiap harness melaporkan terbaik
dari beberapa putaran internal. Angka mentah per putaran ada di
`benchmark/Mateng-Benchmark-Mentah.csv`, ringkasan median di
`benchmark/Mateng-Benchmark-Laporan.md`. Host ukur dipakai
bersama pekerjaan lain sehingga angka mutlak bergeser antarwaktu;
rasio A/B selang-seling sesi sama yang dipakai, bukan angka
mutlak antar-sesi.

## Fixture di luar paket

Fixture dibuat alat ukur eksternal di `/tmp/gj`, tidak menjadi
sumber atau paket resmi:

- `data.json` 2.851.273 byte, sha256 `c3560e85…`: larik 20.000
  objek, 10 anggota per objek (`id`, `nama`, `harga`, `stok`,
  `aktif`, `skor`, `kota`, `berat`, `promo`, `kode`), 220.001
  simpul, padat tanpa spasi.
- `gambar.png` 2.512.160 byte, sha256 `dbf5c344…`: PNG PIL
  1024x1024 RGBA pola gradien dan butir hash deterministik yang
  sama dengan harness gambar lama.
- `batch.glb` 401.152 byte, sha256 `47f628a1…`: GLB satu node
  mesh satu primitif material PBR dengan 10.000 instance
  `EXT_mesh_gpu_instancing` (geser, putar, skala).
- PNG varian kecil untuk `uji_kebenaran.vu`: abu, RGB, palet,
  abu+alfa, RGBA 1x1, kedalaman 16, palet dan abu dengan tRNS,
  palet 1/2 bit, abu 2/4 bit, ukuran 37x23 kecuali yang disebut.

## Harness

- `bench_json.vu` — urai mem, urai+tulis, tulis saja, urai teks,
  urai pool, tulis pool. Jalur pool dan non-pool dicatat terpisah.
- `bench_png.vu` — buka PNG non-pool dan pool, resize 512 dan 640.
- `bench_fluida.vu` — satu langkah 20.000 partikel grid hash.
- `bench_batch.vu` — kemas batch GLB 10.000 instance. Iterasi
  dibatasi dua per putaran karena teks biner besar berulang
  menumpuk di arena teks runtime.
- `bench_audio.vu` — encode WAV stereo 48 kHz satu detik,
  iterasi dibatasi alasan yang sama.
- `uji_kebenaran.vu` — kasus tepi JSON, PNG varian, resize tepi,
  WAV, fluida, websocket, f32/akar; keluaran label nilai
  dibandingkan antarvarian dan pembanding luar.
- fib memakai `benchmark/fib.vu` yang sudah ada.

Pembanding luar hanya alat ukur: Node `JSON.parse`/`stringify`
dan PIL decode/resize pada fixture yang sama. Kesetaraan jujur:
penulis JSON Vue mempertahankan leksem persis sedangkan Node
menormalkan keluaran; resize Vue bilinear titik sampel sedangkan
PIL bilinear memakai kernel segitiga berskala saat mengecilkan;
decode PIL termasuk `tobytes()`.
