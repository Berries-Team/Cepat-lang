<p align="center">
  <img src="assets/logo-vue.svg" alt="Logo Vue-Lang" width="640">
</p>

<p align="center">
  <img src="assets/ledakan-berry.svg" alt="Berry pixel meledak di mana-mana" width="100%">
</p>

<h1 align="center">Vue-Lang 🍒💥</h1>

<p align="center">
  <b>Bahasa pemrograman Indonesia yang ngebut, full Indo, dan berani tampil beda.</b><br>
  Satu bahasa buat web, game di browser, aplikasi, server, sampai urusan sistem yang serius.
</p>

<p align="center">
  <img alt="Versi" src="https://img.shields.io/badge/versi-3.3.0%20%2B%20Cherry%20Fase%200-7-7c3aed">
  <img alt="Bahasa" src="https://img.shields.io/badge/bahasa-Full%20Indo-ec4899">
  <img alt="Lisensi" src="https://img.shields.io/badge/lisensi-Apache--2.0-22c55e">
  <img alt="Perify" src="https://img.shields.io/badge/Perify-100%2F100-facc15">
  <img alt="Python" src="https://img.shields.io/badge/Python-0%20berkas-67e8f9">
</p>

<p align="center">
  <img src="assets/pemisah-pixel.svg" alt="Pemisah pixel warna-warni" width="100%">
</p>

## Halo, kenalan dulu yuk! 👋

Rilis terbaru Vue-Lang adalah 3.3.0. Contoh dalam dokumen ini terakhir
terbukti jalan pada 3.1 dan sedang dipastikan ulang untuk 3.3.0.

Vue-Lang itu bahasa pemrograman buatan Indonesia yang lahir dari pertanyaan
sederhana tapi nekat: **kenapa ngoding harus selalu pakai bahasa orang lain?**

Di Vue-Lang kamu menulis seperti kamu ngomong sehari-hari. Variabel, fungsi,
percabangan, perulangan, tombol yang bisa diklik, kamera game yang bisa
diseret, server yang melayani API — semuanya ditulis dengan kata-kata
Indonesia yang masuk akal, bukan hafalan istilah asing.

Tapi jangan salah, ini bukan bahasa main-main. Di balik tampilannya yang
imut dan penuh berry, Vue-Lang adalah **bahasa sistem tepercaya penuh
seperti C**: tanpa garbage collector, tanpa LLVM, mengompilasi langsung ke
biner native `x86_64` dan `ARM64`, dan mengejar performa yang bikin
benchmark keringetan. Targetnya jelas: **self-hosting penuh, 0 GC, tanpa
LLVM, multi-device**, dan progres `x86_64` sama seperti `ARM64` — tidak ada
yang jadi anak tiri.

> Vue-Lang dikerjakan sendiri oleh Gagahs selama sekitar dua tahun, gagal
> 43 kali, dan tetap lanjut. Repo ini adalah hasil perjuangan itu.
> Kalau kamu membaca ini, kamu sedang melihat bahasa Indonesia yang berani
> berdiri di kakinya sendiri. 🥰

## Kenapa Vue-Lang seru?

- 🇮🇩 **Full Indo.** Kata kunci, API, pesan eror, CLI, dokumentasi, contoh —
  semua Bahasa Indonesia. Eror compiler tidak lagi berbunyi seperti mantra.
- ⚡ **Ngebut beneran.** Batch 100 ribu instance Cherry cuma sekitar
  0,20 ms di CPU, puluhan kali lebih cepat dari pembandingnya. Angka
  lengkapnya ada di bagian benchmark, jujur apa adanya.
- 🧠 **Pintar hemat kerja.** Smart On-Demand Execution: API tersedia bukan
  berarti aktif, aktif bukan berarti jalan tiap frame. Yang tidak dipakai
  tidak membebani.
- 🛡️ **Perify di mana-mana.** Perify adalah lapisan pemeriksaan keamanan
  yang menolak yang melanggar aturan sebelum dijalankan; ia ikut di build, test,
  package, blueprint, cache, signing, sampai dispatch. Tidak bisa dilewati
  lewat jalur resmi, dan gagalnya tertutup, bukan diam-diam lolos.
- 🍓 **Berries bebas pol.** Berries adalah perkakas resmi Vue-Lang yang
  dipanggil dengan perintah `br`; ia manajer proyek seperti Cargo dan CMakeLists,
  tapi lebih canggih dan tidak membatasi kamu: tujuan proyek ditulis jelas
  di `berries.vue`, lalu Berries bebas mengeksekusinya. Mau bikin APK,
  server, game, AI, apa pun — gas.
- 🫧 **Berry Cair.** UI bawaan kaca cair yang liquid banget, targetnya
  99% mirip Liquid Glass, dirender asli oleh mesin sendiri.
- 🍒 **Cherry Engine.** Mesin game 2D/3D buat **game di web**: WASM +
  WebGPU utama, WebGL2 cadangan, canvas CPU terakhir. Canvas semua,
  mirip Three.js versi Vue, bebas custom.
- 🌐 **Modul `situs`.** Bikin website dan backend native full Vue, tanpa
  HTML, JavaScript, dan CSS terpisah. Sintaksnya sintaks biasa kita.
- 📦 **Berdiri sendiri.** Wajib `.vu` semua, tanpa seed, tanpa bahasa lain
  sebagai sumber resmi. Satu-satunya pengecualian adalah `install.sh`
  khusus installer. Python di repo ini: **nol**.

<p align="center">
  <img src="assets/berry-logo-pixel.svg" alt="Berry pixel resmi Vue-Lang" width="150">
  <img src="assets/cherry-pixel.svg" alt="Cherry pixel" width="110">
  <img src="assets/berry-cair-pixel.svg" alt="Berry Cair pixel" width="110">
  <img src="assets/perify-pixel.svg" alt="Perify pixel" width="110">
  <img src="assets/berries-pixel.svg" alt="Berries pixel" width="110">
  <img src="assets/situs-pixel.svg" alt="Situs pixel" width="110">
</p>

## Rasanya ngoding Vue-Lang

Begini rasanya. Tidak ada kurung siku aneh, tidak ada markup lancip,
tidak ada bahasa campuran. Cukup sintaks biasa kita:

```vue
masukan <arus>

f sapa(nama: teks) hasil teks {
    balik "Halo, " + nama + "! Selamat datang di Vue-Lang 🍒"
}

fu() hasil angka {
    arus::baris(sapa("dunia"))
    hitung := 0
    selama (hitung < 3) {
        hitung = hitung + 1
        arus::baris("Berry ke-" + hitung + " meledak! 💥")
    }
    balik 0
}
```

Percabangan juga ngomong bahasa kita:

```vue
kalau (skor >= 100) {
    arus::baris("Mantap, level naik!")
} tidak kalau (skor >= 50) {
    arus::baris("Sedikit lagi, gas terus!")
} lain {
    arus::baris("Santai, berry juga butuh waktu matang.")
}
```

Dan tombol yang bisa diklik? Semudah ini:

```vue
masukan <situs>
masukan <arus>

hitung := 0

f tambah() hasil nol {
    hitung = hitung + 1
    arus::baris("Diklik! Sekarang " + hitung)
}

halaman::dasar {
    judul = "Halo Vue"
    tema = berry::cair
}

tombol::bulat {
    isi = "Tambah 🍓"
    kaca_cair = 80
    @klik = tambah
}
```

## Mulai dalam semenit

Clone dari GitHub, pasang, lalu gas:

```sh
cd ~
git clone https://github.com/Berries-Team/Vue-Lang.git
cd Vue-Lang
sh install.sh
br versi
```

Bikin proyek pertamamu. Ingat aturan mainnya: `br bangun` wajib di
direktori proyek yang punya `berries.vue`, sedangkan satu berkas bisa
langsung jalan tanpa bangun dulu:

```sh
cd ~/halo-vue
br bangun && br jalankan
br jalankan halo.vu
```

Di Termux, cara utamanya paket `.deb` lokal `vuelang`, dipasang dari home
Termux:

```sh
cp ~/storage/downloads/vuelang_3.3.0_aarch64.deb ~/
cd ~
dpkg -i vuelang_3.3.0_aarch64.deb
br versi
```

> Catatan jujur: repo apt sendiri untuk `pkg install vuelang` sudah jalan
> bagi yang memasang repo Berries-Team, tapi masuk package/repository
> **resmi Termux** masih dikejar. Biner di repo GitHub juga bisa tertinggal
> dari sumber teksnya, jadi `install.sh` menolak fail-closed kalau versi
> biner tidak cocok — lebih baik ditolak terang-terangan daripada diam-diam
> menjalankan versi yang salah.

## Glosarium mini buat orang baru 🍇

Baru pertama lihat Vue-Lang? Ini arti kata-kata yang paling sering muncul
di contoh pertama, dengan bahasa awam:

- `fu` — titik masuk program. Program mulai berjalan dari sini,
  contohnya `fu() hasil angka { ... }`.
- `f` — fungsi biasa yang dibuat sendiri lalu dipanggil dari tempat
  lain, contohnya `f sapa() hasil nol { ... }`, dipanggil dengan
  `sapa()`.
- `hasil angka` — fungsi mengembalikan nilai berupa angka. Di `fu`,
  biasanya ditutup `balik 0`.
- `hasil nol` — fungsi tidak mengembalikan nilai, ia hanya melakukan
  sesuatu, misalnya mencetak teks. Nol di sini bukan angka nol.
- `hasil teks` — fungsi mengembalikan nilai berupa teks, contohnya di
  `contoh/dasar/nilai-fungsi.vu`.
- `masukan <...>` — mengambil modul bawaan agar bisa dipakai,
  contohnya `masukan <arus>` untuk mencetak ke layar.
- `::` — mengakses isi modul. `arus::baris("helo")` artinya memakai
  fungsi `baris` milik modul `arus` untuk mencetak satu baris.
- `balik` — mengembalikan nilai dan mengakhiri fungsi, contohnya
  `balik 0` atau `balik "dari fungsi"`.
- `:=` — membuat variabel baru dan mengisi nilai awalnya (deklarasi),
  contohnya `aktif := benar`. Beda dengan `=` yang mengisi ulang
  variabel yang sudah ada, contohnya `hitung = hitung + 1`.
- `benar` / `salah` — nilai logika untuk percabangan. Bentuk resmi
  rantai percabangan adalah `kalau (k) { } tidak kalau (k) { } lain { }`;
  bentuk lama `kalau tidak { }` tetap sah.
- `gadai baca` — meminjamkan data untuk dibaca fungsi lain tanpa
  menyerahkan kepemilikannya. Di contohnya, variabel yang sama boleh
  digadaikan baca dua kali sekaligus. Bentuknya ditulis di parameter
  dan di pemanggilan, misalnya `gadai baca salam`.
- `gadai ubah` — meminjamkan data dengan izin diubah oleh fungsi
  penerima, ditulis juga di parameter dan pemanggilan, misalnya
  `gadai ubah salam`.

> Glosarium ini hanya pengenalan. Aturan lengkap gadai — berapa kali
> boleh dipinjamkan, kapan pinjaman berakhir, dan apa yang ditolak
> Perify — adalah materi lanjutan.

Urutan belajar yang disarankan dari `contoh/dasar/`:

1. **`helo.vu`** — program terkecil. Keluarannya: `helo`
2. **`fungsi.vu`** — membuat dan memanggil fungsi sendiri.
   Keluarannya: `Selamat datang di Vue!` lalu `halo, dunia!`
3. **`percabangan.vu`** — memilih jalan dengan bentuk resmi
   `kalau` / `tidak kalau` / `lain`. Karena `aktif := benar`, keluarannya:
   `jalur benar`

Jalankan sendiri dengan `br jalankan contoh/dasar/helo.vu`, lalu ganti
nama berkasnya sesuai urutan di atas.

## Lima perintah dasar Berries

Ini lima perintah dasarnya; perintah `br` lain ada di `docs/DOCS.md`.
CLI Berries bentuknya dipertahankan apa adanya, karena memang sudah keren:

| Perintah | Fungsinya |
| --- | --- |
| `br bangun` | Di direktori proyek ber-`berries.vue`: Perify, kompilasi, bangun, uji, kunci SHA-256 |
| `br jalankan` | Jalankan hasil bangun, atau satu berkas langsung: `br jalankan halo.vu` |
| `br daftar` | Tampilkan isi `hasil/` dan checksum SHA-256 setelah bangun |
| `br warna [tema]` | Atur tema: `ungu`, `biru`, `hijau`, `kuning`, `cyan`, `champagne`, `gold`, `mati` |
| `br versi` | Tampilkan versi, status mode, tema aktif, dan arsitektur |

## Berries: otak proyek yang bebas pol 🍓

`berries.vue` itu seperti Cargo dan CMakeLists, tapi lebih canggih dan
bebas. Kamu tulis tujuan proyekmu dengan jelas, Berries yang mengeksekusi.
Tidak dibatasi jenis apk, ai, atau apa pun. Tanpa modul dan tanpa
blueprint pun tetap bisa eksekusi, memakai paket dan ekosistem Vue-Lang
sendiri.

```text
#identitas
    nama "game_berry_saya"
    versi "1.0.0"
    jenis "web"
    keterangan "Game berry meledak di browser"
    status "offline"

#ketergantungan
    bersihkan "tidak"

#penguncian
    versi pasti
    pemeriksaan sidik

#pembangunan
    sumber "utama.vu"
    hasil "hasil"
```

## Cherry Engine: game di web 🍒

Target Cherry itu **game di web**, bukan APK. Kamu menulis adegan dengan
sintaks biasa Vue, Cherry mengompilasinya ke WASM dan menggambarnya dengan
WebGPU sebagai pilihan utama, WebGL2 sebagai cadangan, dan canvas CPU
sebagai jalan terakhir. Backend-nya native Vue di atas modul `jaringan`.

```vue
masukan <cherry>
masukan <situs>

adegan::dasar {
    latar = warna::ungu_gelap
}

kamera::bebas {
    jarak = 8
    sudut_tegak = 25
    putar_otomatis = benar
    @seret = putar_kamera
    @cubit = zoom_kamera
}

kubus::kaca {
    ukuran = 1
    warna = warna::ungu
    @klik = kubus_diklik
}

fu() hasil angka {
    balik cherry::mulai()
}
```

<p align="center">
  <img src="assets/cherry-sinar-fase5.svg" alt="Ray tracing Cherry Engine fase 5: bola dan kubus warna-warni di atas lantai kotak-kotak ungu" width="100%">
</p>

<p align="center">
  <i>Pajangan Cherry fase 5 🍒✨ Ray tracing adaptif <code>cherry::sinar</code>:
  bola difus, logam, dan kaca dengan bayangan dan pantulan di atas lantai
  kotak-kotak ungu. Jujur apa adanya: ini hasil render CPU WASM ray
  tracing, bukan tangkapan layar browser — uji browser hidup WebGPU/WebGL2
  dan HP asli masih langkah berikutnya.</i>
</p>

Yang sudah hidup di Cherry fase 2:

- Adegan, kamera orbit, bahan kaca, cahaya, impor model OBJ dan GLB
- `@klik`, `@seret`, `@cubit` dengan pointer asli
- Batch instance raksasa: 5 ribu, 20 ribu, sampai 100 ribu kubus
- Profiler overlay: FPS, CPU/GPU p50/p95/p99, draw call, memori
- Frame pacing, dynamic resolution, tier perangkat dengan hysteresis
- Smart On-Demand Execution di semua jalur: yang diam tidak digambar ulang
- Perify wajib, termasuk memeriksa aset yang masuk

Roadmap-nya 8 fase, dan setiap fase punya gerbang benchmark: kalau lambat,
ulang optimasi sampai lulus. Fase tidak ditutup sebelum angkanya membuktikan.
Ray tracing adaptif di web sudah hidup di fase 5 lewat modul
`cherry::sinar` — pajangannya ada di atas. 👆

## Modul `situs`: website full Vue 🌐

Tidak perlu HTML, JavaScript, dan CSS terpisah. Halaman, tombol, formulir,
kanvas, dan API backend ditulis dalam satu bahasa yang sama:

```vue
masukan <situs>
masukan <arus>

hitung := 0

f tambah() hasil nol {
    hitung = hitung + 1
}

f api_hitung(minta: situs::Minta) hasil situs::Jawab {
    balik situs::json("{\"hitung\":" + hitung + "}")
}

halaman::dasar {
    judul = "Halo Vue"
    tema = berry::cair
}

tombol::bulat {
    isi = "Tambah"
    @klik = tambah
}

fu() hasil angka {
    situs::rute_ambil("/api/hitung", api_hitung)
    balik situs::dengar(8080)
}
```

Di balik layar, `situs` berdiri di atas modul `jaringan`: rute dan
parameter, sesi cookie HttpOnly + SameSite, perlindungan CSRF, keep-alive,
ETag/304, dan renderer `gpu::otomatis`, `gpu::mati`, atau `gpu::webgpu`.
Website bisa biasa saja, bisa full efek, bisa campuran halaman dan canvas
Cherry. Bebas custom, tidak dipaksa Berry UI.

## Berry Cair: kaca yang cair beneran 🫧

UI bawaan Vue-Lang namanya **Berry Cair**. Material kaca cair untuk kontrol
mengambang: bilah tab pil, tombol cari lingkaran, kartu, menu, pemutar
musik, panel kontrol. Target visual dan perilakunya 99% mirip Liquid Glass
dari foto referensi, dan setiap riset UI wajib melihat foto itu lagi biar
tidak melenceng.

Render-nya asli, digambar mesin sendiri: SDF, backdrop blur, saturasi,
tint, pembiasan, rim light, bayangan. Ikon dan font digambar sendiri,
tidak menyalin aset siapa pun. Sintaksnya tetap sintaks biasa kita:

```vue
tema = berry::cair

kartu::kaca {
    isi = "Selamat pagi 🍓"
    kaca_cair = 90
}

tombol::bulat {
    isi = "Gas!"
    @klik = mulai
}
```

## Perify: satpam yang tidak bisa disogok 🛡️

Perify adalah pemeriksa keamanan Vue-Lang, dan dia **ikut di mana-mana**:
build, test, package, blueprint, cache, signing, dispatch, Cherry, situs.
Tidak ada jalur resmi yang bisa melewatinya, dan kalau ragu dia menolak,
bukan meloloskan. Skor Perify proyek ini 100/100, dan itu bukan angka
pajangan: stub palsu, path dobel, dan biner versi salah semuanya pernah
ditangkap dan ditolak olehnya.

## Benchmark: angka jujur, tanpa bumbu 📊

Kami suka ngebut, tapi kami tidak suka mengarang. Ini angka terukur dari
Cherry fase 2, apa adanya:

| Area | Hasil terukur | Lawannya |
| --- | --- | --- |
| Batch Cherry 5.000 instance | 0,0104 ms | sekitar 60× Three InstancedMesh, CPU update saja |
| Batch Cherry 100.000 instance | 0,2022 ms | sekitar 61× Three InstancedMesh, CPU update saja |
| Konkurensi 50 koneksi | 15.519 req/s | naik dari 943 req/s, p99 turun 39× |
| Resize gambar 512 | 5,01× | lulus target 5× lawan PIL |
| PNG encode | 4,95× | nyaris, belum 5× lawan PIL |
| PNG decode, blur, JSON | lebih cepat dari fase 1 | target 5× belum semua lulus |
| Profiler overlay | overhead ±66 ns/frame | query 65–195× lebih cepat |
| Perify | 100/100 | 56 berkas, 249 VDK + 55 inti, offline |

Target kami memang galak: Cherry 10×, gambar dan JSON 5× dan bahkan
lebih, semuanya lebih cepat. Efisien dan super cepat mentah, bukan hemat:
urusan baterai dan thermal itu urusan game-nya, bukan engine-nya. Yang
belum lulus kami tulis belum lulus, lalu kami kejar lagi. Begitu caranya.

## Batas jujur, biar tidak ada yang tertipu

- Browser hidup WebGPU/WebGL2 dan Termux/Android asli untuk Cherry fase 2
  **belum teruji**; screenshot yang ada adalah raster CPU, bukan tangkapan
  browser.
- Gambar dan JSON target 5× belum lulus semua operasi; resize 512 sudah
  lulus, encode nyaris.
- fib dan matriks i64 masih kalah dari C++ -O3; compiler baru belum
  dipasang ke `bin/` karena ARM64 belum terbukti.
- TLS 1.3 terautentikasi dalam cakupan terbatas: X.509 ke trust anchor
  eksplisit, SAN/hostname, CertificateVerify, SHA-384, ECDSA P-384, HRR,
  PSK/resumption, KeyUpdate, trust store PEM ter-pin, CRL/OCSP
  issuer-signed fail-closed. Tapi CRL/OCSP tidak di-fetch dari jaringan,
  dan belum ada AES-256-GCM-SHA384 atau penawaran grup P-384. Jangan
  klaim "TLS aman" tanpa batas itu.
- Backend situs masih sekuensial satu utas.
- Paket rilis hanya dibuat setelah super mantap, super kokoh, dan
  optimasi selesai. Per fase Cherry cukup push `main` dan Zip uji.

## Peta repo, biar tidak tersesat 🗺️

```text
README.md            kamu sedang membacanya, halo!
LICENSE              Apache-2.0
install.sh           satu-satunya shell, khusus installer
berries.vue          manifest proyek ini
assets/              logo dan aset pixel warna-warni
arsitek-vu/          compiler, Perify, Berries, native, ui-kit
berries-vu/          sumber Berries
stdlib/              pustaka standar: berry, cherry, situs, jaringan, ...
contoh/              contoh program yang bisa langsung dicoba
uji/                 pengujian
benchmark/           benchmark yang bisa diulang siapa pun
cherry-fase0/        Cherry Engine fase 0
cherry-fase2-web/    Cherry Engine web fase 2
docs/                Learn, Docs, spesifikasi, kitab Berry Cair
audit/               catatan audit
alat/ assets/ blueprint/ tools/
bin/                 biner native rilis
```

## Belajar dari mana?

- [`docs/LEARN.md`](docs/LEARN.md) — mulai dari pengenalan, lalu variabel,
  fungsi, percabangan, perulangan, teks/larik, sampai proyek Berries.
- [`docs/DOCS.md`](docs/DOCS.md) — hanya fungsi, alat, sintaks, pemakaian.
  Super lengkap, tanpa membahas pembangunan internal.
- [`docs/SPESIFIKASI-BAHASA.md`](docs/SPESIFIKASI-BAHASA.md) — perilaku
  terbukti dan yang belum terspesifikasi.
- [`docs/KITAB-BERRY-CAIR.md`](docs/KITAB-BERRY-CAIR.md) — kitab UI kaca cair.
- [`contoh/README.md`](contoh/README.md) — katalog contoh terverifikasi.
- [`benchmark/README.md`](benchmark/README.md) — benchmark publik.
- [`CONTRIBUTING.md`](CONTRIBUTING.md) · [`SECURITY.md`](SECURITY.md)

Web resmi dan Codespace juga hidup di
[berries.xmpdns.com](https://berries.xmpdns.com/), tempat kamu bisa mencoba
`br bangun` dan `br jalankan` langsung dari browser.

## Filosofi kami

Vue-Lang adalah bahasa sistem tepercaya penuh seperti C, bukan sandbox
untuk kode pihak lain. Akses sistem tingkat rendah tetap tersedia untuk
program tepercaya; keamanan difokuskan pada kebenaran compiler dan runtime,
parser input tak tepercaya, integritas build/package/signing, dan Perify di
seluruh alur Berries.

Logika dasar dan filosofi bahasa tidak diubah sembarangan. Yang kami lakukan
adalah mencari celah, mengaudit keamanan super ketat, debugging, dan
memperbaiki bug tanpa mengorbankan arah bahasa. Tidak ada fungsi siap palsu,
tidak ada mengganti arsitektur dengan template framework eksternal, dan
tidak menyalin kode atau desain bahasa lain — cukup belajar dari ide umum,
lalu membuat versi Vue-Lang sendiri dengan filosofi, sintaks, Perify, dan
Berries sendiri.

## Ikut berkontribusi?

Boleh banget! Baca [`CONTRIBUTING.md`](CONTRIBUTING.md), jaga aturannya:
full `.vu`, full Indo, Perify ikut di mana-mana, CLI Berries jangan
diganti bentuknya, dan setiap klaim kecepatan harus ditemani angka.
Kalau menemukan celah keamanan, lihat [`SECURITY.md`](SECURITY.md).

## Lisensi

Vue-Lang dilisensikan di bawah **Apache License 2.0**
(SPDX: `Apache-2.0`). Teks lengkapnya ada di berkas
[`LICENSE`](LICENSE). Copyright (C) 2026 Viana Studio.

Artinya kamu bebas memakai, mempelajari, mengubah, dan menyebarkan
Vue-Lang, termasuk untuk keperluan komersial, selama mematuhi syarat
Apache-2.0: sertakan lisensinya, tandai perubahanmu, dan pertahankan
pemberitahuan hak cipta yang ada.

<p align="center">
  <img src="assets/ledakan-berry.svg" alt="Berry pixel meledak lagi di akhir" width="100%">
</p>

<p align="center">
  <b>Vue-Lang — bahasa Indonesia yang ngebut, cair, dan meledak berry-nya. 🍒💥</b><br>
  Dibuat dengan cinta, kopi, dan 43 kali gagal yang tidak sia-sia.
</p>
