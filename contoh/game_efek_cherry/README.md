# game_efek_cherry — Cherry fase 5A tier otomatis + efek lanjutan

Pemakai menulis Vue saja, sintaks biasa full Indo. Blok efek baru di
dalam `adegan::dasar`, semua opsional dan on-demand: tanpa bloknya
host dan WASM efek itu tidak diterbitkan sama sekali (terbukti host
`game3d_cherry` fase 4 tidak mengandung kode post efek dan WASM-nya
tidak mengekspor fungsi efek).

```vu
halaman::dasar {
    renderer = gpu::otomatis
    kualitas = kualitas::otomatis
    resolusi = resolusi::dinamis
}
adegan::dasar {
    lebar = 720
    tinggi = 405
    kamera::bebas { jarak = 60 }
    kubus::kaca { ukuran = 2 warna = "#a78bfa" jumlah = 100000 kolom = 250 }
    material::pbr { kasar = 350 logam = 100 warna = "#a78bfa" lingkungan = 80 }
    lingkungan::ibl { aktif = benar kuat = 1000 langit = "#7dd3fc" tanah = "#3b2f2f" }
    hdr::dasar { aktif = benar paparan = 1100 }
    taa::dasar { aktif = benar alfa = 100 }
    bloom::dasar { aktif = benar ambang = 800 kuat = 600 radius = 6 }
    ao::dasar { aktif = benar radius = 1500 kuat = 900 sampel = 12 }
    ssr::dasar { aktif = benar langkah = 24 kuat = 800 jarak = 60000 }
}
```

## Tier otomatis

Preset `lemah` / `menengah` / `kuat` / `ultra` (alias lama
`kualitas::rendah/sedang/tinggi/ultra` tetap diterima, nama baru
`kualitas::lemah/menengah/kuat/ultra`). Tier awal dari skor
kemampuan host: renderer WebGPU/WebGL2/CPU, SIMD WASM, memori
perangkat (`deviceMemory`, nol bila host tidak memberi), DPR, inti
CPU, pointer kasar, layar terkecil. Plafon renderer: CPU maksimal
menengah, WebGL2 maksimal kuat, ultra wajib WebGPU.

Sesudah jalan, frame p50/p95/p99 dari ring 256 bingkai menggerakkan
dua hysteresis: resolusi dinamis dulu (turun 5% sesudah 3 jendela
berat, naik 2,5% sesudah 10 jendela ringan), tier kemudian (turun
sesudah 3 jendela p95 > 115% target atau p99 > 160%, naik sesudah
8 jendela p95 < 70% dan p99 < 95%, jeda 120 bingkai). Termal dan
renderer yang turun di tengah jalan memangkas tier seketika.
Statistik di `window.__tier` dan `profil.kemampuan`. Rumus yang sama
di native `stdlib/cherry/tier_otomatis.vu`.

Preset membatasi DPR, skala resolusi, FPS, maks gambar, ukuran
bayangan, dan masker efek: lemah hanya HDR, menengah + IBL + bloom,
kuat + TAA + AO, ultra semua termasuk SSR.

## Efek lanjutan

- `lingkungan::ibl`: iradiansi difus gradien langit/tanah + spekular
  split-sum pendekatan (BRDF dari kasar dan ndotv) di shader utama
  WGSL/GLSL dan CPU. `kuat` milli 0..4000, warna `#rrggbb`.
- `hdr::dasar`: adegan dirender linear ke target `rgba16float`
  (WebGPU) / `RGBA16F` bila `EXT_color_buffer_float` ada (WebGL2,
  selain itu `rgba8` dan dicatat `__efek.hdrTarget`), komposit
  tonemap ACES + gamma sRGB. `paparan` milli 100..8000. Tanpa blok
  HDR tetapi ada efek lain, komposit Reinhard seperti fase 4.
- `taa::dasar`: jitter proyeksi Halton 8 bingkai (uniform WGSL/GLSL),
  target riwayat ping-pong, clamp kotak tetangga 3x3, campur `alfa`
  milli 10..500. Wajib GPU.
- `bloom::dasar`: lolos terang lutut lunak + blur gaussian 9 tap
  dua arah di target setengah resolusi. `ambang`/`kuat` milli,
  `radius` piksel 1..64 (dipangkas preset tier).
- `ao::dasar`: SSAO dari tekstur kedalaman, kernel 16 arah,
  `sampel` 4..32 dipangkas preset (kuat 12, ultra 16), `radius`
  milli satuan dunia, `kuat` milli. Wajib GPU dan tier kuat ke atas.
- `ssr::dasar`: ray march ruang layar dari kedalaman + normal
  turunan kedalaman, `langkah` 4..64 dipangkas preset (ultra 24),
  pudar tepi/kasar/jarak. WebGPU tier ultra, atau WebGL2 tier kuat
  ke atas; selain itu diturunkan.

Efek yang diminta tetapi di luar preset/capability tidak dipalsukan:
pass-nya tidak jalan dan namanya masuk `window.__efek.diturunkan`,
masker efektif di `window.__efek.efektif`, hitungan pass di
`window.__efek.pass`. CPU fallback jujur: IBL + bloom perkiraan +
tonemap per muka dan overlay, TAA/AO/SSR nonaktif di CPU.

Tiap blok aktif juga menerbitkan satu fungsi WASM kernel milli yang
sama dengan native `stdlib/cherry/efek_lanjutan.vu`:
`efek_ibl`, `efek_hdr`, `efek_taa`, `efek_bloom`, `efek_ao`,
`efek_ssr`. Blok yang tidak ditulis tidak ada ekspornya.

Perify menolak nilai di luar rentang di atas, warna bukan `#rrggbb`,
efek tanpa adegan/kubus/`cherry::mulai`, dan efek bersama
`dunia::ecs`.

## Hasilkan + jalankan

```sh
bin/br-x86_64 jalankan cherry-fase0/b-wasm-situs/wasm-situs.vu \
  contoh/game_efek_cherry/utama.vu \
  contoh/game_efek_cherry/hasil-web/utama.wasm \
  contoh/game_efek_cherry/hasil-web/index.html
cd contoh/game_efek_cherry
../../bin/br-x86_64 jalankan periksa-web.vu hasil-web
../../bin/br-x86_64 jalankan server.vu 18093 100
# buka http://127.0.0.1:18093/
```

`index.html` host hasil generate tidak disimpan di pohon (Perify
paket menolak `.html` mentah); `utama.wasm` hasil generate disimpan.
Belum teruji browser/HP asli WebGPU/WebGL2 nyata; bukti lokal di
`benchmark/cherry-fase5a/LAPORAN.md`.
