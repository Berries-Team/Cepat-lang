# Token Berry Cair — Vue-Lang 3.2.0 (final riset, siap implementasi)

Status: final Bagian A riset 2026-12-30. Angka kontras dan spring di
bawah sudah dihitung ulang dengan rumus WCAG/spring; angka material
tetap token rancangan Berry Cair dan wajib diuji di HP asli Gagahs
sebelum dikunci sebagai bawaan rilis.

Semua angka di dokumen ini adalah **token rancangan Berry Cair**, bukan
spesifikasi Apple. Dasar dan alasan: `RISET-BERRY-CAIR.md`. Satuan `dp`
(density-independent pixel); ubah ke px sebelum masuk shader
(`px = dp × density`). Warna ditulis hex + opasitas.

Nama token memakai bahasa Indonesia agar selaras dengan diagnostik Vue:
`jernih` (clear), `biasa` (regular), `tebal` (thick), `pekat` (solid);
`terang` (light), `gelap` (dark).

---

## 1. Token global

### 1.1 Spacing dan ukuran

| Token | Nilai |
|---|---|
| `jarak.1 / 2 / 3 / 4 / 6 / 8` | 4 / 8 / 12 / 16 / 24 / 32 |
| `margin.layar` | 16 (ponsel sempit) – 20 (standar) |
| `sentuh.min` | 48 × 48 |
| `ikon.standar / kecil / besar` | 24 / 20 / 28 |
| `garis.ikon` | 2, ujung+sambungan bulat (Vue Icons) |
| `pemisah` | 1 dp, teks 12% (terang) / putih 12% (gelap) |

### 1.2 Radius

Aturan konsentris wajib: `radius.dalam = max(0, radius.luar − padding)`.
Kapsul/lingkaran: `radius = tinggi / 2`.

| Token | Nilai | Untuk |
|---|---|---|
| `radius.kapsul` | tinggi/2 | tombol, tab bar, input, pil, slider |
| `radius.menu` | 28 | menu, popover |
| `radius.panel` | 36 | sheet, panel timer, dialog besar |
| `radius.kartu` | 24 | kartu konten besar |
| `radius.kartu-kecil` | 20 | kartu kecil, bubble chat |
| `radius.thumbnail` | kartu − padding | gambar di dalam kartu |

### 1.3 Warna dasar

| Token | Terang | Gelap |
|---|---|---|
| `warna.latar` | `#F2F2F6` | `#050507` |
| `warna.permukaan` (kartu solid) | `#FFFFFF` | `#1A1A1F` |
| `warna.teks` | `#111114` | `#F5F5F7` |
| `warna.teks-redup` | `#5E5E66` | `#A6A6B0` |
| `warna.aksen` | `#5B45D6` | `#A895FF` |
| `warna.aksen-isi` (teks di atas aksen pekat) | `#FFFFFF` | `#17102E` |
| `warna.bahaya` | `#D92D20` | `#FF6B5E` |
| `warna.sukses` | `#12805C` | `#3ECF8E` |

Kontras di atas permukaan pekat (dihitung WCAG): teks-redup 6,42:1
(terang) / 7,18:1 (gelap); aksen 6,43:1 / 8,15:1 — lolos AA ≥4,5:1.

### 1.4 Tipografi (Vue Sans; sementara font OFL)

| Gaya | Ukuran/line-height | Bobot |
|---|---|---|
| `teks.judul-besar` | 34/41 | Bold |
| `teks.judul` | 22/28 | Semibold |
| `teks.isi` | 17/22 | Regular |
| `teks.isi-tebal` | 17/22 | Semibold |
| `teks.kecil` | 15/20 | Regular |
| `teks.keterangan` | 13/18 | Regular |
| `teks.tab` | 11/13 | Semibold |
| `teks.angka-besar` | 48/52 | Regular, tabular |

Jarak huruf: judul besar −0,5, judul −0,3, isi/kecil/keterangan 0,
tab +0,1 (dp). Semua angka timer/waktu/nilai data wajib tabular.

---

## 2. Token material: 4 varian × terang/gelap

Definisi parameter:

- `blur` — sigma Gaussian pendekatan (dp) untuk backdrop.
- `saturasi` — pengali saturasi backdrop (1,0 = netral), dengan clamp
  luminansi agar tidak neon/susu.
- `tint` — warna + opasitas yang dicampur di atas backdrop terblur.
- `refract` — geseran sampel maksimum di rim (dp), arah ke luar sepanjang
  normal SDF, kurva t² dari tengah band ke rim.
- `bezel` — lebar band refraksi dari rim ke dalam (dp).
- `dispersi` — geseran kanal R/B relatif terhadap vektor refract.
- `rim` — garis specular 1 dp di dalam tepi, kiri-atas → kanan-bawah.
- `kontur` — garis luar 0,5 dp pemisah dari latar sewarna.
- `sorotan-atas` — gradien putih dari atas setebal 35% tinggi elemen.
- `bayangan` — offset y / blur / warna; nilai adaptif di §2.2.
- `peredup` — lapisan gelap di bawah kaca (khusus jernih).
- `backdrop-skala` — resolusi tekstur backdrop terhadap layar.

### 2.1 Tabel final

| Parameter | jernih-terang | jernih-gelap | biasa-terang | biasa-gelap | tebal-terang | tebal-gelap | pekat-terang | pekat-gelap |
|---|---|---|---|---|---|---|---|---|
| blur (dp) | 6 | 6 | 18 | 18 | 28 | 28 | 0 | 0 |
| saturasi | 1,25 | 1,25 | 1,60 | 1,60 | 1,70 | 1,70 | 1,00 | 1,00 |
| tint | putih 12% | hitam 18% | putih 58% | `#1C1C22` 68% | putih 80% | `#1C1C22` 84% | `#FFFFFF` 100% | `#1A1A1F` 100% |
| refract (dp) | 18 | 18 | 14 | 14 | 10 | 10 | 0 | 0 |
| bezel (dp) | 24 | 24 | 20 | 20 | 16 | 16 | 0 | 0 |
| dispersi | 0,02 | 0,02 | 0,015 | 0,015 | 0,01 | 0,01 | 0 | 0 |
| rim kiri-atas | putih 75% | putih 55% | putih 70% | putih 38% | putih 65% | putih 32% | hitam 6% | putih 10% |
| rim kanan-bawah | putih 20% | putih 18% | putih 15% | putih 10% | putih 12% | putih 8% | hitam 6% | putih 10% |
| kontur luar | hitam 10% | putih 8% | hitam 8% | putih 6% | hitam 8% | putih 6% | hitam 6% | putih 6% |
| sorotan-atas | putih 14% | putih 8% | putih 18% | putih 10% | putih 16% | putih 8% | 0% | 0% |
| bayangan y/blur | 8/24 | 8/24 | 8/24 | 8/28 | 16/40 | 16/40 | 4/16 | 4/16 |
| bayangan warna | hitam 16% | hitam 42% | hitam 14% | hitam 38% | hitam 20% | hitam 44% | hitam 10% | hitam 32% |
| peredup bawah | adaptif 35–60% hitam* | 0–35% hitam* | — | — | — | — | — | — |
| backdrop-skala | 1/2 | 1/2 | 1/4 | 1/4 | 1/4 | 1/4 | — | — |
| teks di atasnya | putih, hanya besar/tebal | putih, hanya besar/tebal | `warna.teks` terang | `warna.teks` gelap | `warna.teks` terang | `warna.teks` gelap | `warna.teks` terang | `warna.teks` gelap |

\* Peredup jernih: mulai 35% di latar terang (angka resmi Apple untuk
clear), naik adaptif sampai kontras ikon/teks besar ≥3:1 (maks 60%).
Hitungan kasus putih polos: tint jernih + peredup 35% + teks putih =
2,14:1 (gagal), peredup 60% sebelum tint = 5,74:1. Teks kecil tetap
dilarang di atas jernih karena foto ramai tidak seragam. Di latar cukup
gelap peredup boleh 0%.

Pemakaian:

| Varian | Untuk | Dilarang untuk |
|---|---|---|
| `jernih` | tombol di atas foto/video, kontrol pemutar di atas artwork | teks kecil, menu, daftar |
| `biasa` | tab bar, bilah atas, mini player, composer, kolom cari | kartu konten, bubble |
| `tebal` | menu, popover, dialog, sheet berteks | tab bar (terlalu berat) |
| `pekat` | tombol utama, toggle aktif, timer, kartu konten, mode aksesibilitas | — |

Satu layar: keluarga kaca utama satu (jernih *atau* biasa/tebal);
`pekat` selalu boleh sebagai keadaan aktif/utama. Kaca tidak ditumpuk di
atas kaca — isi di atas kaca memakai fill teks 10% (pil aktif) atau pekat.

### 2.2 Adaptasi latar (wajib, bukan hiasan)

| Aturan | Nilai |
|---|---|
| Elemen kecil (tinggi ≤72: tab, bilah atas, tombol) | boleh berbalik terang↔gelap mengikuti luminansi rata-rata backdrop; ambang 0,45, hysteresis ±0,08, crossfade tint+teks 180 ms |
| Elemen besar (menu, sheet, panel) | tidak berbalik; tint diperkuat +8 poin bila backdrop berlawanan polaritas |
| Bayangan di atas teks/ramai | opasitas +8 poin dari tabel |
| Bayangan di atas latar terang polos | opasitas −6 poin (min 6%) |
| Scroll edge fade | gradien latar 24 dp di bawah bilah atas / di atas tab bar; konten memudar ke `warna.latar` sebelum menyentuh kaca |
| Tint berwarna (aksen) | hanya 1 elemen utama per layar; nada dipetakan mengikuti kecerahan backdrop, bukan fill datar; opasitas tint aksen 72% (terang) / 78% (gelap) di atas biasa |

### 2.3 Keadaan interaksi

| Keadaan | Perubahan |
|---|---|
| Ditekan | skala 0,96 (tombol) / 0,98 (kapsul besar), illumination radial dari titik sentuh +6% luminositas, rim kiri-atas +10 poin; spring `sentuh` |
| Aktif/terpilih | pil fill teks 10% (terang) / putih 14% (gelap) atau pekat untuk toggle; ikon fill, label semibold, warna aksen atau teks utama |
| Nonaktif | isi 38% opasitas, tanpa illumination; tetap ≥3:1 untuk ikon bila bermakna |
| Fokus (keyboard/aksesibilitas) | cincin 2 dp aksen di luar kontur, offset 2 dp |

### 2.4 Mode aksesibilitas (pemetaan token)

| Mode | Pemetaan |
|---|---|
| Kurangi transparansi | jernih→biasa, biasa→tebal, tebal→pekat; blur ×1,4; refract ×0,5; dispersi 0 |
| Kontras tinggi | semua kaca→pekat hitam/putih sesuai polaritas; border 1,5 dp (hitam 70% terang / putih 70% gelap); teks-redup→teks; saturasi 1,0 |
| Kurangi gerak | spring→fade 150 ms; tanpa morph/stretch/materialize/minimize; pil berpindah langsung |
| Intensitas pengguna 0..1 | interpolasi linear jernih(0)→biasa(0,5)→tebal(1) untuk blur/tint/refract/saturasi |

---

## 3. Token gerak (spring, massa 1)

Integrasi: `a = −k(x−target) − c·v; v += a·dt; x += v·dt`, dt di-clamp
maks 1/60, substep 2× bila dt > 1/90.

| Token | Response (s) | ζ dampingFraction | Stiffness k | Damping c | Untuk |
|---|---|---|---|---|---|
| `gerak.sentuh` | 0,22 | 0,82 | 816 | 46,8 | tekan, toggle, knob lepas |
| `gerak.pil` | 0,32 | 0,80 | 386 | 31,4 | pil tab pindah (+stretch lebar 8% di tengah) |
| `gerak.morph` | 0,38 | 0,78 | 273 | 25,8 | menu dari pemicu, cari↔tab, materialize |
| `gerak.tenang` | 0,50 | 0,92 | 158 | 23,1 | sheet, dialog, mini player |
| `gerak.ikuti` | 0,15 | 0,86 | 1755 | 72,0 | drag mengikuti jari |

Aturan morph:

- Menu: rect+radius pemicu → rect+radius menu (`gerak.morph`); material
  biasa→tebal diinterpolasi; isi muncul (fade + naik 4 dp) setelah 60%.
- Cari: lingkaran cari → kolom kapsul selebar layar−margin; tab pil
  menyusut jadi lingkaran tab-aktif 64; batal = kebalikan persis.
- Materialize: refract/blur/tint/rim diskalakan 0→1 dengan `gerak.morph`;
  alpha isi tetap 1. Hilang = 1→0.
- Minimize tab saat scroll (opsional per aplikasi, bawaan mati):
  tinggi 64→52, label hilang, mini player sejajar di samping; kembali
  saat scroll naik atau tab diketuk. Mati bila kurangi gerak.

---

## 4. Komponen per foto referensi

### 4.1 Tab pil + cari lingkaran — `IMG_20261230_095604.jpg`, `HahVK_qbwAA1s36.jpg`

| Bagian | Ukuran / spacing / radius | Material |
|---|---|---|
| Wadah | margin samping 16, bawah 12 di atas safe-area, tinggi 64, radius 32, padding 4 | biasa |
| Item tab | 3–5 item, lebar sama rata, tinggi 56, ikon 24 di atas label `teks.tab`, jarak ikon–label 2 | — |
| Pil aktif | tinggi 56, radius 28 (=32−4), fill teks 10% / putih 14%, ikon fill + label aksen/teks | fill, bukan kaca |
| Item diam | ikon garis + label `warna.teks-redup` (≥3:1 di atas tint biasa) | — |
| Cari terpisah | lingkaran diameter 64 (= tinggi tab), radius 32, jarak 8 dari wadah tab, ikon 24 | biasa (satu backdrop bersama tab) |
| Keadaan scroll | scroll edge fade 24 di atasnya; padding bawah konten = 64+12+16 | — |

### 4.2 Bilah atas kapsul terpecah — `HaL-OP8akAAAT3A.jpg`, `HZ0Hv0_boAAo-tV.jpg`

| Bagian | Ukuran / spacing / radius | Material |
|---|---|---|
| Kembali | lingkaran 48, ikon 24 | biasa |
| Profil/judul | kapsul tinggi 48, radius 24, padding kiri 4 kanan 16; avatar 40 lingkaran; nama `teks.isi-tebal`, status `teks.keterangan` redup | biasa |
| Aksi | kapsul tinggi 48, radius 24, berisi 1–2 tombol 48 (ikon 24) | biasa |
| Jarak antar kapsul | 8; margin layar 16; atas 8 di bawah status bar | — |
| Judul besar halaman | `teks.judul-besar` di konten (solid), bukan di dalam kaca; tombol "…" lingkaran 48 biasa di kanan | — |

### 4.3 Kartu musik / Library — `HahVJ-naAAAzdap.jpg`, `HahVK_qbwAA1s36.jpg`

Kartu adalah **konten**: artwork solid, bukan material kaca. Kesan kaca
pada artwork foto referensi tidak ditiru sebagai material; cukup rim tipis.

| Bagian | Ukuran / spacing / radius | Material |
|---|---|---|
| Grid | 2 kolom, margin 20, gap 16 | — |
| Kartu | radius 24, rasio lebar:tinggi 1 : 1,18, artwork penuh | pekat (artwork) |
| Rim kartu | garis dalam 1 dp putih 35% kiri-atas → 10% kanan-bawah; bayangan y8 blur24 hitam 14% | — |
| Label di artwork | padding 12, judul kecil semibold, kontras diuji terhadap artwork | — |
| Teks bawah kartu | judul `teks.isi-tebal`, artis `teks.kecil` redup, jarak 8 dari kartu, tombol "…" 48 di kanan | solid |
| Tombol utama Play | kapsul tinggi 56, padding samping 32, radius 28, ikon 24 + label semibold | pekat hitam (terang) / putih (gelap) |

### 4.4 Mini player — `HahVJ-naAAAzdap.jpg`

| Bagian | Ukuran / spacing / radius | Material |
|---|---|---|
| Wadah | tinggi 60, radius 30, margin samping 16, 8 di atas tab bar, padding 8 | biasa |
| Artwork | lingkaran 44 (radius 22 = 30−8 konsentris), kiri | pekat |
| Teks | judul `teks.isi-tebal` 1 baris, artis `teks.keterangan` redup; jarak 12 dari artwork | — |
| Tombol | play/pause + next, target 48, ikon 24 | fill transparan |
| Progres | garis 2 dp di tepi bawah wadah, aksen, radius 1 | — |
| Padding bawah konten | tab 64 + jarak 8 + mini 60 + margin 12 + 16 | — |

### 4.5 Pemutar gelombang (now playing) — `HahVK_qbwAA1s36.jpg`

| Bagian | Ukuran / spacing / radius | Material |
|---|---|---|
| Artwork besar | lebar layar−40, radius 24, bayangan y16 blur40 hitam 20% | pekat |
| Judul/artis | `teks.judul` / `teks.isi` redup; tombol hati & "…" lingkaran 48 biasa, jarak 8 | biasa |
| Gelombang | tinggi 44; batang lebar 3, gap 3, radius 1,5; sudah diputar = aksen, belum = teks 18%; knob lingkaran 20 putih/pekat bayangan y2 blur8 hitam 18% | solid |
| Waktu | `teks.keterangan` tabular, kiri berjalan kanan sisa, jarak 8 di bawah gelombang | — |
| Transport | kapsul tinggi 72, radius 36, padding 8; prev/next lingkaran 56; utama lingkaran 64 pekat hitam/putih, ikon 28, cincin progres 3 dp aksen di sekelilingnya | biasa + pekat |
| Volume | trek tinggi 6 radius 3 (isi teks, sisa teks 15%), knob 24, ikon kecil 20 di kedua ujung | solid |

### 4.6 Chat — `HaL-OP8akAAAT3A.jpg`, `HZ0Hv0_boAAo-tV.jpg`

| Bagian | Ukuran / spacing / radius | Material |
|---|---|---|
| Bilah atas | seperti §4.2 (kembali, profil, aksi video/telepon) | biasa |
| Bubble masuk | radius 20 (sudut ekor bawah 6), padding 12×16, maks lebar 78% layar | pekat permukaan |
| Bubble keluar | sama, warna aksen pekat, teks `warna.aksen-isi` | pekat aksen |
| Bubble panggilan | radius 20, ikon dalam lingkaran 40, judul semibold + keterangan redup + waktu | pekat |
| Waktu di bubble | `teks.keterangan` 11/13 tabular, redup, kanan bawah | — |
| Menu panggilan | lebar 260, radius 28, baris 52, ikon 24 + jarak 16, pemisah 1 dp 12%; morph dari tombol aksi | tebal |
| Composer | kapsul tinggi 52, radius 26, padding samping 16, placeholder redup; ikon lampiran di dalam kanan | biasa |
| Tombol samping composer | "+" lingkaran 52, kamera lingkaran 52, mic lingkaran 52 aksen pekat; jarak antar 8, margin 16 | biasa + pekat aksen |

### 4.7 Panel kontrol + timer — `Haf2pqLaMAAf_Jm.jpg`

Latar panel: backdrop diburamkan tebal + digelapkan hitam 35% (terang
maupun gelap) agar kontrol menonjol.

| Bagian | Ukuran / spacing / radius | Material |
|---|---|---|
| Grid | 4 kolom, margin 16, gap 16 | — |
| Toggle lingkaran | diameter 64, ikon 28; diam = biasa-gelap; aktif = pekat putih, ikon berwarna; ikon diam putih 85% (≥3:1) | biasa / pekat |
| Toggle kapsul lebar | tinggi 64, radius 32, ikon dalam lingkaran 44 + label semibold | biasa-gelap |
| Slider tegak | lebar 72, tinggi 168, radius 36; isian pekat putih dari bawah; ikon 28 di bawah, warna aksen saat penuh | biasa-gelap + pekat |
| Kartu grup (konektivitas/musik) | radius 28, padding 16 | biasa-gelap |
| Panel timer | radius 36, padding 20; skala tick lebar 3 gap 7 tinggi 28, label tiap 5; penunjuk segitiga 12; angka `teks.angka-besar` tabular; tombol mulai kapsul tinggi 48 padding samping 20 | pekat hitam, aksen oranye `#FF8A00` (warna fungsi timer, bukan aksen aplikasi) |

### 4.8 Kesehatan / data — `HXDdHNtbEAAfEsd.jpg`

| Bagian | Ukuran / spacing / radius | Material |
|---|---|---|
| Kolom cari atas | kapsul tinggi 52, radius 26, margin 16, ikon 20 + placeholder; **scroll edge fade wajib** agar judul tidak bertabrakan (anti-pola foto) | biasa |
| Kartu ringkas | 2 kolom gap 12, radius 24, padding 16, ikon 28 berwarna + label semibold + keterangan | pekat permukaan |
| Judul seksi | `teks.judul` + aksi "Ubah" aksen semibold kanan | solid |
| Kartu data | radius 24, padding 16, gap antar kartu 12; kepala: ikon+label berwarna semibold, waktu redup kanan; nilai besar 34/41 tabular + satuan redup; mini grafik kanan | pekat permukaan |
| Tab bar | seperti §4.1; padding bawah konten = 64+12+16 agar kartu terakhir tidak tertutup | biasa |

---

## 5. Pemetaan ke shader (uniform)

Satu primitif untuk semua komponen; komponen hanya mengisi uniform +
menggambar isi tajam di atasnya.

| Uniform | Sumber token |
|---|---|
| `uCenter`, `uHalf`, `uRadius` | rect komponen (px), radius konsentris |
| `uBlurred` | backdrop dual Kawase (skala §2.1), diberi padding refract+blur |
| `uSharp` (opsional) | backdrop tajam untuk rim jernih/biasa |
| `uBezel`, `uRefract`, `uDispersion` | tabel §2.1 (px) |
| `uSaturation`, `uTint` | tabel §2.1 |
| `uRimLit`, `uRimDim`, `uLightDir` | rim kiri-atas; `uLightDir = normalize(-1, 1)` (y ke atas) |
| `uMaterialize` | 0..1 dari `gerak.morph` |
| `uPress`, `uPressPos` | illumination sentuh §2.3 |
| `uFlip` | 0 terang / 1 gelap dari adaptasi §2.2 (satu skalar per elemen, teks ikut) |

Urutan gambar: konten → ambil backdrop (satu per grup) → blur dual Kawase
→ permukaan kaca (SDF+refract+saturasi+tint+rim) → bayangan di bawah
permukaan → isi tajam. Kaca tidak mengambil sampel kaca lain.

Degradasi performa berurutan bila frame lewat anggaran: backdrop 1/2→1/4
→ iterasi Kawase turun → dispersi mati → refract 0 → varian pekat.

---

## 6. Checklist verifikasi sebelum token dikunci

- [ ] Label tab, menu, bilah atas lolos AA (teks ≥4,5:1, ikon ≥3:1) di
      wallpaper putih, hitam, foto ramai, dan kartu jenuh hijau/ungu
- [ ] Jernih hanya di atas media, peredup adaptif jalan, tanpa teks kecil
- [ ] Radius dalam selalu konsentris (tab 32→pil 28, mini 30→artwork 22)
- [ ] Satu lapis kaca per grup; tidak ada kaca di kartu/bubble/daftar
- [ ] Semua rim terang dari kiri-atas; kaca terlihat di latar putih polos
- [ ] Morph menu/cari dari pemicu; pil tab stretch; kurangi gerak = fade
- [ ] Kurangi transparansi & kontras tinggi mengubah token sesuai §2.4
- [ ] Scroll di bawah tab/bilah atas tidak menabrak judul (scroll edge)
- [ ] Frame time di HP asli: scroll + tab + mini player dalam anggaran
- [ ] Tidak ada aset/font/ikon pihak lain; Vue Icons & Vue Sans sendiri
