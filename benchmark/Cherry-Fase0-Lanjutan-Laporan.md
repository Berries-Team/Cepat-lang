# Cherry Fase 0 Lanjutan — Lebih Cepat Semuanya

Target Gagahs: mentah efisien super cepat, bukan hemat baterai/thermal
(urusan game). Implementasi native `.vu` semua; pembanding eksternal
hanya alat ukur di luar paket. Tepat 1 `install.sh`. Bukan paket rilis.

## Gambar + JSON (target 5×)

Baru `stdlib/data/json_cepat.vu` (tape arena nol-salin) dan
`stdlib/gambar/gambar_cepat.vu` (resize SWAR, blur jendela geser,
PNG encode/decode native). JSON parse 2288,8→23,3 ms (≈98× lama,
setara Node), parse+tulis 7555→31,5 ms, tulis 8,2 ms lawan Node 10,7.
Resize 1024→512 3,6 ms lawan PIL 14,2 (≈3,9×). Blur r8 39,5 lawan
PIL 34,7. PNG encode 19,9 lawan PIL stored 130,4 (≈6,5×, berkas
lebih besar), PNG decode 135 lawan PIL 111,7.
Jujur: 5× belum semua operasi; parse/blur/decode belum mengalahkan
pembanding. Celah lama JSON O(k²) dan gambar stub diperbaiki.

## Sistem: teks/hash/kripto/HTTP/DB/kompresi/regex

21 berkas `.vu` dioptimasi. Sebelum→sesudah ms: crc32 412,7→6,5,
murmur 187,4→10,2, base64 106→12,6, ws_mask 72,6→0,74,
sha256 64k 325,8→54,8, chacha 205,7→44,8, json_urai 1064,7→13,0,
json_ambil 11123→21,8, regex_cari 28,6→7,0, gzip_sandi 229,9→49,9,
gzip_buka 485,3→103, sqlite_pindai 449,5→7,1, sha512 350,7→33,6.
Celah: impor modul rusak, Murmur3 salah algoritma, anggaran regex
sekali pakai, JSON/SQLite O(n²), indeks SQLite tanpa batas.
Pembanding C-backed tetap jauh lebih cepat di kripto/gzip buka.

## Compiler i64/skalar/f32/startup

Slot register x86_64, fused assignment/mem, desimal f32 paritas
x86_64+ARM64 (literal, operator, intrinsik, stdlib cetak).
loopdep 1,00× C++, hash 1,02×, fib 2,48×, matriks i64 3,0×
(membaik dari 11×), transform i64 2,4×, desimal loop 4,16×.
Startup 983 µs, compile kecil ±4 ms, self-compile 460 ms.
Self-host genB=genC x86_64 dan ARM64 emulasi identik.
Gerbang 1,5× internal matriks/transform/desimal belum lulus.

## WASM vs Three.js + situs

Buffer instance terintegrasi utama.wasm/host WebGPU instanced
1 draw, on-demand rentang kotor. CPU update 5000 kubus p50
0,023 ms lawan Three InstancedMesh 0,634–0,642 (≈27×), upload
19,5 lawan 312,5 KB. Bukan bingkai total, GPU belum terukur,
10× total tidak diklaim. Situs backend HTTP native 423–862 req/s
loopback, konkurensi 50 bottleneck terima sekuensial p99 ±1020 ms.

## Verifikasi

`br bangun` akar 54 berkas, 249 VDK + 53 inti, offline,
Perify 100/100. Audit: 0 bahasa lain, tepat 1 `install.sh`,
`.md` dipertahankan, repo bersih.
Belum teruji Termux/Android asli dan peramban/WebGPU hidup.
