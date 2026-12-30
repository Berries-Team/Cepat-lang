# contoh/halo-3.1

Contoh proyek biner Vue-Lang terkecil: `utama.vu` (fungsi, gadai baca,
perulangan `selama`) + `berries.vue` kunci arah Perify dan
pembangunan proyek ini.

`br bangun` hanya sah di direktori proyek yang punya `berries.vue`
sah, jadi bangun langsung dari folder contoh ini (bukan dari akar
toolchain/share):

```sh
cd contoh/halo-3.1
br bangun       # Perify sumber proyek + kompilasi ke hasil/app
br jalankan     # jalankan hasil bangun proyek ini
```

Output `br jalankan` yang diharapkan:

```text
halo dari Vue-Lang 3.1 (contoh)
jumlah 1..5 = 15
```

Satu berkas juga bisa langsung jalan tanpa `berries.vue` dan tanpa
bangun dulu, dari direktori mana pun:

```sh
br jalankan utama.vu
```
