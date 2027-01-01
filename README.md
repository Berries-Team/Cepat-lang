# Vue-Lang

Bahasa pemrograman Indonesia untuk web, game, aplikasi, server, dan sistem.

Full `.vu`, full Indo, tanpa GC, tanpa LLVM. Kompilasi ke biner native ARM64 dan x86_64, dengan target macOS.

## Contoh

```vue
masukan <arus>

fu() hasil angka {
    arus::baris("helo")
    balik 0
}
```

## Mulai

```sh
git clone https://github.com/Berries-Team/Vue-Lang.git
cd Vue-Lang
sh install.sh
br versi
br jalankan contoh/dasar/helo.vu
```

Proyek memakai `berries.vue`:

```sh
br bangun
br jalankan
```

## Isi repo

- `docs/LEARN.md` — belajar dari dasar
- `docs/DOCS.md` — dokumentasi fungsi
- `contoh/` — contoh program
- `stdlib/` — pustaka standar, termasuk Cherry Engine dan modul `situs`
- `benchmark/` — hasil benchmark

Berries adalah manajer proyeknya. Perify adalah pemeriksa keamanannya.

Versi rilis terbaru: 3.3.0.

Lisensi: Apache-2.0.
