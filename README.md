<p align="center">
  <img src="assets/vue-logo.png" alt="Vue Lang" width="380">
</p>

# Vue Lang (VDK 2.1)

Vue Lang adalah bahasa pemrograman dan toolkit aplikasi native berbahasa Indonesia yang dikompilasi langsung menjadi biner Linux (`x86_64`) dan Android/Termux (`ARM64`), tanpa Garbage Collector.

<p align="center">
  <img src="assets/berries-logo.png" alt="Berries" width="140">
</p>

## 5 Perintah Resmi Berries

| Perintah | Fungsi |
| --- | --- |
| `br bangun` | Perify (selalu aktif otomatis), validasi `berries.vue`, kompilasi, bangun, uji, bersihkan cache blueprint (jika `bersihkan "iya"`), dan kunci SHA-256 otomatis |
| `br jalankan` | Jalankan program atau server hasil bangun sesuai `berries.vue` |
| `br daftar` | Tampilkan isi `hasil/`; checksum SHA-256 muncul otomatis setelah `br bangun` selesai |
| `br warna [tema]` | Atur tema: `ungu` (default), `biru`, `hijau`, `kuning`, `cyan`, `champagne`, `gold`, `mati` |
| `br versi` | Tampilkan versi, status mode, tema aktif, dan arsitektur |

## Kunci Proyek (`berries.vue`)

Tidak ada blok `#perify` maupun `#modepembangunan`: Perify selalu aktif otomatis di mana pun, dan `status` langsung berada di dalam `#identitas`.

```text
#identitas
    nama "vue_vdk"
    versi "2.1.0"
    jenis "apk"            // biner | server | pustaka | apk
    keterangan "Vue! VDK 2.1 murni native x86_64 dan arm64"
    penerbit "Viana Studio"
    status "offline"       // offline (default) | online

#ketergantungan
    bersihkan "tidak"      // iya | tidak (default: tidak)

#penguncian
    versi pasti
    pemeriksaan sidik

#pembangunan
    sumber "arsitek-vu/vue-apk-pack.vu"
    backend "elf64"
    arsitektur "ganda"     // x86_64 | arm64 | ganda
    grafis "auto"          // khusus apk: cpu | gles | vulkan | auto
    hasil "hasil"
```

## Hak Cipta & Lisensi

Copyright (C) 2026 Viana Studio. Lihat [`COPYRIGHT.md`](COPYRIGHT.md) dan [`LICENSE`](LICENSE).
