# Bagian A — Cherry Fase 1: Compiler WASM Matang + Situs

Kerja hanya di salinan `vue-lang-cherry-fase1-a` (baseline
`vue-lang-cherry-fase0` tidak diubah, terbukti diff). Native Vue `.vu`
semua, tepat 1 `install.sh`, Perify wajib fail-closed, on-demand
(impor host hanya yang dipakai + DCE), sintaks biasa Vue full Indo,
`.md` dipertahankan, repo bersih dari artefak bangun. Tidak push,
tidak paket.

## Compiler WASM (`cherry-fase1/a-wasm-situs/wasm-situs.vu`, 3572 baris)

Baru matang dari Fase 0:

- **Larik angka**: `a := larik::baru(n)` (kapasitas statis 256,
  dijepit, isi nol), `larik::ubah/ambil` berbatas aman (luar rentang
  diabaikan/`0`), `larik::panjang`, parameter + `hasil larik`.
  Daerah statis per deklarasi mulai 16384 (sesudah buffer batch
  Cherry), Perify menolak melampaui 61000.
- **Teks**: variabel lokal, `hasil teks` (dua i32 alamat+panjang),
  `teks::panjang`, `teks::byte_di` (luar rentang `-1`),
  `teks::ubah(id, variabel)`, awalan variabel di `ubah_angka`,
  `arus::baris(teks)`. Salah jenis teks/larik dipakai sebagai angka
  ditolak Perify.
- **Komponen pakai ulang**: `komponen kartu { ... }` lalu
  `kartu { judul = "..." @klik = tambah }`; prop diteruskan ke
  definisi (nilai ditulis nama prop), event lewat prop
  klik/kirim/seret/cubit, id dalam definisi diberi akhiran nomor
  pakai, bersarang maks 8, definisi sebelum pemakaian.
- **Event**: `@klik`, `@kirim` (lama) + `@seret = f(x, y)` pointer
  ditekan-bergerak koordinat relatif elemen, `@cubit = f(skala)`
  dua pointer skala milli 1000=awal + roda ctrl. Ekspor WASM baru
  `tangani_seret(idx, x, y)`, `tangani_cubit(idx, skala)`. Perify
  membatasi parameter penangan seret maks 2, cubit maks 1.
- **Situs**: halaman/teks/tombol/formulir lama + `tautan::biasa`
  (alamat diperiksa Perify + host), `bidang::sandi`, `bidang::angka`,
  id elemen ganda ditolak. `situs::ambil` relatif/https + cache.
- **Renderer**: `gpu::otomatis` fallback CPU, `gpu::mati` CPU,
  `gpu::webgpu` **ketat** — gagal terang di status, tanpa fallback
  CPU diam-diam. Buffer instance Cherry Fase 0 dipertahankan.

Verifikasi WASM (Node stub host, bukan peramban hidup):
`WebAssembly.validate` true, `utama.wasm` 5428 B, 10 ekspor.
`mulai()` log larik awal 24, teks hasil `dunia`, byte_di 100.
5x klik komponen: `Hitungan: 5`, `Total larik: 40` (larik
[5,10,15,10], ubah indeks 99 diabaikan, ambil -1 = 0).
Seret (123,45) dan cubit 1500 mengubah label persis. Ambil
`pesan.txt`, kirim formulir, batch 5000 kubus ptr 8192 sudut benar.
Host JS 3 contoh lolos `node --check`. Negatif Perify rc=1 tanpa
wasm ditulis: id ganda, tautan `javascript:`, penangan seret
3 parameter, API asing `jaringan::sambung`, komponen tidak dikenal.
Contoh: `contoh/utama.vu`, `gpu-mati.vu` (2227 B), `gpu-webgpu.vu`.

## Backend native situs (`stdlib/situs/situs.vu` + contoh)

Rute `:param`/`*`, sesi cookie HttpOnly SameSite, CSRF turunan
rahasia, framing ketat (lama) + **keep-alive sekuensial**:
`situs_terima_lanjut`, `situs_minta_tetap` (HTTP/1.1 bawaan tetap,
`Connection: close` dihormati), `situs_kirim_*_tetap`, maks 1000
request/koneksi di contoh, cache isi halaman + sehat.
Curl nyata x86_64: dua URL satu koneksi keep-alive, `/api/sehat`,
`/api/sapa`, sesi+CSRF sah `gema` 200, CSRF salah 403,
`/api/pengguna/42`, beranda 2124 B.

Benchmark HTTP loopback x86_64 host bersama, server satu utas
sekuensial, log per request tetap menyala:

| Beban | req/s | p50 ms | p95 ms | p99 ms |
|---|---:|---:|---:|---:|
| GET /api/sehat keep-alive 2000 | 6350 | 0,10 | 0,14 | 0,27 |
| GET /api/sehat close 1000 | 3551 | 0,16 | 0,27 | 0,55 |
| GET / keep-alive 1000 | 5574 | 0,10 | 0,19 | 0,37 |
| GET /api/sapa keep-alive | 5247 | 0,11 | 0,17 | 0,33 |
| GET 404 keep-alive | 7895 | 0,11 | 0,21 | 0,40 |
| sehat close konkurensi 10 | 4024 | 2,10 | 4,35 | 13,6 |
| sehat close konkurensi 50 | 839 | 4,35 | 13,2 | 1054 |

Keep-alive 1,79x close pada run yang sama. Angka mutlak jauh di
atas Fase 0 (602 req/s) sebagian karena host bersama lebih
tenang — jangan klaim 10x. p99 konkurensi 50 tetap ±1 detik:
backlog `listen` runtime `jaringan::server_buka` hanya 16
(terbaca di `arsitek-vu/elf-x86_64.vu`), ledakan 50 koneksi
menabrak retransmisi SYN 1 detik. Perbaikannya di runtime
compiler (backlog 128, x86_64+ARM64) + bangun ulang `br`, di
luar cakupan A dan belum dilakukan. Satu klien keep-alive juga
memonopoli server sampai timeout lanjut 250 ms di contoh.

## JSON target 5x (`stdlib/data/json_cepat.vu`)

Optimasi ulang: arena `mem::alok` terjamin nol sehingga 16 tulis
nol bidang simpul dibuang, tulis langsung anak-pertama/tutup wadah,
kapasitas awal `n/8` diulang `n/2` bila JSON padat (uji padat
10000 angka = 10001 simpul lulus), cek kapasitas simpul
angka/bool/null yang sebelumnya hilang ditutup, panggilan sisa
angka dipangkas untuk bilangan bulat. SWAR pindai teks dicoba dan
**dibuang** karena malah 22,9→34,7 ms (bit:: tidak sebaris murah).

Beban mandiri `cherry-fase1/benchmark/json-fase1.vu`: 2.675.781 B,
20.000 objek, 240.001 simpul, terbaik 7 putaran x20, dua run
berdekatan lawan Node v24 bentuk data sama:

| Operasi | Vue ms | Node ms | Rasio |
|---|---:|---:|---:|
| Urai saja | 22,9–23,2 | 20,5–20,6 | 0,90x |
| Urai + tulis | 30,4–31,4 | 32,2–32,5 | 1,05x |
| Tulis saja | 6,9 | 11,8–16,4 | 1,7–2,4x |

Sebelum optimasi run pertama urai 24,1 ms. **Target 5x belum
tercapai** di operasi mana pun lawan Node; urai masih kalah
tipis. Kesetaraan tidak persis: Vue tape nol-salin mempertahankan
leksem, Node membuat objek JS. Host bersama membuat angka
mutlak bergoyang besar antarmenit (run lain urai 31,6 ms saat
host sibuk), rasio berdekatan yang dikutip. Uji lama
`benchmark/gambar-json/uji_json_cepat.vu` tetap hijau semua.

## Verifikasi gerbang

- `br bangun` akar: **Perify 100/100**, 54 berkas, 249 VDK +
  53 inti, offline, 108 detik.
- `br bangun` contoh situs_biasa: Perify ketat lolos.
- Diff lawan baseline hanya: `cherry-fase1/` baru,
  `stdlib/situs/situs.vu`, `stdlib/situs/README.md`,
  `contoh/situs_biasa/utama.vu`, `stdlib/data/json_cepat.vu`.

## Batas jujur

- Belum teruji peramban hidup/WebGPU asli dan Termux/ARM64
  perangkat asli; WASM teruji Node stub host + sintaks host.
- Angka i32 saja; teks tanpa gabung `a + b`; larik angka saja
  kapasitas 256/deklarasi tanpa bebas; keadaan global angka saja.
- Komponen: prop hanya literal/nama, id dalam definisi tidak bisa
  dituju `teks::ubah` (berakhiran nomor), definisi sebelum pakai.
- Backend satu utas sekuensial, tanpa pipelining, sesi maks 16
  slot bergilir, backlog listen 16 (p99 konkurensi di atas).
- JSON 5x belum tercapai; API teks masih salin per byte dan
  kapasitas `n/2`.
