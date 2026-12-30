# Belajar Berry Cair

Berry Cair adalah tampilan bawaan Vue-Lang: kontrol melayang seperti
tetesan kaca cair di atas isi. Isi (daftar, teks, gambar, gelembung
chat) tetap solid dan mudah dibaca; kaca hanya untuk kontrol yang
bisa disentuh — bilah tab, bilah atas, menu, pemutar mini, panel
kontrol. Semua ditulis deklaratif berbahasa Indonesia di berkas
`.vu` yang sama dengan logikamu, tanpa HTML, CSS, atau JavaScript
terpisah.

## 1. Menyalakan tema

```vue
masukan <arus>
masukan <berry>

tema = berry::cair
```

Satu baris itu menyalakan kaca cair mengikuti mode terang/gelap
sistem. Varian singkat: `berry::cair_terang`, `berry::cair_gelap`,
`berry::cair_pekat` (kaca lebih pekat sejak awal, untuk latar ramai).

Pengaturan lengkap memakai blok tema:

```vue
tema {
    gaya = berry::cair
    mode = terang        // terang | gelap | ikut_sistem
    aksen = "#FF375F"
    pekat = salah        // benar = kaca dipekatkan
    kurangi_gerak = salah
    kontras = aa         // aa | aaa
}
```

## 2. Komponen pertama: bilah tab

```vue
f tab_dipilih(ev_jenis: angka, target_id: angka, nilai: teks, tombol: teks) hasil angka {
    arus::baris("tab berubah")
    balik 0
}

tab {
    tab = "Dengar,Pustaka,Radio"
    aktif = 0
    cari = benar
    @tabberubah = tab_dipilih
}

fu() hasil angka {
    jml := berry_ui_muat()
    balik 0
}
```

`tab` (nama panjangnya `bilah_tab`, alias `bilah_bawah`) adalah pil
melayang berisi 3–5 tab; tab aktif diberi pil penanda, dan tombol
cari terpisah jadi lingkaran sendiri bila `cari = benar`. Warna isi
di belakangnya tembus memburam — itulah kaca cairnya.

## 3. Mengatur kaca

Setiap komponen menerima delapan properti kaca yang sama. Tanpa
ditulis pun bawaannya sudah seimbang; tulis hanya yang ingin diubah:

```vue
bilah_atas {
    judul = "Musik"
    gaya = kapsul
    kaca_cair = 85    // kekuatan bahan kaca, 0-100
    buram = 20        // buram latar di belakang kaca, 0-64
    tembus = 30       // persen tembus pandang, 0-100
    pantulan = 65     // pantulan cahaya permukaan, 0-100
    bias = 45         // pembiasan latar di tepi, 0-100
    sudut = pil       // radius sudut, atau angka; pil/lingkaran
    bayangan = 30     // kekuatan bayangan, 0-100
    tepi_cahaya = 75  // garis cahaya di tepi kaca, 0-100
}
```

Aturan praktis: jangan tumpuk kaca di atas kaca, dan kalau teks mulai
sulit dibaca di latar ramai, naikkan `pekat` atau turunkan `tembus`
— terbaca dulu, cantik kemudian.

## 4. Layar, kartu, dan isi yang solid

`layar` adalah wadah satu layar penuh; isinya solid, bukan kaca.
Kartu isi juga solid atau nyaris solid, kaca hanya di kontrolnya:

```vue
layar {
    judul = "Kesehatan"
    mode = gelap
}

kartu {
    judul = "Langkah"
    label = "8.240 langkah"
    nilai = 8240
    maks = 10000
    ikon = "langkah"
    label_akses = "Langkah hari ini 8240 dari target 10000"
    @klik = tab_dipilih
}
```

## 5. Chat: gelembung solid, kontrol kaca

```vue
gelembung {
    teks = "Halo, apa kabar?"
    posisi = kanan
    @tahanlama = tab_dipilih
}

menu {
    pilihan = "Panggilan suara,Panggilan video,Kirim tautan"
    @pilih = tab_dipilih
    @klikluar = tab_dipilih
}

kolom_ketik {
    petunjuk = "Tulis pesan"
    @isi = tab_dipilih
    @lepasfokus = tab_dipilih
    @tombolbawah = tab_dipilih
    @pintasan = tab_dipilih
    @kirim = tab_dipilih
}
```

Header chat terpecah jadi kapsul-kapsul kaca terpisah (kembali,
profil, aksi); gelembung tetap solid; menu tumbuh dari tombol
pemicunya dengan buram kuat agar teks latar tidak ikut terbaca.

## 6. Musik: mini_pemutar membesar jadi pemutar

```vue
mini_pemutar {
    nama = "mini"
    morph_ke = "penuh"
    judul = "Senja di Jakarta"
    label = "Penyanyi"
    gerak = morph
    morph_durasi = 420
    @klik = tab_dipilih
    @putarlagu = tab_dipilih
    @berikutnya = tab_dipilih
}

pemutar {
    nama = "penuh"
    judul = "Senja di Jakarta"
    nilai = 92
    maks = 228
    @jeda = tab_dipilih
    @sebelumnya = tab_dipilih
    @suka = tab_dipilih
    @morphselesai = tab_dipilih
}
```

`morph_ke` memasangkan pemutar mini dengan pemutar penuh bernama
tujuan; perpindahannya berpegas, bukan lompat. `gerak` dapat berupa
`pegas`, `morph`, `redup`, `naik`, atau `tidak_ada`; pegas diatur
`pegas_kaku` dan `pegas_redam`.

## 7. Panel kontrol dan pengatur waktu

```vue
panel_kontrol {
    judul = "Panel kontrol"
}

pengatur_waktu {
    durasi = 900
    @waktuhabis = tab_dipilih
}

dialog {
    judul = "Hapus lagu?"
    teks = "Tindakan ini tidak bisa dibatalkan."
    pilihan = "Batal,Hapus"
    @pilih = tab_dipilih
}
```

Di panel kontrol, ubin yang aktif menjadi putih solid dengan ikon
berwarna; yang diam tetap kaca. Panel penting seperti pengatur
waktu boleh hitam pekat dengan angka besar yang mudah dibaca.

## 8. Aksesibilitas

- Target sentuh komponen interaktif minimum **48**; yang lebih kecil
  dinaikkan otomatis dengan peringatan.
- `kontras = aa` adalah bawaan (4,5:1); `aaa` untuk 7:1.
- `pekat = benar` membatasi tembus agar teks terbaca di latar ramai.
- `kurangi_gerak = benar` mengganti pegas/morph dengan redup halus.
- `label_akses` memberi nama yang dibacakan pembaca layar;
  `urutan_fokus` mengatur urutan navigasi papan tombol.

## 9. Nama lama

Nama Inggris lama masih diterima, tetapi kamu mendapat peringatan
beserta penggantinya: `@blur` → `@lepasfokus`, `@shortcut` →
`@pintasan`, `@keybawah` → `@tombolbawah`, `@keyatas` →
`@tombolatas`, `LiquidGlass` → `kaca_cair`, `slider` → `geser`,
`stepper` → `langkah`, `toggle` → `alih`. Proyek baru dapat menulis
`ketat = benar` di blok tema agar nama lama ditolak, bukan
diperingatkan.

Contoh lengkap musik, chat, panel kontrol + pengatur waktu,
kesehatan, dan deretan tab ada di folder `contoh/` paket Berry Cair.
Referensi lengkapnya: `DOCS-BERRY-CAIR.md`.
