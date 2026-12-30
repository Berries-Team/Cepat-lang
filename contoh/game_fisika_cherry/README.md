# Game Fisika Tulang Cherry Fase 4

Contoh web Cherry dengan sintaks biasa Vue full Indo:

- `fisika::dasar` rigid body bola dan kotak AABB, gravitasi,
  pantul, tabrak hash ruang, tidur, dan guncang.
- `tulang::dasar` animasi tulang keyframe interpolasi linear
  dan skinning verteks di WASM.
- `model::dasar` deklarasi anggaran model GLB yang diperiksa
  Perify; parser GLB/OBJ/STL native ada di
  `stdlib/cherry/impor_model.vu`.

Klik adegan atau tombol Guncang memanggil `fisika::guncang()`,
lalu membaca `fisika::tabrak()` dan `tulang::waktu()`.

## Bangkitkan web

Dari akar repo:

```sh
./bin/br-x86_64 jalankan cherry-fase0/b-wasm-situs/wasm-situs.vu \
  contoh/game_fisika_cherry/utama.vu \
  contoh/game_fisika_cherry/hasil-web/utama.wasm \
  contoh/game_fisika_cherry/hasil-web/index.html
```

## Jalankan backend native

Dari folder contoh ini:

```sh
../../bin/br-x86_64 jalankan server.vu 18092 100
```

Lalu buka `http://127.0.0.1:18092/`. API contoh:
`/api/sehat` dan `/api/skor`.

Catatan batas uji: contoh ini teruji generate, validasi WASM,
eksekusi ekspor WASM di Node, dan server lokal x86_64.
Browser hidup dan Termux/Android asli belum teruji untuk
fase 4B.
