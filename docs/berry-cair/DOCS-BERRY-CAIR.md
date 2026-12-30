# Docs Berry Cair — Referensi

Referensi sintaks deklaratif Berry Cair (Vue-Lang 3.2.0). Bentuk
dasar: komponen ditulis sebagai blok `nama { properti = nilai }`,
event sebagai `@nama = handler`, handler berbentuk
`f nama(ev_jenis: angka, target_id: angka, nilai: teks, tombol: teks) hasil angka`.
Properti, event, dan nilai yang tidak dikenal atau di luar rentang
**ditolak** dengan pesan Indonesia (fail-closed), bukan diabaikan.

## Tema

```vue
tema = berry::cair          // ikut sistem
tema = berry::cair_terang
tema = berry::cair_gelap
tema = berry::cair_pekat
```

| Properti blok `tema { }` | Nilai | Arti |
| --- | --- | --- |
| `gaya` | `berry::cair` | satu-satunya gaya sah saat ini |
| `mode` | `terang` \| `gelap` \| `ikut_sistem` | mode warna |
| `aksen` | `"#RRGGBB"` | warna aksen |
| `pekat` | `benar` \| `salah` | batasi `tembus` ≤ 15 |
| `kurangi_gerak` | `benar` \| `salah` | pegas/morph → redup |
| `kontras` | `aa` (4,5:1) \| `aaa` (7:1) | target kontras teks |
| `ketat` | `benar` \| `salah` | nama lama ditolak, bukan diperingatkan |

Tanpa tema, komponen lama berperilaku seperti sebelumnya
(`kaca_cair` bawaan 0); komponen Berry Cair selalu memakai bawaan
kaca cair.

## Properti kaca (semua komponen)

| Properti | Rentang | Bawaan cair | Arti |
| --- | --- | --- | --- |
| `kaca_cair` | 0–100 | 80 | kekuatan bahan kaca cair keseluruhan |
| `buram` | 0–64 | 18 | radius buram latar di belakang kaca |
| `tembus` | 0–100 | 35 | persen tembus pandang (`pekat` ≤ 15) |
| `pantulan` | 0–100 | 60 | pantulan cahaya permukaan |
| `bias` | 0–100 | 40 | pembiasan latar di tepi |
| `sudut` | 0–999, `pil`, `lingkaran` | 28 (pil untuk bilah/tombol pil/kolom/pencarian) | radius sudut; `pil`/`lingkaran` = separuh tinggi |
| `bayangan` | 0–100 | 25 | kekuatan bayangan jatuh |
| `tepi_cahaya` | 0–100 | 70 | garis cahaya tipis di tepi kaca |

Properti umum: `judul`, `label`, `teks`, `ikon`, `petunjuk`,
`nama` (identitas morph), `warna`/`aksen` (`"#RRGGBB"`),
`transparansi`, `letak { x y z }`, `ukuran`, `lebar`, `tinggi`,
`aktif` (`benar`/`salah`), `nilai`, `min`, `maks`, `selisih`,
`durasi`/`sisa`/`jumlah` (alias `nilai`), `tab`/`pilihan` (teks
dipisah koma), `cari`, `posisi` (`kiri`/`kanan`/`tengah`), `mode`,
`gaya` (`pil`/`kapsul`/`lingkaran`/`kartu`), `target_sentuh`,
`label_akses`, `urutan_fokus`, `pekat`, `kurangi_gerak`, `kontras`.
Properti teks wajib literal berkutip.

## Komponen

| Komponen | Alias resmi | Jenis | Bentuk khas |
| --- | --- | --- | --- |
| `layar` | — | 27 | wadah layar penuh, isi solid (kaca bawaan 0) |
| `bilah_atas` | — | 6 | kapsul judul/aksi |
| `bilah_bawah` | `bilah_tab`, `tab` | 5 | pil melayang 3–5 tab + cari terpisah (`cari = benar`) |
| `kartu` | `kartu_kesehatan` (18) | 8 | judul, label, nilai/maks, ikon |
| `menu` | `menu_konteks` | 9 | `pilihan`, `@pilih`, `@klikluar` |
| `dialog` | — | 10 | judul, teks, pilihan |
| `kolom_ketik` | — | 12 | pil ketik chat, `petunjuk` |
| `gelembung` | `gelembung_chat` | 13 | teks, `posisi = kiri/kanan`, solid |
| `mini_pemutar` | `pemutar_mini` | 14 | bilah mini, `morph_ke` ke pemutar penuh |
| `pemutar` | `pemutar_musik` | 15 | penuh: judul, artis, nilai/maks |
| `panel_kontrol` | `ubin_kontrol` (26) | 16 | wadah ubin + alih + geser |
| `pengatur_waktu` | — | 17 | `durasi` detik, `@waktuhabis` |
| `tombol::lingkaran` | `tombol::pil` (7), `tombol` (7) | 1 | lingkaran/pil kaca, ikon/label |
| `alih` | `sakelar` | 19 | sakelar, `aktif` |
| `pencarian` | — | 20 | pil cari, `petunjuk` |
| `toast` | `pemberitahuan` | 21 | pil pemberitahuan sesaat |
| `geser` | `penggeser` | 22 | nilai/min/maks |
| `langkah` | `penambah` | 23 | nilai/min/maks/selisih |
| `chip` | `keping` | 24 | pil pilihan, `aktif` |
| `daftar` | — | 25 | judul, pilihan, jumlah |
| `lembar` | `lembar_bawah` | 11 | lembar bawah, pilihan |

Nama lama yang masih diterima dengan peringatan:
`bilah_bawah::persegi_bulat` (jenis 2), `masukan::teks` (3),
`formulir::dasar` (4), `tombol::bulat` (1), `toggle`, `slider`,
`stepper`, properti `LiquidGlass`.

## Event

Event ditulis `@nama = handler`. Empat nama Inggris diganti nama
Indonesia resmi; kode event tidak berubah, nama lama diterima dengan
peringatan (ditolak pada `ketat = benar`):

| Lama | Resmi | Kode |
| --- | --- | --- |
| `@blur` | `@lepasfokus` | 36 |
| `@shortcut` | `@pintasan` | 24 |
| `@keybawah` | `@tombolbawah` | 21 |
| `@keyatas` | `@tombolatas` | 22 |

Event komponen Berry Cair: `@tahanlama` 89, `@usap` 90,
`@tabberubah` 91, `@jeda` 92, `@putarlagu` 93, `@berikutnya` 94,
`@sebelumnya` 95, `@suka` 96, `@waktuhabis` 97, `@morphselesai` 98,
`@pilih` 99. Event dasar yang sering dipakai: `@klik`, `@klikkanan`,
`@masuk`, `@keluar`, `@isi`, `@berubah`, `@fokus`, `@kirim`,
`@gulir`, `@tampil`, `@sembunyi`, `@klikluar`. Seluruh 49 event
dasar tetap sah dengan kode yang sama; event tak dikenal ditolak.

## Gerak

| Properti | Nilai | Arti |
| --- | --- | --- |
| `gerak` | `pegas` \| `morph` \| `redup` \| `naik` \| `tidak_ada` | jenis gerak |
| `pegas_kaku` | angka, bawaan 180 | kekakuan pegas |
| `pegas_redam` | angka, bawaan 780 | redaman pegas |
| `morph_ke` | teks nama tujuan | memasangkan morph, menyalakan gerak morph |
| `morph_durasi` | ms, bawaan 420 | lama morph |

`kurangi_gerak = benar` (tema atau per komponen) mengubah
pegas/morph/naik menjadi `redup` pada hasil akhir.

## Aksesibilitas

- `target_sentuh` minimum 48 untuk komponen interaktif; nilai
  `ukuran`/`tinggi`/`target_sentuh` di bawah 48 dinaikkan ke 48
  dengan peringatan (ditolak pada mode ketat).
- `kontras = aa` bawaan (target 4,5:1), `aaa` = 7:1; target
  diteruskan per komponen ke renderer.
- `pekat = benar` membatasi `tembus` ≤ 15.
- `label_akses` nama yang dibacakan; `urutan_fokus` urutan navigasi.

## Galat yang ditolak

Properti/event/komponen tak dikenal, nilai kaca di luar rentang,
mode/kontras/gaya tema tak sah, properti teks tanpa kutip, sub-blok
selain `letak`/`ukuran`, dan — pada `ketat = benar` — semua nama
lama. Pesan galat berbahasa Indonesia dan menyebut nama yang salah.
