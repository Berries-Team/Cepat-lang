# Kitab Berry Cair

Berry Cair adalah tampilan kaca cair Vue-Lang: bilah, tombol, dan
kartu yang melayang di atas isi, memburamkan latar di belakangnya,
dan bergerak dengan pegas. Semua ditulis deklaratif berbahasa
Indonesia di berkas `.vu` yang sama dengan logikamu — tanpa HTML,
CSS, atau JavaScript terpisah.

## Mulai

```vue
masukan <arus>
masukan <berry>

tema = berry::cair

f sapa(ev_jenis: angka, target_id: angka, nilai: teks, tombol: teks) hasil angka {
    arus::baris("halo")
    balik 0
}

bilah_tab {
    tab = "Dengar,Pustaka,Cari"
    aktif = 0
    cari = benar
    @tabberubah = sapa
}

fu() hasil angka {
    jml := berry_ui_muat()
    balik 0
}
```

`tema = berry::cair` menyalakan kaca cair mengikuti mode terang/gelap
sistem. Varian: `berry::cair_terang`, `berry::cair_gelap`,
`berry::cair_pekat`. Pengaturan lengkap memakai blok tema:

```vue
tema {
    gaya = berry::cair
    mode = terang
    aksen = "#FF375F"
    pekat = salah
    kurangi_gerak = salah
    kontras = aa
}
```

## Mengatur kaca

Setiap komponen menerima properti kaca yang sama:

| Properti | Arti |
| --- | --- |
| `kaca_cair = 80` | kekuatan bahan kaca (0–100) |
| `buram = 18` | buram latar di belakang kaca (0–64) |
| `tembus = 35` | persen tembus pandang (0–100) |
| `pantulan = 60` | pantulan cahaya di permukaan |
| `bias = 40` | pembiasan latar di tepi |
| `sudut = 28` | radius sudut; `sudut = pil` untuk bentuk pil |
| `bayangan = 25` | kekuatan bayangan |
| `tepi_cahaya = 70` | garis cahaya di tepi kaca |

Tanpa ditulis pun komponen Berry Cair sudah memakai bawaan yang
seimbang; tulis hanya yang ingin kamu ubah.

## Komponen

- **Navigasi**: `bilah_tab` (pil melayang + tombol cari),
  `bilah_atas` (kapsul judul), `pencarian`.
- **Tombol**: `tombol::lingkaran` (ikon), `tombol::pil` (label).
- **Isi**: `kartu`, `daftar`, `chip`, `kartu_kesehatan`,
  `gelembung_chat`.
- **Kontrol**: `alih`, `geser`, `langkah`, `panel_kontrol`,
  `ubin_kontrol`, `pengatur_waktu`.
- **Musik**: `pemutar_mini`, `pemutar_musik`.
- **Lapisan**: `menu_konteks`, `dialog`, `lembar`, `toast`,
  `kolom_ketik`.

```vue
kartu_kesehatan {
    judul = "Langkah"
    label = "8.240 langkah"
    nilai = 8240
    maks = 10000
    ikon = "langkah"
    label_akses = "Langkah hari ini 8240 dari target 10000"
}

alih {
    label = "Pengingat minum air"
    aktif = benar
    @berubah = sapa
}

geser {
    label = "Kecerahan"
    nilai = 70
    min = 0
    maks = 100
    @berubah = sapa
}
```

Properti isi yang umum: `judul`, `label`, `teks`, `ikon`,
`petunjuk`, `aktif`, `nilai`, `min`, `maks`, `selisih`,
`tab`/`pilihan` (daftar dipisah koma), `posisi`
(`kiri`/`kanan`/`tengah`), `letak { x y z }`, `lebar`, `tinggi`.

## Event

Event ditulis `@nama = handler`. Yang paling sering dipakai:
`@klik`, `@tahanlama`, `@usap`, `@tabberubah`, `@pilih`, `@isi`,
`@berubah`, `@fokus`, `@lepasfokus`, `@tombolbawah`, `@tombolatas`,
`@pintasan`, `@kirim`, `@putarlagu`, `@jeda`, `@berikutnya`,
`@sebelumnya`, `@suka`, `@waktuhabis`, `@morphselesai`,
`@klikluar`, `@gulir`, `@tampil`, `@sembunyi`.

Nama lama `@blur`, `@shortcut`, `@keybawah`, `@keyatas` (dan
`LiquidGlass`, `slider`, `stepper`, `toggle`) masih diterima, tetapi
kamu akan mendapat peringatan beserta nama penggantinya:
`@lepasfokus`, `@pintasan`, `@tombolbawah`, `@tombolatas`,
`kaca_cair`, `geser`, `langkah`, `alih`. Proyek yang ingin bersih
sepenuhnya dapat menulis `ketat = benar` di blok tema agar nama lama
ditolak.

## Gerak pegas dan morph

```vue
pemutar_mini {
    nama = "pemutar_mini"
    morph_ke = "pemutar_penuh"
    judul = "Senja di Jakarta"
    gerak = morph
    morph_durasi = 420
    @klik = sapa
    @morphselesai = sapa
}
```

`gerak` dapat berupa `pegas`, `morph`, `redup`, `naik`, atau
`tidak_ada`. Pegas diatur dengan `pegas_kaku` dan `pegas_redam`.
Morph memasangkan komponen asal dengan tujuan bernama `morph_ke`.

## Aksesibilitas

Berry Cair menjaga tampilan tetap dapat dipakai semua orang:

- Target sentuh komponen interaktif minimum **48**; yang lebih kecil
  dinaikkan otomatis dengan peringatan.
- `kontras = aa` adalah bawaan; `aaa` untuk kontras lebih tinggi.
- `pekat = benar` membuat kaca lebih pekat agar teks mudah dibaca
  di latar ramai.
- `kurangi_gerak = benar` mengganti pegas/morph dengan redup halus.
- `label_akses` memberi nama yang dibacakan pembaca layar, dan
  `urutan_fokus` mengatur urutan navigasi.

## Contoh lengkap

Musik (Dengar/Pustaka/pemutar), chat terang/gelap, panel kontrol +
pengatur waktu, kesehatan, dan deretan tab tersedia sebagai contoh
`.vu` yang terbukti lolos desugar dan jalan; lihat folder `contoh/`
pada paket Berry Cair.
