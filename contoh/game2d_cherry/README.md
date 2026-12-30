# game2d_cherry — game 2D Cherry ECS + aset sprite/atlas di web (fase 3)

Pemakai menulis Vue saja. `utama.vu` dikompilasi compiler native
`cherry-fase0/b-wasm-situs/wasm-situs.vu` menjadi `hasil-web/utama.wasm`
+ host `hasil-web/index.html` (HTML/JS hanya hasil generate, bukan
sumber; `index.html` tidak disimpan di pohon — hasilkan dulu dengan
perintah di bawah, `utama.wasm` hasil generate disimpan). `server.vu`
adalah backend native modul `situs` yang melayani kedua berkas itu
dari cache memori + API.

Sintaks biasa Vue full Indo di `utama.vu`:

```vu
masukan <situs>
masukan <cherry>

f tembak() hasil nol {
    cherry::ledak()
    teks::ubah_angka("label_hidup", "Sprite hidup: ", ecs::hidup())
}

adegan::dasar {
    id = "adegan_game2d"
    lebar = 720
    tinggi = 405
    @klik = tembak
    dunia::ecs {
        kapasitas = 20000
        jumlah = 3000
        benih = 42
    }
    atlas::dasar {
        lebar = 256
        tinggi = 256
        kolom = 8
        baris = 8
    }
    sprite::dasar {
        ukuran = 28
        kecepatan = 120
    }
}

fu() hasil angka {
    cherry::mulai()
    balik 0
}
```

- `dunia::ecs`: dunia ECS arketipe SoA di WASM. Tiga segmen arketipe
  (posisi+kecepatan+sprite 80%, posisi+sprite statis 15%,
  posisi+kecepatan+sprite+nyawa 5%), sistem gerak hanya menyentuh
  segmen bergerak, kemas batch sprite f32 delapan field per sprite,
  rentang kotor dicatat untuk unggah sebagian. Perify: kapasitas
  1..100000, jumlah 1..kapasitas.
- `atlas::dasar`: satu tekstur atlas prosedural RGBA dibuat di WASM
  (`ecs2d_atlas_isi`), sel bentuk lingkaran/belah ketupat/kotak/
  segitiga delapan warna. Perify: 16..1024, habis dibagi kolom/baris.
- `sprite::dasar`: ukuran gambar dan kecepatan awal piksel per detik.
- API fungsi: `cherry::ledak()` membunuh sampai 25 sprite segmen
  bergerak (gelombang baru bila tipis), `cherry::tambah_sprite(n)`
  menambah sprite, `ecs::hidup()` membaca jumlah entitas hidup.
- Renderer host: WebGL2 sprite instanced satu draw call + satu
  tekstur atlas, fallback kanvas 2D CPU. Jalur kubus fase 2 tetap
  WebGPU → WebGL2 → CPU; jalur sprite 2D belum WebGPU.
- ECS native lengkap (migrasi komponen, query, tabrak, nyawa,
  animasi, kemas kotor) ada di `stdlib/cherry/ecs.vu`, registri
  tekstur/atlas/sprite di `stdlib/cherry/aset2d.vu`.

Klik adegan/tombol meledakkan sprite dan menambah skor, level naik
tiap 10 ledakan dan sprite bertambah. Tombol "Unduh potret render"
mengunduh PNG canvas; `window.__profilSitus.ringkas()` dan
`window.__ecs2d` memberi renderer, tier, dan jumlah hidup.

## Hasilkan + jalankan

```sh
# dari akar repo: hasilkan wasm + host (Perify situs ikut)
bin/br-x86_64 jalankan cherry-fase0/b-wasm-situs/wasm-situs.vu \
  contoh/game2d_cherry/utama.vu \
  contoh/game2d_cherry/hasil-web/utama.wasm \
  contoh/game2d_cherry/hasil-web/index.html

# periksa hasil bangun kosong atau rusak gagal berisik
bin/br-x86_64 jalankan contoh/game_web/periksa-web.vu contoh/game2d_cherry/hasil-web

# backend: bangun (Perify profil ketat) lalu jalankan dari folder ini
cd contoh/game2d_cherry
../../bin/br-x86_64 bangun
./hasil/app 18092 100
# atau tanpa bangun: ../../bin/br-x86_64 jalankan server.vu 18092 100
```

Buka `http://127.0.0.1:18092/`. Rute: `/`, `/utama.wasm`,
`/api/sehat`, `/api/skor`. Uji bertahap host sama seperti game_web:
`/?tahap=0` clearColor, `1`–`2` satu sprite, `3` instancing sprite,
`4` tekstur atlas, `5` penuh klik/seret/cubit/profiler (bawaan);
galat tampil di div `#galat`, hasil di div `#uji` dan
`window.__ujiBertahap`. Browser hidup belum teruji di integrasi ini.
