# Berries Bebas — `berries.vue` Otak Proyek

`berries.vue` adalah kunci arah proyek Vue-Lang: seperti Cargo dan
CMakeLists, tetapi bebas. Tujuan proyek ditulis jelas di manifest,
Berries yang mengeksekusi. Tidak dibatasi jenis proyek, tidak wajib
modul atau blueprint, dan tetap memakai paket serta ekosistem
Vue-Lang sendiri.

Aturan tetap:

- `br bangun` wajib di direktori proyek yang punya `berries.vue`.
  Tanpa berkas itu pembangunan ditolak rapi dengan saran Indonesia.
- `br jalankan namafile.vu` langsung jalan tanpa `berries.vue` dan
  tanpa `br bangun` dulu.
- CLI Berries tidak berubah: `bangun jalankan daftar warna versi
  format lsp registry pkg silang kunci-apk tanda-apk pasang`.
- Perify selalu aktif di semua alur dan tidak bisa dimatikan dari
  manifest. Profil `ketat` (bawaan) dan `standar` sama-sama
  fail-closed tanpa bypass; nilai `mati` ditolak dengan saran.
- Galat manifest selalu menyebut baris dan saran Indonesia, contoh
  `berries.vue:4 -> kunci tidak dikenal sumbr. Saran: mungkin
  maksudmu sumber`.

## Format lama tetap jalan

```text
#identitas
    nama "VueSmokeTest"
    versi "1.0.0"
    jenis "apk"
    paket "com.berries.vuesmoketest"

#pembangunan
    sumber "sumber/utama.vu"
    backend "vdk"
    hasil "hasil"
```

Jenis lama: `biner`, `server`, `apk`, `pustaka`, `web`.

- `biner` dan `server`: ELF native di `hasil/app`, dijalankan
  `br jalankan`.
- `web`: biner server Vue native di `hasil/app`.
- `pustaka`: modul `.vu` (boleh tanpa `fu()`) dikompilasi menjadi
  ELF Vue di `hasil/lib<nama>.elf`. Ini bukan pustaka dinamis
  sistem; jangan diklaim sebagai `.so` bersama.
- `apk`: APK bertanda tangan di `hasil/<nama>-signed.apk` langsung
  dari direktori proyek pengguna. Lihat bagian APK di bawah.

Seksi lama lain yang tetap dikenal: `#ketergantungan`
(`bersihkan`, `blueprint`), `#penguncian` (`versi pasti`,
`pemeriksaan sidik`), dan `#android` (`min_sdk`, `target_sdk`,
`grafis`, `page_align`, `label`, `paket`, `tanda`).

## Format bebas banyak target

```text
#identitas
    nama "bebas"
    versi "2.0.0"
    status "offline"
    tema "kuning"

#ketergantungan
    modul "sumber/modul.vu"
    contoh "1.0"

#perify
    profil "ketat"

#perintah siap
    sumber "alat/siap.vu"
    tahap "sebelum"

#target inti
    jenis "pustaka"
    sumber "sumber/modul.vu"

#target utama
    jenis "biner"
    sumber "sumber/utama.vu"
    bergantung "inti"
    hasil "keluaran/utama"

#target semua
    jenis "kelompok"
    bergantung "utama"

#perintah selesai
    sumber "alat/selesai.vu"
    tahap "sesudah"
    bergantung "utama"
```

Semantik:

- `#target <nama>` boleh banyak. Nilai yang tidak diisi target
  diwarisi dari `#identitas` dan `#pembangunan`.
- `bergantung "<target>"` boleh diulang dan membentuk graf target.
  Berries mengurutkan pembangunan secara topologis; graf melingkar
  ditolak dengan nama target yang terlibat.
- Target tanpa `sumber` tetapi punya `bergantung` adalah target
  kelompok: selesai sesudah bergantungnya selesai.
- Jenis bebas buatan sendiri (contoh `jenis "perkakas"`) dibangun
  sebagai biner Vue native dari `sumber`-nya. Berries tidak
  membatasi nama jenis.
- `hasil` per target bebas jalur relatif aman, termasuk di luar
  `hasil/` (contoh `keluaran/utama`). Jalur absolut, `..`, dan
  symlink keluaran ditolak.
- `#perintah <nama>` adalah perintah kustom `.vu` yang melewati
  Perify, dikompilasi, lalu dijalankan saat `br bangun`.
  `tahap "sebelum"` jalan sebelum target, `tahap "sesudah"`
  (bawaan) sesudah semua target. Perintah yang gagal menggagalkan
  pembangunan. Kunci `perintah "alat/x.vu"` di `#pembangunan`
  adalah bentuk singkat tahap sesudah.
- `#ketergantungan`: `modul "jalur.vu"` diaudit Perify beserta
  graf impornya. Baris bebas `nama "versi"` adalah ketergantungan
  paket yang wajib ada lokal di `paket/<nama>/` atau
  `blueprint/<nama>/` (seluruh `.vu` di dalamnya diaudit Perify);
  bila tidak ada, pembangunan berhenti dengan baris dan saran,
  tidak mengambil diam-diam. Tanpa ketergantungan apa pun proyek
  tetap jalan.
- Tema manifest (`tema "kuning"` di `#identitas`, `#pembangunan`,
  `#target`, atau seksi `#tema` dengan `nama`) diterapkan selama
  pembangunan. Pilihan: ungu biru hijau kuning cyan champagne
  gold mati.
- `br jalankan` menjalankan target biner/server/web pertama.

## APK dari direktori pengguna

Proyek `jenis "apk"` (lama maupun `#target`) dibangun penuh oleh
`br bangun` dari direktori proyek pengguna:

1. Perify semua sumber: graf impor `sumber` dan seluruh `.vu` di
   direktori sumber (termasuk `app_warna.vu`).
2. Kompilasi pemeriksaan `sumber` aplikasi.
3. `android/manifest/app.conf` divalidasi per baris; bila belum
   ada, dibuat otomatis dari `paket`, `label`, `versi`, dan
   `#android` di `berries.vue`. Paket yang tidak sama antara
   `berries.vue` dan `app.conf` ditolak.
4. Pustaka NativeActivity arm64-v8a dan x86_64, manifest biner,
   pengemasan ZIP alignment 16 KiB, dan penandatanganan APK v2
   dengan self-verify RSA, memakai alat `.vu` dari payload
   toolchain. Tidak perlu symlink `vue1`.
5. Mode tanda eksplisit ditulis `tanda "debug"` atau
   `tanda "rilis"` di `#android` atau `#target`; kosong berarti
   `debug`, nilai lain ditolak dengan baris dan saran. Mode debug
   membuat kunci debug lokal otomatis bila belum ada, menulis
   penanda asal `sementara/vdk_kunci_debug.txt` berisi sidik
   sertifikat, dan tetap bisa `br bangun` tanpa persiapan. Kunci
   tersimpan privat di `sementara/vdk_*.hex` dan hanya untuk debug,
   bukan rilis produksi. Mode rilis tidak membuat kunci otomatis:
   set kunci manual lengkap wajib sudah ada, penanda debug otomatis
   dan sertifikat `Android Debug` ditolak, dan
   `VDK_CERT_SHA256_PIN` wajib terisi serta cocok dengan sidik
   sertifikat. Buat kunci manual dengan `br kunci-apk`; pembuatan
   manual menghapus penanda debug otomatis. Set kunci yang tidak
   lengkap ditolak fail-closed, tidak diam-diam menjadi unsigned.
   Di akar toolchain tanpa kunci, mode debug hanya menghasilkan
   APK unsigned dengan peringatan keras, sedangkan mode rilis
   menolak sebelum APK signed dibuat.
6. Hasil akhir `hasil/<nama>-signed.apk` (dan
   `<nama>-unsigned.apk`). `hasil` target yang berakhiran `.apk`
   dipakai apa adanya sebagai jalur keluaran.

Batas jujur: `.so` yang dikemas masih pustaka NativeActivity
template dengan warna dari `app_warna.vu`; `sumber` aplikasi
divalidasi Perify dan kompilasi, tetapi logika/UI aplikasi belum
ditautkan ke `.so`. APK ini membuktikan jalur packaging dan
installer, bukan UI kustom yang hidup di layar.

## Lockfile, cache, graf

- Setiap `br bangun` proyek yang berhasil menulis `berries.kunci`
  v3: sidik manifest, profil Perify, tema, tiap target (jenis,
  sumber, SHA-256 sumber, hasil, bergantung), ketergantungan,
  perintah kustom, dan `merkle_root`.
- Cache incremental biner memakai graf modul yang sudah ada:
  kunci dari hash graf, compiler, Perify, dan arsitektur; hanya
  dipakai sesudah Perify semua modul lolos.
- Cache APK memakai sidik semua masukan (graf sumber, warna,
  `app.conf`, sertifikat, alat toolchain). Bila tidak berubah dan
  SHA APK cocok, tahap pack/sign dilewati; Perify dan kompilasi
  pemeriksaan sumber tetap jalan.
- Graf target diurutkan dari `bergantung`; siklus ditolak.

## Galat manifest

Parser menolak dengan baris dan saran: seksi atau kunci tak dikenal
(dengan tebakan mirip), kunci ganda, target/perintah ganda, nilai
hilang, kutip belum ditutup, isi di luar seksi, sumber tidak
ditemukan, bergantung pada target tak dikenal, graf melingkar,
arsitektur/tema/profil tidak dikenal, jalur tidak aman, dan
ketergantungan paket yang tidak ada lokal.
