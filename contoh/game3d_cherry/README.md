# game3d_cherry — Cherry fase 4A PBR + bayangan + saring + LOD

Pemakai menulis Vue saja, sintaks biasa full Indo. Blok baru di dalam
`adegan::dasar`, semua opsional dan on-demand: tanpa blok ini host dan
WASM sama seperti fase 3 (tidak ada kode render3d diterbitkan).

```vu
adegan::dasar {
    lebar = 720
    tinggi = 405
    kamera::bebas { jarak = 60 }
    kubus::kaca { ukuran = 2 warna = "#a78bfa" jumlah = 100000 kolom = 250 }
    material::pbr { kasar = 350 logam = 100 warna = "#a78bfa" lingkungan = 80 }
    cahaya::matahari { arah_x = -500 arah_y = 800 arah_z = 600 kuat = 3000 warna = "#ffffff" }
    bayangan::dasar { aktif = benar ukuran = 1024 bias = 2 radius = 2 jangkauan = 120 selang = 4 }
    saring::frustum { aktif = benar margin = 0 oklusi = benar }
    lod::dasar { aktif = benar dekat = 30 sedang = 70 jauh = 160 }
}
```

- `material::pbr`: `kasar`/`logam`/`lingkungan` milli 0..1000
  (kasar min 40), PBR Cook-Torrance GGX + Schlick, pemetaan nada
  Reinhard. Sama di shader WebGPU (WGSL), WebGL2 (GLSL), CPU (JS
  hasil generate), dan native `stdlib/cherry/render3d.vu`.
- `cahaya::matahari`: arah menuju cahaya milli -1000..1000, `kuat`
  milli 0..8000.
- `bayangan::dasar`: peta kedalaman ortografis `ukuran`
  256/512/1024/2048, PCF radius 0..4, `bias` milli kedalaman,
  `jangkauan` setengah bentang ortografis satuan dunia, `selang`
  bingkai antar pass bayangan. Pass hanya jalan bila aktif, ada
  pelempar (LOD0/1 di dalam jangkauan), dan selang tercapai atau
  bingkai pertama; selain itu peta lama dipakai ulang.
- `saring::frustum`: buang instance di luar bidang pandang kamera
  (tan setengah sudut tegak 0,6) di WASM `cherry3d_saring`, pita
  baris/kolom grid saja yang dikunjungi. `margin` milli bentang.
  `oklusi = benar`: sel kedalaman 64x36, instance LOD1/2 yang
  jauh di belakang yang terdepan di selnya (>6000 milli) dan
  ukuran sudutnya minimal sebesar sel dibuang. Sederhana dan
  konservatif, bukan oklusi piksel persis.
- `lod::dasar`: jarak satuan dunia. LOD0 kubus 12 segitiga,
  LOD1 oktahedron 8, LOD2 papan menghadap kamera 2, lewat `jauh`
  dibuang. Draw instancing terpisah per LOD yang tidak kosong
  saja (maks 3 draw utama + maks 2 draw bayangan).

Perify menolak: kasar/logam/lingkungan di luar milli, warna bukan
`#rrggbb`, arah cahaya nol/di luar milli, kuat di luar 0..8000,
ukuran bayangan bukan pangkat yang diizinkan, bias/radius/
jangkauan/selang/margin di luar batas, oklusi tanpa saring aktif,
LOD tidak naik, render3d tanpa adegan/kubus/`cherry::mulai`, dan
render3d bersama `dunia::ecs` (fase 4A, memori WASM berbagi).

Statistik bingkai di `window.__render3d` (terlihat, lod, pelempar,
buang frustum/oklusi/jauh, segitiga, passBayangan,
passBayanganLewat, draw) dan div `#uji` baris `render3d-pbr`.
Tier perangkat tetap membatasi `jumlahGambar` yang digambar
(ultra 20000); saring WASM sendiri teruji 100000 instance.

## Hasilkan + jalankan

```sh
bin/br-x86_64 jalankan cherry-fase0/b-wasm-situs/wasm-situs.vu \
  contoh/game3d_cherry/utama.vu \
  contoh/game3d_cherry/hasil-web/utama.wasm \
  contoh/game3d_cherry/hasil-web/index.html
cd contoh/game3d_cherry
../../bin/br-x86_64 jalankan periksa-web.vu hasil-web
../../bin/br-x86_64 jalankan server.vu 18092 100
# buka http://127.0.0.1:18092/
```

`index.html` host hasil generate tidak disimpan di pohon (Perify
paket menolak `.html` mentah); `utama.wasm` hasil generate disimpan.
Belum teruji browser/HP asli WebGPU/WebGL2 nyata; bukti lokal di
`benchmark/cherry-fase4a/LAPORAN.md`.
