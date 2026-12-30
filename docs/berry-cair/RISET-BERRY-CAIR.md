# Riset Berry Cair — Vue-Lang 3.2.0

Sistem desain kaca cair Vue-Lang, terinspirasi prinsip umum material kaca
modern. **Tidak menyalin aset, font, ikon, logo, atau kode Apple.** Ikon dan
font dirancang sendiri (lihat `vue-glass.md`: Vue Icons, Vue Sans).

## 0. Cara membaca dokumen ini (penting)

Setiap klaim ditandai:

| Tanda | Arti |
|---|---|
| **[FAKTA-APPLE]** | Dinyatakan Apple di HIG / WWDC25 / newsroom (sumber di §1) |
| **[FAKTA-TEKNIK]** | Fakta teknik umum dari artikel/standar publik (shader, WCAG, blur) |
| **[OBSERVASI-FOTO]** | Yang terlihat di 7 foto referensi Gagahs (§9) |
| **[TEBAKAN-KAMI]** | Angka/keputusan rancangan Berry Cair. **Bukan spesifikasi Apple.** Apple tidak menerbitkan angka rendering Liquid Glass (blur, saturasi, tint, spring) — satu-satunya angka resmi yang ditemukan adalah dimming 35% untuk varian clear di latar terang |

Jadi: prinsipnya belajar dari sumber publik, angkanya milik kita dan wajib
diuji di HP asli sebelum dikunci.

Bahan lokal yang dibaca: `~/workspace/user/files/vue-glass.md` dan foto
`Haf2pqLaMAAf_Jm.jpg`, `HahVK_qbwAA1s36.jpg`, `HahVJ-naAAAzdap.jpg`,
`HZ0Hv0_boAAo-tV.jpg`, `HaL-OP8akAAAT3A.jpg`, `HXDdHNtbEAAfEsd.jpg`,
`IMG_20261230_095604.jpg` di `~/workspace/user/media_library/image/`.

---

## 1. Sumber publik

### Primer (Apple)

1. Apple HIG — Materials:
   https://developer.apple.com/design/human-interface-guidelines/materials
2. WWDC25 sesi 219 "Meet Liquid Glass" (transkrip cermin publik; sesi aslinya
   di Apple Developer): https://nonstrict.eu/wwdcindex/wwdc2025/219/
3. Apple Newsroom, pengumuman desain baru (9 Juni 2025):
   https://www.apple.com/sa/newsroom/2025/06/apple-introduces-a-delightful-and-elegant-new-software-design/

### Teknik implementasi (pihak ketiga, bukan Apple)

4. Model optik satu shader (SDF, Snell, band refraksi, rim):
   https://liquidglass.shayxo.dev/research/optical-model/
5. Tingkat keyakinan riset yang sama (mana pernyataan Apple, mana bukan):
   https://liquidglass.shayxo.dev/research/confidence/
6. Penjelasan rendering + displacement map SDF:
   https://preetsuthar.me/writing/how-liquid-glass-is-rendered
7. Refractive glass WebGL (SDF rounded-rect, gradien = normal):
   https://zenn.dev/orectic/articles/liquid-glass-webgl-refraction?locale=en
8. Dual Kawase (5 tap down / 8 tap up, hemat bandwidth GPU mobile):
   https://docs.mint.gg/guides/bloom-lens-flares-dual-kawase-blur-and-hdr-mip-chain-shaders-guide
9. Spring SwiftUI (preset response/dampingFraction):
   https://raw.githubusercontent.com/AThevon/genjutsu/a379cfea51e73b87fd3ae6cbf9fe0b4f4891bd22/skills/_jutsu/swiftui-motion/references/springs-cheatsheet.md
10. Fisika spring UI (stiffness/damping/massa, damping kritis):
    https://tobiasre.me/blog/swiftui-animations-demystified
11. Tab bar kaca, search terpisah, accessory/mini player, minimize saat scroll:
    https://liquidglassdesign.com/blog/liquid-glass-tab-bar
12. WCAG 2.2 (kontras AA):
    https://www.w3.org/TR/2021/WD-WCAG22-20210521/

Catatan kejujuran sumber: beberapa hasil pencarian web menyebut versi iOS
yang lebih baru dari 26 dengan slider dsb. Itu **tidak** dipakai sebagai fakta
di sini karena bukan dari halaman Apple yang berhasil dibuka; yang dipakai
hanya HIG Materials + transkrip WWDC25 219 + newsroom di atas.

---

## 2. Prinsip inti

1. **[FAKTA-APPLE] Kaca = lapisan fungsional, bukan konten.** Liquid Glass
   adalah lapisan kontrol/navigasi yang mengambang di atas lapisan konten;
   jangan pakai di lapisan konten (daftar, kartu, bubble chat tetap solid),
   karena mengaburkan hierarki. Pengecualian: kontrol transien di konten
   (slider/toggle saat disentuh) boleh "naik" jadi kaca.
2. **[FAKTA-APPLE] Lensing, bukan sekadar blur.** Material lama menyebarkan
   cahaya (scatter/blur); Liquid Glass membengkokkan, membentuk, dan
   memusatkan cahaya secara real-time. Definisi bentuk datang dari tepi
   (rim) yang membiaskan latar, bukan dari opasitas.
3. **[FAKTA-APPLE] Adaptif terhadap latar dan ukuran.** Tint, rentang dinamis,
   dan bayangan berubah mengikuti isi di belakangnya; elemen kecil
   (nav/tab bar) bisa berbalik terang↔gelap, elemen besar (menu/sidebar)
   beradaptasi tapi tidak berbalik agar tidak mengganggu. Simbol/teks di
   atasnya berbalik seirama.
4. **[FAKTA-APPLE] Jangan tumpuk kaca di atas kaca.** Elemen di atas kaca
   memakai fill/transparansi/vibrancy tipis, bukan material kaca kedua.
   Kaca juga tidak bisa mengambil sampel kaca lain. **[TEBAKAN-KAMI]**
   Konsekuensi implementasi: satu permukaan kaca = satu kali ambil backdrop;
   grup kontrol yang berdekatan berbagi satu backdrop dan satu keputusan
   terang/gelap.
5. **[FAKTA-APPLE] Pakai hemat.** Hanya elemen fungsional terpenting;
   terlalu banyak kaca mengalihkan perhatian dari konten.
6. **[FAKTA-APPLE] Tint hanya untuk penekanan.** Warna tint dipetakan jadi
   rentang nada mengikuti kecerahan latar (seperti kaca berwarna asli),
   bukan fill solid. Menint semua elemen = tidak ada yang menonjol; warna
   aplikasi lebih baik ditaruh di lapisan konten.
7. **[FAKTA-APPLE] Konsentris dengan perangkat/jendela.** Kontrol membulat
   mengikuti sudut perangkat; bentuk bersarang berbagi pusat yang sama.
8. **[FAKTA-APPLE] Gerak dan material satu kesatuan.** Muncul/hilang dengan
   *materialize* (memodulasi lensing), bukan fade; disentuh = flex +
   menyala dari dalam mulai di bawah jari; antar-keadaan = morph, seolah
   satu bidang mengambang yang berubah bentuk (menu "meletup" dari tombol
   pemicunya).
9. **[FAKTA-APPLE] Scroll edge effect.** Saat konten scroll di bawah kaca,
   konten di tepi scroll dilarutkan/diredupkan agar judul dan kontrol tetap
   terbaca; ada varian "hard" untuk accessory terpaku.
10. **[TEBAKAN-KAMI] Rumusan Berry Cair** (dari `vue-glass.md`, dipertahankan):
    "Konten itu airnya, kontrol itu tetesan kaca di atasnya." Terbaca dulu,
    cantik kemudian; satu cahaya dari kiri-atas; bisa dimatikan (mode pekat
    + tanpa animasi).

---

## 3. Dua varian Apple vs empat varian Berry Cair

**[FAKTA-APPLE]** Liquid Glass hanya punya dua varian:

- **regular** — memburamkan *dan* menyesuaikan luminositas latar demi
  keterbacaan; dipakai kebanyakan komponen sistem; untuk latar yang bisa
  mengganggu baca atau komponen berteks banyak (alert, sidebar, popover).
- **clear** — sangat tembus pandang, **tanpa perilaku adaptif**; hanya untuk
  komponen di atas latar kaya visual (foto/video). Syaratnya tiga: di atas
  konten kaya media, lapisan peredup tidak merusak konten, dan isi di
  atasnya tebal+terang. Di latar terang, pertimbangkan lapisan peredup
  gelap **35%** (satu-satunya angka resmi Apple yang ditemukan); di latar
  cukup gelap tidak perlu. Kedua varian tidak boleh dicampur dalam satu
  antarmuka, dan tampilannya berubah mengikuti pengaturan pengguna
  (pilihan tampilan kaca, Reduce Transparency, Increase Contrast).

**[FAKTA-APPLE]** Di luar Liquid Glass, iOS tetap punya material standar
lapisan konten: ultra-thin, thin, regular, thick.

**[TEBAKAN-KAMI]** Berry Cair memakai empat varian agar implementasi Vue
punya tangga yang jelas. Pemetaannya jujur:

| Berry Cair | Padanan konsep | Status |
|---|---|---|
| `jernih` | clear | konsep Apple, angka kami |
| `biasa` | regular | konsep Apple, angka kami |
| `tebal` | regular yang dipertebal untuk menu/dialog berteks (terinspirasi material standar "thick") | **ekstensi kami**, bukan varian Liquid Glass Apple |
| `pekat` | solid/opaque: mode aksesibilitas, HP lemah, panel penting | **ekstensi kami** |

Aturan campur versi kami **[TEBAKAN-KAMI]**: dalam satu layar, permukaan
kaca utama memakai satu keluarga (jernih *atau* biasa/tebal); `pekat`
selalu boleh sebagai keadaan aktif/utama (tombol utama, toggle aktif,
timer) karena ia bukan kaca.

---

## 4. Anatomi material (urutan lapisan)

**[FAKTA-APPLE]** Lapisan yang disebut Apple: highlights (cahaya lingkungan
memantul mengikuti geometri, bisa bergerak mengikuti interaksi/gerakan
perangkat), shadows (opasitas naik di atas teks, turun di atas latar terang
solid), illumination (menyala dari dalam saat disentuh, menyebar ke elemen
tetangga), plus adaptasi tint/rentang dinamis dan scroll edge effect.
Saat kaca membesar (tombol → menu), karakternya berubah seperti material
lebih tebal: bayangan lebih dalam, lensing/refraksi lebih terasa,
penyebaran cahaya lebih lembut.

**[FAKTA-TEKNIK]** Cara umum mewujudkannya di shader (artikel §1.4–1.7):

1. Geometri dari **SDF** (signed distance function) rounded-rect/kapsul,
   bukan mask bitmap. Gradien SDF = normal permukaan; tetap benar di sudut.
   Epsilon gradien jangan 1 px (garis tengah pil jadi nol); pakai epsilon
   lebar ~0,3×lebar band.
2. **Refraksi di band tepi (bezel)**: geser titik sampel backdrop sepanjang
   normal; nol di tengah yang rata, maksimum di rim, kurva halus (t² atau
   profil lingkaran/superellipse + Snell). Arah geser diperdebatkan antar
   implementasi; model §1.4 memilih ke luar (rim menampilkan isi tepat di
   luar elemen yang terkompresi) karena Apple menyebut material mengambil
   sampel dari area yang lebih besar dari dirinya. **[TEBAKAN-KAMI]** Berry
   Cair mengikuti arah ke luar, dengan backdrop diberi padding sebesar
   refraksi maksimum + blur agar rim tidak clamp.
3. **Blur/scatter di interior**, bukan di rim: rim yang tajam-terkompresi
   adalah ciri kaca cair; backdrop yang diburamkan total sebelum refraksi
   menghancurkan detail yang harus dibengkokkan rim. Kompromi praktis kami:
   backdrop diburamkan ringan (dual Kawase), rim mengambil sampel yang
   lebih tajam daripada interior bila renderer sanggup dua tekstur.
4. **Dispersi kromatik** sangat tipis di rim (geser R/B ±~2% vektor
   refraksi); berlebihan = terlihat seperti saluran warna rusak.
5. **Saturasi + penyesuaian luminositas** (vibrancy): naikkan saturasi
   backdrop, jaga rentang dinamis agar tidak jadi susu/neon.
6. **Tint** di atasnya; untuk tint berwarna, petakan nada mengikuti
   kecerahan latar, jangan fill datar.
7. **Rim specular**: pita tipis di tepi, paling terang di sisi menghadap
   cahaya, redup di sisi lawan, plus garis kontur gelap sangat tipis di
   luar dan bayangan dalam lembut = kesan tebal. **[TEBAKAN-KAMI]** Arah
   cahaya Berry Cair tetap kiri-atas di semua komponen (satu cahaya),
   tidak mengikuti giroskop — lebih mudah konsisten di Termux/Android.
8. **Bayangan luar** adaptif: lebih pekat di atas teks/ramai, lebih tipis
   di atas latar terang polos.
9. **Ikon/teks selalu tajam** di lapisan paling atas, tidak ikut blur.

**[FAKTA-TEKNIK] Blur hemat:** dual Kawase = rantai downsample/upsample
(5 tap turun, 8 tap naik per piksel) yang memanfaatkan bilinear filtering
perangkat keras; jauh lebih hemat bandwidth daripada Gaussian radius besar
di resolusi penuh, cocok GPU mobile. **[TEBAKAN-KAMI]** Berry Cair: backdrop
di resolusi 1/2 untuk `jernih`, 1/4 untuk `biasa/tebal`; hitung ulang hanya
saat latar berubah/scroll; satu backdrop bersama per grup kaca.

---

## 5. Angka token usulan

Semua angka di bagian ini **[TEBAKAN-KAMI]**, disetel dari `vue-glass.md`,
observasi foto, dan hitungan kontras §8 — kecuali dimming 35% dan ambang
WCAG. Satuan `dp`. Definisi: `blur` = sigma Gaussian pendekatan (dp);
`refract` = geseran sampel maksimum di rim (dp); `bezel` = lebar band
refraksi dari rim ke dalam (dp).

### 5.1 Radius konsentris

- **[FAKTA-APPLE]** Bentuk bawaan kontrol adalah kapsul; radius kapsul =
  tinggi/2; radius dalam = radius luar − padding (konsentris).
- **[TEBAKAN-KAMI]** Tangga radius Berry Cair:

| Elemen | Radius |
|---|---|
| Tombol, tab bar, input, pil aktif, slider | tinggi / 2 (kapsul) |
| Lingkaran (cari, toggle, tombol ikon) | diameter / 2 |
| Menu / popover | 28 |
| Panel / sheet / timer | 36 |
| Kartu konten besar | 24 |
| Kartu konten kecil / bubble chat | 20 |
| Thumbnail di dalam kartu | radius kartu − padding (mis. 24 − 8 = 16) |

Contoh konsentris: tab bar tinggi 64 radius 32, padding 4 → pil aktif
tinggi 56 radius 28 (= 32 − 4). Selalu hitung dari luar ke dalam, jangan
tebak radius dalam sendiri-sendiri.

### 5.2 Material per varian (ringkas; tabel final di TOKEN-BERRY-CAIR.md)

| Varian | Blur | Saturasi | Tint terang | Tint gelap | Refract | Bezel |
|---|---|---|---|---|---|---|
| jernih | 6 | 1,25 | putih 12% | hitam 18% | 18 | 24 |
| biasa | 18 | 1,60 | putih 58% | `#1C1C22` 68% | 14 | 20 |
| tebal | 28 | 1,70 | putih 80% | `#1C1C22` 84% | 10 | 16 |
| pekat | 0 | 1,00 | `#FFFFFF` 100% | `#1A1A1F` 100% | 0 | 0 |

Perubahan dari `vue-glass.md` dan alasannya:

- `biasa` gelap 55% → **68%**: hitungan §8 menunjukkan 55% di atas latar
  putih hanya 3,52:1 (gagal AA untuk teks); 68% memberi 5,33:1 pada kasus
  terburuk. `biasa` terang 55% → 58% (5,62:1 → ±6,2:1 di atas hitam).
- `jernih` blur 4 → 6 dan refract 16 → 18: di foto, rim jernih di atas
  foto/wallpaper tetap harus membedakan bentuk; blur terlalu kecil membuat
  teks latar masih terbaca menembus menu (anti-pola §9).
- Saturasi dibatasi ≤1,70: di foto Library, warna hijau/ungu jenuh tembus
  ke tab bar sampai label hampir hilang; saturasi tinggi memperparah.

### 5.3 Rim specular (kiri-atas) dan bayangan

**[TEBAKAN-KAMI]**

- Rim: garis 1 dp di dalam tepi; opasitas putih 70% di sisi kiri-atas →
  15% di sisi kanan-bawah (terang); 38% → 10% (gelap). Tambah kontur luar
  0,5 dp hitam 8% (terang) / putih 6% (gelap) agar kaca tidak hilang di
  latar sewarna — pelajaran foto player terang (§9).
- Sorotan dalam atas: gradien putih 18% (terang) / 10% (gelap) setebal
  ~35% tinggi elemen dari atas, memudar halus. Jangan jadi garis keras.
- Bayangan: `y=8, blur=24, hitam 14%` terang; `y=8, blur=28, hitam 38%`
  gelap. Adaptif **[FAKTA-APPLE arahnya, TEBAKAN-KAMI angkanya]**: di atas
  teks/ramai naik ke 22%/48%, di atas latar terang polos turun ke 8%.
  Menu/sheet (lebih "tebal"): `y=16, blur=40`, opasitas +6 poin.
- Keadaan ditekan: skala 0,96–0,98 + illumination radial dari titik sentuh
  +6% luminositas (bukan kilatan), rim kiri-atas +10 poin.

### 5.4 Spacing dan ukuran

**[TEBAKAN-KAMI]** (konsisten dengan `vue-glass.md`): spacing 4/8/12/16/24/32;
target sentuh minimum 48×48 (lebih longgar dari minimum umum 44 pt);
ikon 24 (tab 24, tombol kecil 20); margin layar 16–20; jarak antar grup
kaca 8–12. Detail per komponen di TOKEN-BERRY-CAIR.md.

---

## 6. Gerak: spring, morph tab/menu

**[FAKTA-TEKNIK]** Spring UI dinyatakan sebagai `response` (periode,
detik; kecil = kaku/cepat) dan `dampingFraction` ζ (1 = tanpa overshoot,
0,7–0,85 = hidup). Preset SwiftUI yang terdokumentasi publik: snappy
(0,5 / 0,85), bouncy (0,5 / 0,7), smooth (0,5 / 1,0), interactiveSpring
(0,15 / 0,86, untuk mengikuti jari). Hubungan fisik (massa m=1):
`stiffness k = (2π/response)²`, `damping c = 2ζ√k`.

**[TEBAKAN-KAMI]** Spring Berry Cair (massa 1; integrasi semi-implicit
Euler, dt di-clamp 1/60, substep bila dt besar):

| Nama | Response | ζ | Stiffness | Damping | Dipakai untuk |
|---|---|---|---|---|---|
| `sentuh` | 0,22 | 0,82 | 816 | 46,8 | Tekan tombol (skala 0,96), toggle |
| `pil` | 0,32 | 0,80 | 386 | 31,4 | Pil aktif tab pindah/melebar |
| `morph` | 0,38 | 0,78 | 273 | 25,8 | Menu tumbuh dari pemicu, tab↔cari |
| `tenang` | 0,50 | 0,92 | 158 | 23,1 | Sheet, dialog, mini player muncul |
| `ikuti` | 0,15 | 0,86 | 1755 | 72,0 | Drag slider/knob mengikuti jari |

Dibanding `vue-glass.md` (press 500/35, morph 300/26, calm 200/28):
`morph` dan `tenang` dipertahankan dekat nilai lama (ζ 0,75→0,78;
0,99→0,92 agar sheet tidak terasa mati), `sentuh` diperkaku agar umpan
balik tekan terasa instan, ditambah `pil` dan `ikuti` yang sebelumnya
belum ada.

Aturan morph **[FAKTA-APPLE arahnya, TEBAKAN-KAMI detailnya]**:

- **Menu**: mulai dari rect + radius tombol pemicu, tumbuh ke rect menu
  dengan spring `morph`; isi (baris menu) fade+naik 4 dp setelah morph
  ~60% jalan; material ikut menebal (biasa→tebal: blur, bayangan, refract
  diinterpolasi). Tutup = kebalikannya ke pemicu yang sama.
- **Tab**: pil aktif bergerak dengan `pil`, melebar ~8% di tengah jalan
  (stretch searah gerak), ikon aktif jadi fill + label semibold; tab cari
  terpisah: diketuk → lingkaran morph jadi kolom cari kapsul, pil tab
  menyusut jadi satu tombol kembali/tab aktif.
- **Mini player ↔ pemutar penuh**: artwork dan tombol play morph dari
  posisi mini player; jangan crossfade seluruh layar.
- **Materialize**: elemen kaca muncul dengan refract/blur/tint/rim diskalakan
  0→1 (alpha isi tetap), bukan fade polos. **[FAKTA-APPLE]** mekanismenya;
  **[TEBAKAN-KAMI]** durasinya mengikuti spring `morph`.
- **Minimize saat scroll** **[FAKTA-APPLE ada perilakunya]**: tab bar boleh
  menyusut saat scroll ke bawah (label hilang, tinggi 64→52) dan kembali
  saat scroll naik/ketuk tab; mini player bergeser sejajar. **[TEBAKAN-KAMI]**
  Jadikan opsional per aplikasi, mati secara bawaan untuk aplikasi data
  (kesehatan) agar navigasi tidak "hilang".

---

## 7. Aksesibilitas: reduced transparency/motion, kontras

**[FAKTA-APPLE]** Tiga pengubah sistem: Reduce Transparency membuat kaca
lebih buram (frostier, lebih menutupi latar); Increase Contrast membuat
elemen dominan hitam/putih dengan border kontras; Reduce Motion menurunkan
intensitas efek dan menonaktifkan sifat elastis material.

**[TEBAKAN-KAMI]** Pemetaan Berry Cair:

| Pengaturan | Perilaku |
|---|---|
| Kurangi transparansi | Semua varian naik satu tingkat: jernih→biasa, biasa→tebal, tebal→pekat; blur ×1,4; refract ×0,5; rim tetap |
| Kontras tinggi | Tint → pekat hitam/putih mengikuti polaritas, border 1,5 dp kontras (hitam 70% di terang / putih 70% di gelap), teks muted naik ke teks utama, saturasi backdrop 1,0 |
| Kurangi gerak | Tanpa spring/morph/stretch/materialize; ganti fade 150 ms (atau langsung); pil tab berpindah tanpa melebar; minimize tab bar mati |
| Slider intensitas pengguna 0..1 | Interpolasi jernih→biasa→tebal (blur, tint, refract linear); 1 = tebal, bukan pekat (pekat tetap lewat aksesibilitas) |

### Kontras WCAG AA

**[FAKTA-TEKNIK]** WCAG 2.2 AA: teks normal ≥4,5:1; teks besar
(≥24 px, atau ≥18,5 px bold) ≥3:1; komponen UI/ikon bermakna ≥3:1.
Rasio tidak dibulatkan ke atas (4,49 gagal).

**[TEBAKAN-KAMI]** Karena latar di belakang kaca tidak terkendali, token
diuji pada kasus terburuk (tint terang di atas hitam pekat, tint gelap di
atas putih pekat), dihitung dengan rumus luminansi relatif WCAG:

| Kasus | Hasil | Putusan |
|---|---|---|
| biasa terang (putih 58%) di atas hitam, teks `#111114` | ±6,2:1 | lolos AA |
| biasa gelap (`#1C1C22` 68%) di atas putih, teks `#F5F5F7` | 5,33:1 | lolos AA |
| biasa gelap lama 55% di atas putih | 3,52:1 | **gagal** → alasan naik ke 68% |
| tebal terang 80% / tebal gelap 84%, kasus terburuk | >8:1 | lolos AA |
| jernih (tint putih 12%) + dimming 35% di atas putih, teks putih | 2,14:1 | **gagal** untuk teks kecil |

Konsekuensi jujur untuk `jernih`: dimming 35% **[FAKTA-APPLE]** adalah
titik awal, bukan jaminan AA. **[TEBAKAN-KAMI]** Aturan Berry Cair: jernih
hanya untuk ikon besar/tebal dan label besar; peredup lokal adaptif naik
dari 35% sampai kontras tercapai (maks 60%; pada 60% teks putih di atas
putih = 5,74:1 sebelum tint jernih, jadi cukup bahkan untuk teks normal
pada kasus putih polos — tetapi foto ramai tetap wajib diuji per area), atau
polaritas dibalik (teks gelap di atas peredup terang). Teks kecil tidak
pernah di atas jernih. Selain itu: elemen kecil boleh berbalik
terang/gelap mengikuti luminansi backdrop rata-rata (dengan hysteresis
agar tidak berkedip saat scroll) **[FAKTA-APPLE arahnya]**; elemen besar
tidak berbalik, tint-nya yang diperkuat.

Teks muted dan aksen di atas pekat: `#5E5E66` di putih 6,42:1;
`#A6A6B0` di `#1A1A1F` 7,18:1; aksen terang `#5B45D6` di putih 6,43:1;
aksen gelap `#A895FF` di `#050507` 8,15:1 — semua lolos AA **[TEBAKAN-KAMI
pilihannya, FAKTA-TEKNIK hitungannya]**.

---

## 8. Performa (target Termux/Android kelas menengah)

**[TEBAKAN-KAMI]** Anggaran: 8,3 ms/frame (120 Hz) atau 16,7 ms (60 Hz);
yang dikorbankan berurutan bila lewat: (1) resolusi backdrop 1/2→1/4,
(2) blur dual Kawase iterasi dikurangi, (3) dispersi mati, (4) refract
mati (tinggal blur+tint+rim), (5) varian turun ke pekat. Satu backdrop
bersama untuk semua kaca dalam satu grup/layar; jangan ambil backdrop
per tombol. Kaca tidak mengambil sampel kaca lain — urutan gambar:
konten → backdrop+blur → permukaan kaca → isi tajam.

---

## 9. Bedah 7 foto referensi

Semua **[OBSERVASI-FOTO]** dari melihat langsung berkasnya; gerak adalah
**[TEBAKAN-KAMI]** karena foto diam tidak membuktikan animasi. Angka dp di
sini perkiraan skala layar ponsel ±390 dp, bukan pengukuran piksel Apple.
"Diambil" = prinsip/geometrinya, bukan asetnya.

### 9.1 Panel kontrol + timer — `Haf2pqLaMAAf_Jm.jpg`

- **Komposisi:** panel timer hitam pekat selebar layar menimpa baris atas
  panel kontrol; di bawahnya dua kartu grup (konektivitas, musik), lalu
  grid 4 kolom: lingkaran toggle, kapsul Focus selebar 2 kolom, dua slider
  tegak, baris lingkaran utilitas. Latar foto/wallpaper diburamkan dan
  digelapkan kuat sampai ikon dock di bawah tinggal blob warna.
- **Radius:** timer ±36–40; kartu grup ±28; toggle lingkaran penuh;
  slider tegak kapsul penuh (radius = lebar/2); Focus kapsul penuh.
  Konsistensi lingkaran/kapsul inilah yang membuat grid terasa satu sistem.
- **Blur/tint:** kaca diam abu gelap tembus (tint hitam/abu, warna latar
  masih bocor tipis di tepi bawah lingkaran); aktif = putih pekat
  (Wi-Fi, kunci rotasi, isian slider) dengan ikon berwarna. Timer bukan
  kaca sama sekali: hitam pekat, skala + angka oranye.
- **Bayangan/rim:** sangat tipis; definisi bentuk datang dari kontras
  tint terhadap latar gelap + rim terang halus di tepi atas lingkaran.
- **Tipografi:** label putih semibold ±15–17, artis redup, angka timer
  besar tipis tabular ±48, tombol "Start Timer" kapsul cokelat-oranye
  gelap berteks oranye.
- **Gerak (tebakan):** timer morph membesar dari toggle timer; slider
  mengikuti jari dengan isian putih; toggle aktif berbalik pekat.
- **Diambil/dihindari:** aktif=pekat, panel fokus=pekat, slider kapsul.
  Dihindari ikon diam yang redup (beberapa ikon abu di kartu konektivitas
  nyaris hilang) — ikon diam Berry Cair minimal putih 85%, ≥3:1.

### 9.2 Player musik terang "Listen" — `HahVK_qbwAA1s36.jpg`

- **Komposisi:** dua layar di latar abu terang. Kiri: judul besar
  "Listen", tombol "…" lingkaran, artwork kotak membulat besar (case biru
  tembus dengan takik setengah lingkaran di kanan dan CD mengintip),
  judul/artis tengah, tombol Play hitam kapsul, tab pil + lingkaran cari.
  Kanan: case oranye terbuka + CD, judul/artis kiri, hati/"…" lingkaran,
  gelombang merah–abu berknob putih, transport kapsul, slider volume,
  bilah ikon kapsul kecil.
- **Radius:** artwork ±32–36; semua tombol lingkaran/kapsul; transport
  kapsul dengan tombol utama hitam lebih besar dan sedikit keluar dari
  kapsul, dikelilingi cincin progres merah tipis.
- **Blur/tint:** di atas latar putih polos kaca nyaris tak terlihat —
  tint putih sangat tipis; yang mendefinisikan bentuk adalah bayangan
  lembut + tepi putih/abu tipis. Artwork case adalah konten berwarna
  tembus, bukan material kontrol; jangan jadikan kartu konten kaca.
- **Bayangan:** lembut, menyebar, di bawah lingkaran "…", Play, tab bar;
  tanpa bayangan, kaca putih hilang di latar putih (anti-pola utama foto ini).
- **Tipografi:** judul besar bold rapat ±32–34, artis abu ±17, waktu
  gelombang kecil tabular abu, label tab ±11 semibold.
- **Gerak (tebakan):** artwork morph ke pemutar penuh; pil tab bergeser;
  knob gelombang mengikuti jari; tombol utama menekan (skala turun).
- **Diambil/dihindari:** satu aksi utama pekat hitam per layar, transport
  kapsul + utama menonjol, gelombang sebagai progres. Dihindari kaca
  tanpa kontur/bayangan di latar terang.

### 9.3 Library + mini player — `HahVJ-naAAAzdap.jpg`

- **Komposisi:** kiri grid 2 kolom kartu case berwarna (biru, kuning,
  oranye, cyan; hijau dan ungu terpotong di bawah), judul/artis + "⋮" di
  bawah tiap kartu; mini player kapsul dan tab pil + cari lingkaran
  mengambang di atas kartu hijau/ungu. Kanan sama dengan pemutar §9.2.
- **Radius:** kartu ±24–28 dengan takik CD; mini player dan tab kapsul
  penuh; artwork mini player lingkaran kecil di kiri.
- **Blur/tint:** warna kartu tembus kuat ke mini player/tab (hijau di
  kiri, ungu di kanan, transisi di tengah) — bukti tint adaptif mengikuti
  latar per area, bukan satu warna datar. Label hitam masih terbaca,
  tetapi mepet; saturasi backdrop yang dinaikkan berlebihan akan
  memperparah. Inilah alasan tint `biasa` Berry Cair cukup pekat (58/68%)
  dan saturasi dibatasi 1,60.
- **Bayangan/rim:** rim putih tipis mengelilingi kapsul, paling terlihat
  di atas kartu ungu; bayangan lembut memisahkan dari kartu.
- **Tipografi:** judul halaman bold ±32, judul kartu semibold ±17,
  artis abu ±15, judul mini player semibold, label tab ±11.
- **Gerak (tebakan):** mini player morph jadi pemutar penuh (artwork,
  judul, play berpindah posisi); tab pil bergeser; grid scroll di bawah
  kaca dengan scroll edge fade.
- **Diambil/dihindari:** mini player 8 dp di atas tab, satu backdrop
  bersama. Dihindari label di atas warna jenuh tanpa tint cukup.

### 9.4 Menu panggilan gelap — `HZ0Hv0_boAAo-tV.jpg`

- **Komposisi:** chat gelap; menu kaca ±70% lebar layar tumbuh dari sudut
  kanan-atas (pemicu aksi), 4 baris ikon+label dengan satu pemisah;
  tombol kembali lingkaran dan kapsul profil sebagian tertutup menu;
  bubble ungu pekat, kartu panggilan hitam pekat, composer kapsul +
  lingkaran "+"/kamera + mic ungu pekat.
- **Radius:** menu ±28–32; composer dan bubble kapsul/membulat besar;
  kartu panggilan ±20–24.
- **Blur/tint:** blur menu kuat tetapi gambar oranye/ungu di belakang
  masih menembus jelas sampai baris "Schedule call" berada di atas area
  oranye terang — kontras teks putih di situ mepet. Ini contoh nyata
  kenapa menu berteks wajib varian `tebal`, bukan `biasa` apalagi `jernih`.
- **Bayangan/rim:** rim terang tipis di tepi atas menu; bayangan dalam
  gelap memisahkan menu dari wallpaper angka besar yang ramai.
- **Tipografi:** baris menu putih regular ±17–19, ikon garis putih ±24;
  judul kartu panggilan semibold, subjudul abu, waktu kecil abu.
- **Gerak (tebakan):** menu morph dari tombol pemicu kanan-atas
  (bukan fade), isi muncul bertahap; tutup menyusut kembali ke pemicu.
- **Diambil/dihindari:** morph dari pemicu, bubble/kartu solid, mic aksen
  pekat sebagai satu-satunya warna kuat di composer. Dihindari teks latar
  yang masih terbaca menembus menu.

### 9.5 Chat terang wallpaper pantai — `HaL-OP8akAAAT3A.jpg`

- **Komposisi:** wallpaper pantai biru–toska–merah muda memenuhi layar;
  bilah atas terpecah tiga kapsul (kembali lingkaran, profil avatar+nama,
  aksi video/telepon), bubble putih solid bertumpuk kiri, satu bubble
  keluar ungu muda kanan, composer kapsul + lingkaran "+"/kamera + mic
  ungu pekat.
- **Radius:** kapsul atas penuh; bubble satu baris nyaris kapsul
  (±24–28, ekor kecil di bubble terakhir); composer kapsul penuh.
- **Blur/tint:** kapsul atas biru muda mengikuti langit, composer merah
  muda mengikuti pasir — tint mengambil warna zona wallpaper di
  belakangnya. Blur cukup kuat sampai detail wallpaper hilang, warna
  tinggal. Bubble sengaja solid putih agar teks selalu terbaca.
- **Bayangan/rim:** sangat tipis; rim putih dan sedikit bayangan
  membedakan kapsul dari wallpaper sewarna.
- **Tipografi:** nama profil semibold hitam ±17, isi bubble ±17 hitam,
  waktu abu kecil di dalam bubble kanan-bawah.
- **Gerak (tebakan):** kapsul atas materialize saat masuk chat; composer
  naik mengikuti keyboard; bubble baru muncul dari bawah.
- **Diambil/dihindari:** kapsul terpecah memberi ruang ke wallpaper,
  bubble tetap solid. Dihindari menilai bagus hanya dari efek — label
  kapsul harus lolos AA juga di zona wallpaper paling terang.

### 9.6 Kesehatan gelap — `HXDdHNtbEAAfEsd.jpg`

- **Komposisi:** latar hitam; kolom cari kapsul kaca di atas, dua kartu
  ringkas, judul "Pinned" + "Edit", kartu data solid bertumpuk
  (Steps/Sleep/Sleep Score/Medications), tab bar kaca di bawah.
- **Radius:** kartu ±24–28; cari dan tab kapsul penuh; pil aktif Browse
  kapsul di dalam tab.
- **Blur/tint:** kaca hanya di cari + tab; kartu data solid abu gelap
  (#1A1A1F-an) — pembagian lapisan yang benar. Tetapi judul "Quick Log"
  bertabrakan dengan placeholder "Search" dan teks kartu "Water"
  tertutup tab bar: scroll edge effect dan padding bawah konten gagal.
- **Bayangan/rim:** rim terang tipis di kapsul cari/tab; kartu tanpa
  bayangan berarti, dipisahkan oleh perbedaan nilai abu dari latar hitam.
- **Tipografi:** judul seksi bold ±22, label kartu berwarna semibold,
  nilai besar ±32–36 tabular dengan satuan abu, waktu abu kanan.
- **Gerak (tebakan):** tab pil bergeser; minimize tab saat scroll justru
  berbahaya di aplikasi data — Berry Cair mematikannya secara bawaan.
- **Diambil/dihindari:** data = kartu solid, kaca hanya navigasi.
  Dihindari persis tabrakan foto ini: wajib scroll edge fade 24 dp +
  padding konten sebesar tinggi tab + margin.

### 9.7 Deretan tab bar — `IMG_20261230_095604.jpg`

- **Komposisi:** empat contoh tab pil mengambang. (1) Peach terang,
  5 item termasuk Search di dalam pil, aktif Today biru. (2) Latar game
  hijau, 4 item + lingkaran cari terpisah kanan, ikon putih, aktif Home.
  (3) Ungu/oranye, 4 item + lingkaran cari peach terpisah, aktif Home
  merah. (4) Gelap film, 4 item + lingkaran cari gelap terpisah, aktif
  Home cyan.
- **Radius:** wadah kapsul penuh; pil aktif kapsul konsentris di dalam
  (radius wadah − padding); cari lingkaran penuh setinggi wadah.
- **Blur/tint:** kaca mengambil warna latar tiap contoh (peach, hijau,
  ungu, gelap) — polaritas ikon/label berbalik mengikuti latar: gelap di
  peach, putih di hijau/gelap. Pil aktif selalu satu tingkat lebih
  terang/kontras dari wadahnya, bukan warna solid mencolok.
- **Bayangan/rim:** rim terang mengelilingi wadah dan lingkaran cari,
  paling jelas di contoh gelap; bayangan lembut di bawah pil.
- **Tipografi:** label ±11 semibold di bawah ikon ±24; aktif berwarna
  aksen + ikon fill, diam netral.
- **Gerak (tebakan):** pil aktif bergeser + melebar tipis di tengah jalan;
  lingkaran cari morph jadi kolom cari; tab menyusut saat scroll.
- **Diambil/dihindari:** pil aktif + cari lingkaran terpisah adalah pola
  baku Berry Cair (3 dari 4 contoh); maksimal 5 item. Dihindari label di
  atas warna latar kuat tanpa tint cukup (contoh ungu/oranye paling mepet).

### 9.8 Cara mencapai 99% mirip tanpa menyalin aset Apple

Kemiripan visual ditentukan urutan ini, bukan logo/ikonnya:

1. **Geometri dulu:** kapsul/lingkaran konsisten, radius konsentris
   (dalam = luar − padding), margin 16, jarak antar grup 8, target 48.
   Salah geometri tidak bisa ditolong shader.
2. **Satu primitif material:** SDF rounded-rect/kapsul + backdrop dual
   Kawase + refraksi band tepi (rim membengkokkan latar, tengah rata) +
   saturasi + tint + rim specular kiri-atas + kontur tipis + bayangan
   adaptif. Blur polos tanpa refraksi rim terbaca sebagai plastik buram,
   bukan kaca cair.
3. **Polaritas adaptif:** elemen kecil berbalik terang/gelap mengikuti
   luminansi backdrop (hysteresis), elemen besar tidak berbalik.
4. **Keadaan pekat:** aktif/utama = pekat (putih/hitam/aksen), diam = kaca.
   Kontras keadaan inilah yang paling terlihat di semua foto.
5. **Gerak morph + spring:** menu dari pemicu, pil tab bergeser+stretch,
   materialize bukan fade, tekan = skala 0,96 + menyala dari titik sentuh.
6. **Tipografi rapat:** judul bold besar, label tab 11 semibold, angka
   tabular — dengan Vue Sans sendiri, bukan font Apple.
7. **Yang tidak ditiru:** ikon SF Symbols, font SF, logo, artwork, nama
   aplikasi, dan kode Apple. Ikon Vue Icons digambar sendiri (kanvas 24,
   garis 2), font Vue Sans dari nol, warna aksen ungu Berry sendiri.
   Prinsip material umum (kaca, kapsul, blur) bukan aset; ekspresi
   spesifik Apple tidak disalin.

## 10. Kesimpulan untuk implementasi 3.2.0

1. Bangun satu primitif permukaan kaca (SDF kapsul/rounded-rect + backdrop
   dual Kawase + refract band + tint + rim kiri-atas + bayangan adaptif),
   diparameteri token di TOKEN-BERRY-CAIR.md. Semua komponen adalah
   susunan primitif itu + isi tajam; tidak ada shader khusus per komponen.
2. Urutan: kapsul biasa terang/gelap → tab pil + cari → menu morph →
   bilah atas terpecah → mini player → chat composer → panel kontrol →
   jernih di atas media → mode aksesibilitas.
3. Uji wajib di HP asli: wallpaper putih, hitam, foto ramai, kartu jenuh;
   ukur kontras label tab dan menu; cek frame time saat scroll dengan
   tab+mini player aktif. Angka §5 boleh berubah setelah uji itu — yang
   tidak boleh berubah diam-diam adalah aturan: konten solid, satu lapis
   kaca, satu cahaya kiri-atas, AA lolos, bisa dimatikan.
