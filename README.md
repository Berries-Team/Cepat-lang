# Vue-Lang

![Versi](https://img.shields.io/badge/versi-3.3.0-7c3aed)
![Lisensi](https://img.shields.io/badge/lisensi-Apache--2.0-blue)
![Bahasa](https://img.shields.io/badge/bahasa-Indonesia-red)
![Platform](https://img.shields.io/badge/platform-ARM64%20%7C%20x86__64-grey)
![Perify](https://img.shields.io/badge/Perify-aktif-16a34a)

Vue-Lang adalah bahasa pemrograman buatan Indonesia. Seluruh sintaks, kata kunci, dan pesan galatnya memakai bahasa Indonesia, dan berkas sumbernya memakai ekstensi `.vu`. Bahasa ini dirancang sebagai bahasa sistem yang berdiri sendiri: compiler, perkakas, dan pustakanya ditulis dalam Vue-Lang itu sendiri, tanpa bergantung pada bahasa lain sebagai sumber resmi.

Satu bahasa ini dipakai untuk banyak keperluan, dari program terminal dan server sampai aplikasi, web, dan game di browser. Tujuannya sederhana: menulis program dalam bahasa sendiri tanpa mengorbankan kecepatan.

Situs resmi: https://berries.xmpdns.com

## Contoh

```vue
masukan <arus>

fu() hasil angka {
    arus::baris("Halo dari Vue-Lang")
    balik 0
}
```

Simpan sebagai `halo.vu`, lalu jalankan:

```sh
br jalankan halo.vu
```

Perintah itu langsung mengompilasi dan menjalankan berkasnya, tanpa perlu membuat proyek dulu.

## Berries

Berries adalah perkakas resmi Vue-Lang, dipanggil dengan perintah `br`. Dua perintah yang paling sering dipakai:

- `br jalankan namafile.vu` menjalankan satu berkas secara langsung.
- `br bangun` membangun proyek. Perintah ini wajib dijalankan di folder proyek yang memiliki berkas `berries.vue`, karena berkas itulah yang menjelaskan tujuan dan arah pembangunan proyek. Tanpa `berries.vue`, pembangunan ditolak.

`berries.vue` tidak membatasi jenis proyek. Aplikasi, server, web, game, sampai APK bisa dibangun dari folder proyek pengguna dengan cara yang sama.

## Perify

Perify adalah lapisan pemeriksaan keamanan yang ikut di semua jalur pembangunan dan menjalankan program. Ia memeriksa sumber dan artefak hasil bangun, lalu menolak hal yang tidak sesuai aturan sebelum program berjalan. Pemeriksaan ini bukan tambahan opsional, melainkan bagian tetap dari cara Vue-Lang bekerja.

## Cherry Engine dan modul situs

Cherry Engine adalah mesin game 2D dan 3D Vue-Lang untuk web, diimpor dengan `masukan <cherry>`. Game dikompilasi ke WebAssembly dan dirender memakai WebGPU, dengan WebGL2 dan CPU browser sebagai cadangan. Backend-nya tetap native Vue-Lang.

Untuk web, ada modul `situs` yang diimpor dengan `masukan <situs>`. Komponen ditulis dengan sintaks Vue-Lang biasa, tanpa HTML, JavaScript, dan CSS terpisah. Tampilan antarmuka bawaan Vue-Lang bernama Berry Cair, antarmuka cair yang dirender asli oleh mesin sendiri.

## Memasang

Rilis terbaru adalah v3.3.0. Unduh paketnya dari halaman rilis:

https://github.com/Berries-Team/Vue-Lang/releases

Di Termux (ARM64), pasang berkas `.deb` dari folder home:

```sh
dpkg -i vuelang_3.3.0_aarch64.deb
br versi
```

Tersedia juga paket Zip untuk Termux dan berkas `.deb` x86_64 untuk Linux. Vue-Lang mendukung ARM64 dan x86_64 dengan progres yang dijaga setara.

## Kinerja

Vue-Lang dikompilasi menjadi kode native dan tidak memakai garbage collector. Sebagai gambaran yang terukur di Termux ARM64 asli: program fib(35) rekursif selesai dalam 0,176 detik termasuk waktu kompilasi `br jalankan`, sedangkan program yang sama di Python membutuhkan 2,35 detik di perangkat yang sama. Pada sisi game, batch 100 ribu instance Cherry Engine terukur sekitar 410 kali lebih cepat dari pembaruan CPU InstancedMesh Three.js pada pengujian fase 7. Angka ini adalah hasil uji tertentu, bukan janji untuk semua program.

## Status

Vue-Lang masih dikembangkan aktif. Rilis v3.3.0 sudah teruji berjalan di Termux ARM64 asli, termasuk `br bangun` dan `br jalankan` pada proyek contoh. Sebagian fitur lanjutan, seperti cakupan TLS dan dukungan model 3D tertentu, masih dilengkapi bertahap dan batasnya dicatat apa adanya di dokumentasi.

## Lisensi

Vue-Lang dirilis dengan lisensi Apache-2.0. Lihat berkas `LICENSE` untuk teks lengkapnya.
