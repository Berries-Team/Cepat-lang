# Belajar Vue-Lang

Urutan belajar: pengenalan → variabel → fungsi → percabangan → perulangan →
teks & larik → proyek Berries. Semua potongan kode di halaman ini diambil dari
contoh yang **dijalankan dan terbukti** pada Vue-Lang 3.1 (x86_64);
berkas aslinya dirujuk di tiap bab. Rilis terbaru Vue-Lang adalah 3.3.0. Contoh dalam dokumen ini terakhir terbukti jalan pada 3.1 dan sedang dipastikan ulang untuk 3.3.0.

## 1. Pengenalan

Vue-Lang adalah bahasa sistem berbahasa Indonesia yang dikompilasi langsung
menjadi biner native Linux `x86_64` dan Android/Termux `ARM64`, dengan
Berries sebagai perkakas resmi yang dipanggil dengan perintah `br`, dan
Perify — lapisan pemeriksaan keamanan yang menolak yang melanggar aturan
sebelum dijalankan — yang selalu aktif di seluruh alurnya. Program terkecil (`contoh/dasar/helo.vu`, output `helo`):

```vue
masukan <arus>

fu() hasil angka {
    arus::baris("helo")
    balik 0
}
```

`masukan <arus>` memasukkan modul arus (keluaran/masukan), `fu()` adalah
titik masuk, dan `balik 0` adalah kode keluar.

## 2. Variabel

Deklarasi memakai `:=`, penugasan ulang memakai `=`:

```vue
total := 0
total = total + 5
```

## 3. Fungsi

`f` mendefinisikan fungsi, `hasil` menyatakan tipe balik (`nol` = tanpa
nilai). Dari `contoh/dasar/fungsi.vu` (output `Selamat datang di Vue!` lalu
`halo, dunia!`):

```vue
masukan <arus>

f sapa() hasil nol {
    arus::baris("halo, dunia!")
}

fu() hasil angka {
    arus::baris("Selamat datang di Vue!")
    sapa()
    balik 0
}
```

Fungsi juga bisa mengembalikan teks (`contoh/dasar/nilai-fungsi.vu`).
Parameter teks diteruskan dengan gadai: gadai meminjamkan data untuk
dibaca (`gadai baca`) atau diubah (`gadai ubah`) tanpa menyerahkan
kepemilikannya; aturan lengkapnya materi lanjutan. Contohnya gadai baca/ubah
(`contoh/dasar/mandiri.vu`, `contoh/dasar/gadai-ubah.vu`):

```vue
f sapa(gadai baca pesan: teks) hasil nol {
    arus::baris(pesan)
}
// panggilan: sapa(gadai baca salam)
```

## 4. Percabangan

Dari `contoh/dasar/percabangan.vu` (output `jalur benar`):

```vue
aktif := benar
kalau (aktif) {
    arus::baris("jalur benar")
} lain {
    arus::baris("jalur salah")
}
```

Bentuk resmi rantai percabangan adalah
`kalau (k) { } tidak kalau (k) { } lain { }`. Bentuk lama
`kalau tidak { }` tetap sah, tetapi contoh baru memakai bentuk resmi.

## 5. Perulangan

`selama` mengulang selama kondisi benar (terbukti: jumlah 1..5 = 15):

```vue
total := 0
i := 1
selama (i <= 5) {
    total = total + i
    i = i + 1
}
arus::baris(total)
```

Di dalam `selama`, `henti` menghentikan loop terdekat dan
`lanjut` langsung ke pemeriksaan kondisi berikutnya; keduanya
berdiri sendiri pada satu baris. Negasi logika memakai `bukan`:

```vue
i := 0
total := 0
selama (i < 10) {
    i = i + 1
    kalau (i % 2 == 0) {
        lanjut
    }
    kalau (bukan i < 8) {
        henti
    }
    total = total + i
}
// total = 1 + 3 + 5 + 7 = 16
```

`untuk` dan `pilih` belum ada di Vue-Lang dan ditolak dengan
diagnostik `VUE013`; pakai `selama` dan rantai
`kalau`/`tidak kalau`/`lain`.

## 6. Teks dan larik

Teks digabung dengan `+`, panjangnya dihitung `teks::panjang`. Larik
dibuat dengan `larik::baru(jumlah)`, isinya diubah dengan
`larik::ubah(larik, indeks, nilai)`, dan dibaca dengan
`larik::ambil(larik, indeks)`. Contoh lengkap ini mencetak
`halo dunia`, lalu `10`, lalu `7`:

```vue
masukan <arus>
masukan <teks>
masukan <larik>

fu() hasil angka {
    s := "halo" + " dunia"
    arus::baris(s)
    arus::baris(teks::panjang(gadai baca s))
    a := larik::baru(3)
    larik::ubah(a, 0, 7)
    arus::baris(larik::ambil(a, 0))
    balik 0
}
```

Escape di dalam literal teks terurai menjadi byte aslinya:
`arus::baris("a\tb")` mencetak `a`, tab asli, lalu `b`. Escape yang
sah hanya `\n`, `\t`, `\r`, `\\`, `\"`, dan `\0`; escape lain
ditolak compiler dan Perify.

Bentuk (struct) dideklarasikan dengan `bentuk`, dibuat dengan literal,
dan dikembalikan dari fungsi dengan `balik kurir`:

```vue
bentuk Hasil {
    slot: angka
    indeks: angka
}
f buat(x: angka) hasil Hasil {
    res := Hasil { slot: x, indeks: x + 1 }
    balik kurir res
}
// h := buat(7); h.slot -> 7; h2 := h; h2.indeks -> 8
```

## 7. Proyek Berries

Proyek dinyatakan di `berries.vue` di akar toolchain dan dibangun dengan
lima perintah dasar Berries: `br bangun`, `br jalankan`, `br daftar`,
`br warna [tema]`, `br versi` (perintah `br` lain ada di `DOCS.md`). Contoh proyek lengkap yang terbukti
`br bangun` + `br jalankan` ada di [`../contoh/halo-3.1/`](../contoh/halo-3.1/README.md).
Perify ikut otomatis di mana pun; tidak ada blok untuk mematikannya.

Lanjut ke [`DOCS.md`](DOCS.md) untuk katalog fungsi/alat/sintaks, dan
[`SPESIFIKASI-BAHASA.md`](SPESIFIKASI-BAHASA.md) untuk batas yang sudah dan
belum terspesifikasi.
