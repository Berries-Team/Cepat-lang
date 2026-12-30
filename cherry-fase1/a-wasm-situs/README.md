# Cherry Fase 1 Bagian A — Compiler WASM + Situs

Compiler `.vu` native dari subset Vue full Indo ke WebAssembly + host
peramban hasil generate. Pemakai hanya menulis `.vu`; tidak ada HTML,
CSS, atau JavaScript tulisan pemakai. Tepat satu `install.sh` di akar
pohon, Perify fail-closed, subsistem on-demand (impor host hanya yang
dipakai, DCE fungsi tidak terjangkau).

## Jalankan

```text
./bin/br-x86_64 jalankan cherry-fase1/wasm-situs.vu \
  cherry-fase1/a-wasm-situs/contoh/utama.vu hasil/utama.wasm hasil/index.html
```

Lalu layani folder hasil lewat HTTP statis apa pun dan buka
`index.html`. `situs::ambil("pesan.txt", ...)` mengambil berkas relatif
yang sama foldernya.

## Subset bahasa matang fase 1

- `angka` (i32), `logika` (`benar`/`salah`, `dan`/`atau`/`tidak`),
  perbandingan, `+ - * / %`, kurung.
- `teks`: literal, variabel lokal, parameter, `hasil teks`,
  `teks::panjang(x)`, `teks::byte_di(x, i)` (di luar rentang `-1`),
  `teks::ubah(id, teks)`, `teks::ubah_angka(id, awalan, angka)`,
  `arus::baris(teks-atau-angka)`. Gabung teks `a + b` belum ada.
- `larik` angka: `a := larik::baru(n)` (kapasitas statis 256,
  `n` dijepit 0..256, isi nol), `larik::ubah(a, i, v)` dan
  `larik::ambil(a, i)` berbatas aman (di luar rentang diabaikan/`0`),
  `larik::panjang(a)`, parameter dan `hasil larik`. Daerah larik
  statis per deklarasi di memori WASM mulai 16384; tidak ada bebas/GC.
- Fungsi `f nama(param: jenis) hasil jenis`, rekursi, `kalau` /
  `kalau tidak` / `kalau tidak kalau`, `selama`, `balik`.
- Keadaan global angka: `situs::keadaan_ambil("nama")`,
  `situs::keadaan_atur("nama", nilai)`.
- `situs::ambil(url, id)`: URL relatif atau `https://` saja
  (Perify), hasil masuk teks elemen, cache per URL di host.

## Blok situs

`halaman::dasar { judul renderer }`, `judul_besar::teks`,
`teks::biasa`, `tombol::bulat`, `tautan::biasa { isi alamat }`
(alamat diperiksa Perify), `kanvas::dasar`, `adegan::dasar` +
`kamera::bebas` + `kubus::kaca`, `formulir::dasar` + `bidang::teks` /
`bidang::surel` / `bidang::sandi` / `bidang::angka` + `tombol::kirim`.
Id elemen ganda ditolak Perify.

## Komponen pakai ulang

```text
komponen kartu {
    judul_besar::teks { isi = judul }
    tombol::bulat { isi = tombol @klik = klik }
}
kartu { judul = "Halo" tombol = "Tekan" @klik = tambah }
```

Nilai properti di definisi ditulis nama prop tanpa kutip; event
diteruskan lewat prop `klik`/`kirim`/`seret`/`cubit`. Id di dalam
definisi diberi akhiran nomor pakai agar tidak ganda. Bersarang
maksimal 8 tingkat. Definisi harus sebelum pemakaian.

## Event

- `@klik = fungsi` tanpa parameter wajib.
- `@kirim = fungsi` pada formulir, host mencegah kirim bawaan.
- `@seret = fungsi(x: angka, y: angka)`: pointer ditekan lalu
  bergerak, koordinat relatif elemen.
- `@cubit = fungsi(skala: angka)`: dua pointer, skala milli
  (1000 = jarak awal), atau roda tetikus dengan ctrl.

## Renderer

`renderer = gpu::otomatis` (WebGPU bila ada, CPU bila gagal),
`gpu::mati` (CPU), `gpu::webgpu` (ketat: gagal terang di status,
tanpa fallback CPU diam-diam). Juga bisa dipanggil `gpu::otomatis()`
dan kawan-kawan di `fu`. Adegan Cherry: buffer instance satu float
sudut per kubus, satu draw WebGPU instanced, rentang kotor/jendela,
on-demand saat sembunyi/luar layar/termal/idle.

## Backend native

Backend situs native ada di `stdlib/situs/situs.vu` di atas modul
`jaringan`: rute pola `:param`/`*`, sesi cookie HttpOnly SameSite,
CSRF turunan rahasia backend, framing HTTP ketat, keep-alive
sekuensial (`situs_terima_lanjut`, `situs_kirim_*_tetap`,
`situs_minta_tetap`). Contoh: `contoh/situs_biasa/` (`br bangun`
di folder itu, Perify ketat).

## Batas jujur

Lihat `cherry-fase1/LAPORAN-A.md`.
