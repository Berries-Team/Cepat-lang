# Sintaks Berry Cair — Vue-Lang 3.2.0

Desain sintaks deklaratif **full Indonesia** untuk kaca cair Berry UI.
Dokumen ini adalah rancangan + kontrak implementasi; pasangan kerjanya
`berry-desugar.vu` (salinan termodifikasi, baseline tidak diubah),
`berry-desugar.diff`, `contoh/*.vu`, dan `docs/KITAB-BERRY-CAIR.md`
(draf siap masuk `docs/`).

Prinsip yang tidak diubah dari baseline: deklaratif per baris
`properti = nilai`, event `@nama = handler`, handler
`f nama(ev_jenis, target_id, nilai, tombol) hasil angka`, kode event
lama **tidak berubah**, Perify/fail-closed tetap, CLI Berries tetap.

## 1. Tema

Bentuk singkat (satu baris, sebelum komponen pertama):

```vue
tema = berry::cair          // ikut sistem
tema = berry::cair_terang
tema = berry::cair_gelap
tema = berry::cair_pekat    // pekat sejak awal
```

Bentuk lengkap:

```vue
tema {
    gaya = berry::cair      // satu-satunya gaya sah saat ini
    mode = terang           // terang | gelap | ikut_sistem
    aksen = "#FF375F"
    pekat = salah           // kaca lebih pekat (tembus dibatasi 15)
    kurangi_gerak = salah   // pegas/morph -> redup
    kontras = aa            // aa (4,5:1) | aaa (7:1)
    ketat = salah           // benar = nama lama ditolak, bukan diperingatkan
}
```

Tanpa tema, komponen lama berperilaku persis seperti baseline
(`kaca_cair` bawaan 0). Komponen Berry Cair baru (jenis ≥ 5) selalu
memakai bawaan kaca cair walau tema tidak ditulis. Properti tema yang
tidak dikenal atau nilai mode/kontras/gaya tidak sah **ditolak**
(fail-closed), bukan diabaikan.

## 2. Properti kaca cair

Semua komponen menerima properti ini. Rentang diperiksa desugar;
di luar rentang = galat.

| Properti | Rentang | Bawaan cair | Arti |
| --- | --- | --- | --- |
| `kaca_cair` | 0–100 | 80 | kekuatan bahan kaca cair keseluruhan (pengganti `LiquidGlass`) |
| `buram` | 0–64 | 18 | radius buram latar di belakang kaca (px) |
| `tembus` | 0–100 | 35 | persen tembus pandang; `pekat` membatasinya ke ≤ 15 |
| `pantulan` | 0–100 | 60 | pantulan cahaya permukaan (sorotan tepi atas) |
| `bias` | 0–100 | 40 | pembiasan latar di tepi bevel |
| `sudut` | 0–999, `pil`, `lingkaran` | 28 (pil untuk bilah/tombol pil/kolom/pencarian) | radius sudut; `pil`/`lingkaran` = 999 (separuh tinggi) |
| `bayangan` | 0–100 | 25 | kekuatan bayangan jatuh |
| `tepi_cahaya` | 0–100 | 70 | garis cahaya tipis di tepi kaca |

Properti umum lain: `judul`, `label`, `teks`, `ikon`, `petunjuk`
(placeholder), `nama` (identitas untuk morph), `warna`/`aksen`
(`"#RRGGBB"`), `transparansi` (lama), `letak { x y z }`,
`ukuran = n` / `ukuran { x y z }`, `lebar`, `tinggi`, `aktif`
(`benar`/`salah`), `nilai` (angka, atau teks untuk kolom),
`min`, `maks`, `selisih`, `durasi`/`sisa`/`jumlah` (alias `nilai`),
`tab`/`pilihan` (daftar teks dipisah koma), `cari` (`benar`/`salah`),
`posisi` (`kiri`/`kanan`/`tengah`), `mode` per komponen,
`gaya` (`pil`/`kapsul`/`lingkaran`/`kartu`).

Properti yang tidak dikenal kini **ditolak** dengan pesan menyebut
namanya (baseline mengabaikannya diam-diam). Sub-blok selain
`letak`/`ukuran` juga ditolak. Properti teks wajib literal berkutip.

## 3. Komponen bawaan

Kode jenis 1–4 adalah kode baseline (tidak berubah); 5–27 baru.
Alias resmi (tanpa peringatan): `tab`/`bilah_bawah` = `bilah_tab` (5;
bentuk lama `bilah_bawah::persegi_bulat` tetap 2), `menu` =
`menu_konteks` (9), `gelembung` = `gelembung_chat` (13),
`mini_pemutar` = `pemutar_mini` (14), `pemutar` = `pemutar_musik`
(15). `layar` (27) wadah layar penuh berisi solid: bawaan kaca 0,
properti eksplisit tetap menimpa.
Kolom runtime menunjuk fungsi yang sudah ada di
`stdlib/berry/komponen_ios.vu` bila ada.

| Jenis | Komponen | Bentuk khas | Runtime baseline |
| --- | --- | --- | --- |
| 1 | `tombol::lingkaran` (lama: `tombol::bulat`) | lingkaran kaca, `ukuran`, `ikon` | `berry_tombol_cari` |
| 2 | `bilah_bawah::persegi_bulat` (lama) | — | `berry_tabbawah` |
| 3 | `masukan::teks` (lama) | — | `berry_composer` |
| 4 | `formulir::dasar` (lama) | — | — |
| 5 | `bilah_tab` | pil melayang + tombol cari terpisah: `tab = "Dengar,Pustaka,Cari"`, `aktif`, `cari = benar` | `berry_tabbawah` (kapsul + pil aktif + cari Ø61) |
| 6 | `bilah_atas` | kapsul: `gaya = kapsul`, `judul`, `label` | `berry_kapsul_toolbar`/`berry_header` |
| 7 | `tombol::pil` (atau `tombol`) | pil, `label` | `berry_kapsul_toolbar` |
| 8 | `kartu` | `judul`, `label`, `sudut` | `berry_kartu` |
| 9 | `menu_konteks` | `pilihan`, `jumlah`, `@pilih`, `@klikluar` | `berry_menu_konteks` |
| 10 | `dialog` | `judul`, `teks`, `pilihan` | `berry_dialog` |
| 11 | `lembar` (`lembar_bawah`) | lembar bawah, `pilihan` | `berry_sheet` |
| 12 | `kolom_ketik` | pil ketik chat, `petunjuk` | `berry_composer` |
| 13 | `gelembung_chat` | `teks`, `posisi = kiri/kanan` | *baru* |
| 14 | `pemutar_mini` | bilah mini, `morph_ke` ke pemutar penuh | *baru* |
| 15 | `pemutar_musik` | penuh: judul, artis, `nilai`/`maks` | *baru* |
| 16 | `panel_kontrol` | wadah ubin + alih + geser | `berry_ubin_cc` |
| 17 | `pengatur_waktu` | `durasi` detik, `@waktuhabis` | *baru* |
| 18 | `kartu_kesehatan` | `judul`, `label`, `nilai`/`maks`, `ikon` | `berry_kartu` + progres |
| 19 | `alih` (alias `sakelar`; lama `toggle`) | sakelar, `aktif` | `berry_sakelar` |
| 20 | `pencarian` | pil cari, `petunjuk` | `berry_tombol_cari`/`berry_composer` |
| 21 | `toast` (alias `pemberitahuan`) | pil pemberitahuan sesaat | `berry_toast` |
| 22 | `geser` (alias `penggeser`; lama `slider`) | `nilai`/`min`/`maks` | `berry_slider` |
| 23 | `langkah` (alias `penambah`; lama `stepper`) | `nilai`/`min`/`maks`/`selisih` | *baru* (logika `stdlib/ui/stepper_angka.vu`) |
| 24 | `chip` (alias `keping`) | pil pilihan, `aktif` | `berry_chip` |
| 25 | `daftar` | `judul`, `pilihan`, `jumlah` | `berry_daftar` |
| 26 | `ubin_kontrol` | ubin panel kontrol, `ikon`, `aktif` | `berry_ubin_cc` |
| 27 | `layar` | wadah layar penuh, isi solid, `judul`, `mode` | *baru* |

Contoh pemakaian tiap komponen ada di `contoh/` (musik, chat,
panel kontrol + timer, kesehatan, deretan tab); kelimanya lolos
desugar tanpa peringatan dan jalan dengan compiler baseline.

## 4. Event

49 event baseline tetap, **kode tidak berubah**. Empat nama Inggris
diganti nama Indonesia resmi; nama lama diterima dengan peringatan
(atau ditolak pada `ketat = benar`):

| Lama | Resmi | Kode |
| --- | --- | --- |
| `@blur` | `@lepasfokus` | 36 |
| `@shortcut` | `@pintasan` | 24 |
| `@keybawah` | `@tombolbawah` | 21 |
| `@keyatas` | `@tombolatas` | 22 |

Event baru komponen Berry Cair: `@tahanlama` 89, `@usap` 90,
`@tabberubah` 91, `@jeda` 92, `@putarlagu` 93, `@berikutnya` 94,
`@sebelumnya` 95, `@suka` 96, `@waktuhabis` 97, `@morphselesai` 98,
`@pilih` 99. Event yang tidak dikenal kini **ditolak** (baseline
mengabaikannya). Pasangan `@fokus`/`@lepasfokus`,
`@tombolbawah`/`@tombolatas` sengaja simetris.

## 5. Kompatibilitas & peringatan

- `LiquidGlass` → `kaca_cair`, `slider` → `geser`,
  `stepper` → `langkah`, `toggle` → `alih`, dan 4 event di atas:
  diterima, kode/nilai sama, peringatan Indonesia ke stderr, jumlah
  peringatan dilaporkan di baris `OK berry-desugar Berry Cair · …`.
- `ketat = benar` di blok tema mengubah semua peringatan nama lama
  menjadi penolakan (untuk proyek baru/CI).
- Terbukti: `contoh/beranda_berry.vu` dan `contoh/uji_berry_49_event.vu`
  baseline lolos desugar baru (4 dan 6 peringatan) dan hasil jalannya
  sama, termasuk `OK_ALL_49_BERRY_EVENTS`.

## 6. Gerak: pegas & morph

```vue
gerak = pegas        // pegas | morph | redup | naik | tidak_ada
pegas_kaku = 180     // bawaan dari stdlib/berry/pegas.vu jenis 2
pegas_redam = 780
morph_ke = "pemutar_penuh"   // nama komponen tujuan; menyalakan morph
morph_durasi = 420           // ms
```

Morph memasangkan dua komponen lewat `nama` + `morph_ke`
(mis. `pemutar_mini` → `pemutar_musik`); selesai memicu
`@morphselesai`. Pil aktif `bilah_tab` bergerak dengan pegas antar
tab. `kurangi_gerak = benar` (tema atau per komponen) mengubah
pegas/morph/naik menjadi `redup` di hasil desugar — bukan sekadar
saran. Nilai `gerak` tidak dikenal ditolak.

## 7. Aksesibilitas

- **Target sentuh ≥ 48**: bawaan `target_sentuh = 48` untuk komponen
  interaktif. Menulis `ukuran`/`tinggi`/`target_sentuh` di bawah 48
  menaikkan target ke 48 + peringatan; pada mode ketat ditolak.
  (Baseline `bi_sentuh_valid` memakai 44; Berry Cair menaikkan ke 48
  sesuai target 3.2.0 — runtime perlu diselaraskan.)
- **Kontras AA**: `kontras = aa` bawaan (45 = 4,5:1), `aaa` = 70.
  Nilai diteruskan per komponen ke runtime; perhitungan luminansi
  latar akhir adalah tugas renderer (lihat batas).
- **`pekat`**: membatasi `tembus ≤ 15` di hasil desugar, tema maupun
  per komponen, untuk keterbacaan di latar ramai.
- **`kurangi_gerak`**: lihat §6.
- `label_akses` (nama yang dibacakan), `urutan_fokus` untuk urutan
  navigasi papan tombol/aksesibilitas.

## 8. Kontrak hasil desugar

Selain kontrak baseline (`berry_komponen_daftar(id, jenis, x, y, z, w,
h, d, glass, warna, alpha)`, `berry_ui_muat()`,
`berry_ui_kirim_event(...)` — tidak berubah), tiap komponen kini juga
mendaftarkan:

```vue
berry_cair_gaya(id, buram, tembus, pantulan, bias, sudut, bayangan,
                tepi_cahaya, gerak, pegas_kaku, pegas_redam, morph_durasi)
berry_cair_isi(id, aktif, nilai, min, maks, selisih, cari,
               target_sentuh, pekat, kurangi_gerak, kontras,
               urutan_fokus, posisi, mode)
berry_cair_teks(id, judul, label, ikon, teks, petunjuk, nama,
                morph_ke, tab, pilihan, label_akses)
berry_tema_mode() / berry_tema_pekat() /
berry_tema_kurangi_gerak() / berry_tema_kontras()
```

`glass` pada pendaftaran lama kini berisi `kaca_cair`, sehingga
runtime lama tetap menerima nilai yang masuk akal. Enum hasil:
gerak 0 tidak_ada/1 pegas/2 morph/3 redup/4 naik; mode 0 ikut
sistem/1 terang/2 gelap; posisi 0—/1 kiri/2 kanan/3 tengah;
`sudut = 999` berarti pil/lingkaran.

## 9. Batas jujur implementasi ini

- Desugar masih **per baris dan datar** seperti baseline: komponen
  tidak bersarang (panel kontrol dan ubinnya ditulis berurutan,
  bukan di dalam blok panel). Bersarang butuh parser pohon.
- Pendaftaran hasil desugar masih **stub** `balik id` seperti tahap 1;
  menggambar kaca (buram/bias/pantulan) adalah tugas renderer +
  `komponen_ios.vu`. Komponen bertanda *baru* di §3 belum punya
  fungsi runtime.
- Kontras diteruskan sebagai target, belum dihitung dari warna latar
  akhir; `aksen` tema belum diteruskan ke pendaftaran.
- `tab`/`pilihan` masih teks koma, belum daftar literal.
- Uji hanya x86_64 di mesin ini; ARM64 memakai jalur `br-arm64`
  yang sama tetapi belum dijalankan di sini.
