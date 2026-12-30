# game_web — game Cherry di web + backend situs (fase 2, bagian C)

Pemakai menulis Vue saja. `utama.vu` dikompilasi compiler native
`cherry-fase0/b-wasm-situs/wasm-situs.vu` menjadi `hasil-web/utama.wasm`
+ host `hasil-web/index.html` (HTML/JS hanya hasil generate, bukan
sumber; `index.html` tidak disimpan di pohon karena Perify paket
menolak `.html` mentah — hasilkan dulu dengan perintah di bawah,
`utama.wasm` hasil generate disimpan). Blok `profiler::dasar` di
`utama.vu` menyalakan overlay profiler di atas adegan. `server.vu` adalah backend native modul `situs` yang
melayani kedua berkas itu dari cache memori + API.

Sintaks biasa Vue di `utama.vu`:

```vu
halaman::dasar {
    judul = "Game Kubus Cherry - Vue-Lang"
    renderer = gpu::otomatis
    kualitas = kualitas::otomatis
    resolusi = resolusi::dinamis
}
adegan::dasar {
    lebar = 720
    tinggi = 405
    @klik = tembak
    kamera::bebas { jarak = 6 }
    kubus::kaca { ukuran = 2  warna = "#a78bfa"  jumlah = 5000  kolom = 100 }
}
```

- `renderer`: `gpu::otomatis` (rantai WebGPU → WebGL2 → CPU),
  `gpu::webgpu`, `gpu::webgl2`, atau `gpu::mati` (CPU saja). Kode
  renderer yang tidak diminta tidak diterbitkan ke host.
- `kualitas`: `kualitas::otomatis` (tier dari perangkat: inti CPU,
  memori perangkat, DPR, pointer kasar/layar kecil, ada WebGPU) atau
  `rendah|sedang|tinggi|ultra`. Tier mengatur DPR maks, skala
  resolusi awal/min/maks, fps maks, sampel CPU, jumlah kubus digambar
  maks (2000/5000/12000/20000, kolom efektif menyesuaikan), pecahan
  update, dan antialias WebGL2.
- `resolusi`: `resolusi::dinamis` (skala backing canvas naik/turun
  0,1 tiap ≥1,5 dtk mengikuti EMA delta rAF dan kerja bingkai) atau
  `resolusi::tetap`.

Klik adegan/tombol menambah skor, level naik tiap 10. Tombol
"Unduh potret render" dari host (atau `window.__cherryPotret()`)
mengunduh PNG canvas; `window.__profilSitus.ringkas()` memberi
renderer aktual, tier, skala, resolusi render, dan p50/p95 CPU.

## Hasilkan + jalankan

```sh
# dari akar repo: hasilkan wasm + host (Perify situs ikut)
bin/br-x86_64 jalankan cherry-fase0/b-wasm-situs/wasm-situs.vu \
  contoh/game_web/utama.vu \
  contoh/game_web/hasil-web/utama.wasm \
  contoh/game_web/hasil-web/index.html

# backend: bangun (Perify profil ketat) lalu jalankan dari folder ini
cd contoh/game_web
../../bin/br-x86_64 bangun
./hasil/app 18091 100
# atau tanpa bangun: ../../bin/br-x86_64 jalankan server.vu 18091 100
```

Buka `http://127.0.0.1:18091/`. Rute: `/` dan `/index.html`
(no-cache + ETag), `/utama.wasm` (`application/wasm`, immutable
1 hari + ETag, `If-None-Match` → 304 tanpa badan), `/api/sehat`,
`/api/skor`. Argumen server: `<port> <maks_layani> <folder_hasil>`.

## Fase 3 uji bertahap browser host

Lihat `LAPORAN-FASE3-BROWSER.md`. Ringkas: bangkitkan
`hasil-web/{utama.wasm,index.html}` (salinan segar hanya punya
wasm basi, itu akar server kosong), jalankan
`br jalankan periksa-web.vu hasil-web` (kosong/rusak gagal
berisik), sajikan `server.vu`, lalu buka `/?tahap=0` sampai
`/?tahap=5` (clearColor, segitiga, kubus, instancing,
tekstur/model, klik-seret-cubit-profiler). Galat tampil di
layar lewat div `#galat`, hasil uji di div `#uji` dan
`window.__ujiBertahap`.
