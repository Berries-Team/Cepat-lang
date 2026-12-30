# Benchmark publik Vue-Lang

Benchmark ini reproduksibel dan jujur: output tiap mode diverifikasi
terhadap nilai yang diketahui sebelum angka dicatat, dan setiap CSV wajib
disertai metadata lingkungan. Angka tanpa mesin/repetisi/versi pembanding
tidak boleh dikutip.

## Jalankan

Pengukur dan pembungkus publiknya adalah program Vue (3.1 FULL VUE).
Dari akar repo, kompilasi `benchmark/publik.vu` dengan compiler
arsitekturmu lalu jalankan binernya:

```sh
cp benchmark/publik.vu sementara/v5_masukan.vu
./bin/vue-elf64-x86_64        # atau vue-elf64-arm64 di Termux
chmod +x sementara/v5_keluaran.elf
./sementara/v5_keluaran.elf <label> [reps]   # default reps 7, startup 30
```

Syarat: `bin/vue-elf64-x86_64` (atau `bin/vue-elf64-arm64` di Termux),
`gcc`, `clang`. Hasil: `benchmark/hasil-<label>.csv` +
`benchmark/hasil-<label>.meta.json` (arsitektur, platform, versi
gcc/clang, tanggal, metode). Di baliknya `benchmark/ukur.vu`
membangun tiap mode `.vu` lewat compiler Vue dan `bench.c` yang setara
dengan `gcc -O2`/`clang -O2`, 1 pemanasan tidak dihitung, lalu
median+min dalam nanodetik. `bench.c` dan `bench.py` adalah
implementasi pembanding C/Python — memang harus berbahasa lain, bukan
alat Vue; `armrun.py` adalah emulator ARM64 host milik pemilik
silang/test. Runner lama yang tidak memverifikasi output sudah dihapus
di 3.1.

Mode: `alloc`, `loop`, `loopdep`, `fib`, `array`, `hash`, `startup`.

## Hasil contoh (Bagian D, 2026-12-29)

`hasil-contoh-3.0-d.csv` + `.meta.json`: x86_64, reps 3, compiler baseline
2.2.0. Ringkasan median apa adanya — Vue unggul di `startup`
(0,343 ms vs gccO2 0,922 ms) dan setara di `hash`, tetapi **jauh lebih
lambat** di `loop` (251,6 ms vs gccO2 3,3 ms / clangO2 1,4 ms), `alloc`,
dan `fib`. Itu celah optimasi yang memang dicari benchmark ini, bukan
angka yang disembunyikan. Biner Vue juga jauh lebih kecil (8192 byte vs
16384/16488 byte). Ulangi di mesinmu sebelum membandingkan.
