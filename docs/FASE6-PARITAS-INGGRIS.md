# Cherry fase 6 jalur A — paritas backend + paket bahasa Inggris

Dua pekerjaan, satu compiler, jalur resmi tetap full Indo.
Sumber tetap Vue native `.vu` semua, tepat satu `install.sh`,
Perify wajib di semua jalur, subsistem on-demand per tahap.

## 1. Paritas WebGPU / WebGL2 / CPU (tahap 0–8)

Host hasil generate `cherry-fase0/b-wasm-situs/wasm-situs.vu`
sekarang menerbitkan matriks fitur yang sama di
`window.__paritasFase6.matriks` (9 tahap × 3 backend) dan label
fallback jujur di lapisan bawah, profiler, `profil.ringkas()`,
dan `window.__labelFallback()`.

| Tahap | WebGPU | WebGL2 | CPU |
| --- | --- | --- | --- |
| 0 clearColor | asli clearValue | asli clearColor | pendekatan fillRect warna sama |
| 1 segitiga | asli draw 3 simpul | asli draw 3 simpul | pendekatan path 2D |
| 2 kubus PBR | asli shader GGX | asli shader GGX | pendekatan faktor muka GGX |
| 3 instancing/culling/LOD | asli instanced, terlihat saja | asli instanced, terlihat saja | pendekatan sampel tier, culling/LOD sama |
| 4 tekstur/model/bayangan | pendekatan checker prosedural, bayangan kontak | asli tekstur, bayangan kontak | pendekatan checker overlay, bayangan kontak |
| 5 klik/seret/cubit/fisika/animasi/profiler | sama `transformInteraksi` | sama `transformInteraksi` | sama `transformInteraksi` |
| 6 tier/resolusi dinamis | sama logika, plafon kemampuan awal | sama | sama |
| 7 efek bloom/HDR/AO/TAA/SSR | satu-pass shader | satu-pass shader | pendekatan 2D |
| 8 sinar adaptif | asli compute ray tracing overlay | fallback CPU ray overlay berlabel, raster tetap jalan | asli CPU ray overlay |

Batas jujur yang dilabeli, bukan disembunyikan:

- Bayangan tahap 4 adalah bayangan kontak di semua backend,
  bukan shadow-map.
- Efek tahap 7 GPU adalah satu-pass shader, bukan blur atau
  ray-march multi-pass; CPU pendekatan 2D.
- Tekstur tahap 4 WebGPU checker prosedural, bukan tekstur
  terunggah; WebGL2 tekstur asli.
- Jalur render3d: shader efek belum diterapkan dan sinar
  fallback CPU, keduanya berlabel. Jalur ECS2D/fisika/tulang
  CPU dan berlabel sejak `mulaiRenderer`.
- Setiap kegagalan WebGPU/WebGL2 (adapter, konteks, shader,
  device/context hilang, mode diminta gagal) dicatat
  `catatFallback(jalur, alasan)` dan tampil sebagai
  `diminta X aktual Y fallback jalur: alasan`. Tidak ada lagi
  turun renderer diam-diam.

Perilaku sama yang diperbaiki fase ini:

- Seret/cubit/fisika/animasi memakai satu
  `transformInteraksi()` untuk ketiga backend. Sebelumnya
  WebGPU mengabaikan geser/zoom, WebGL2 mengabaikan zoom,
  CPU mengabaikan geserY/zoom/skala animasi. Sekarang WebGPU
  menerima uniform `geser` + `skala`, WebGL2 `uGeser`/`uSkala`
  dari transform yang sama, CPU menggeser dan menskala dengan
  rumus yang sama.
- Penghitung `profil.klik/seret/cubit` selalu ada sejak awal,
  masuk `profil.ringkas()` dan baris interaksi profiler di
  ketiga backend.

## 2. Paket bahasa Inggris satu compiler

Kamus di `arsitek-vu/kamus-inggris.vu` memetakan kata kunci dan
API Inggris ke bentuk kanonis Indonesia **sebelum** parser/AST
compiler yang sudah ada. Tidak ada compiler kedua, tidak ada
AST kedua: program Inggris dan padanan Indonesianya menghasilkan
buang AST kanonis yang sama dan WASM yang sama byte-per-byte
pada contoh Cherry.

Aturan satu berkas satu bahasa:

- Baris pertama `// vue-lang en` berarti berkas Inggris.
- Baris pertama `// vue-lang id` berarti berkas Indonesia.
- Tanpa penanda berarti Indonesia resmi, perilaku lama tidak
  berubah sama sekali (nama pemakai seperti `text` tetap sah).
- Berkas Inggris yang mencampur kata kunci Indonesia ditolak
  Perify bahasa, keluaran tidak ditulis. Berkas berpenanda `id`
  yang mencampur kata cadangan Inggris juga ditolak.
- Kata cadangan Inggris tidak menabrak 29 kata kunci Indonesia
  (`en_jumlah_tabrakan() == 0`, diuji). `f`, `fu`, `berry`
  memang dipakai bersama.
- Literal teks dan komentar tidak pernah diterjemahkan.

Kata kunci inti: `import struct enum fn main return if else
while and or not true false returns borrow read write move
break continue number text bool void float function`.
`else if` menjadi `tidak kalau`, `else` menjadi `lain`,
`borrow read/write` menjadi `gadai baca/ubah`.

API yang dipetakan antara lain `stream::line/print`,
`text::length/byte_at/from_byte/slice/set/set_number`,
`file::read/write` (tidak nabrak `text::set`),
`site::state_get/state_set/fetch`, `cherry::start`, dan blok
Cherry/situs `page::basic`, `scene::basic`, `camera::free`,
`cube::glass`, `button::round`, `heading::text`, `text::plain`,
`tier::automatic`, `effects::basic`, `ray::basic`,
`profiler::basic`, properti `title content width height
distance size color count columns stage theme refresh active
reflections samples`, acara `@click @drag @pinch @submit`,
nilai `gpu::automatic`, `quality::automatic`,
`resolution::dynamic`, `berry::liquid`.

Alat native Vue:

```sh
br jalankan alat/terjemah-inggris.vu ast docs/FASE6-PARITAS-INGGRIS.md (contoh utama.en)
br jalankan alat/terjemah-inggris.vu terjemah docs/FASE6-PARITAS-INGGRIS.md (contoh utama.en) /tmp/utama.vu
br jalankan /tmp/utama.vu
```

Generator WASM situs/Cherry menerima berkas Inggris langsung
karena normalisasi yang sama dipasang di
`cherry-fase0/b-wasm-situs/wasm-situs.vu` sesudah Perify bahasa:

```sh
br jalankan cherry-fase0/b-wasm-situs/wasm-situs.vu \
  docs/FASE6-PARITAS-INGGRIS.md (contoh cherry.en) hasil-web/utama.wasm hasil-web/index.html
```

Contoh: `docs/FASE6-PARITAS-INGGRIS.md (contoh utama.en)` + `padanan-indo.vu`,
`docs/FASE6-PARITAS-INGGRIS.md (contoh cherry.en)` + `cherry-padanan-indo.vu`.
Uji: `uji/tes_cherry_fase6_paritas_inggris.vu`.

`br build` adalah alias `br bangun` di sumber
`arsitek-vu/br-cli.vu`: gerbang `berries.vue`, Perify, dan
seluruh alur bangun sama persis. Perintah resmi Berries tidak
diganti dan daftar bantuan tidak berubah. Biner `bin/` yang
terkirim belum dibangun ulang fase ini, jadi alias baru hidup
sesudah toolchain dibangun ulang dari sumber; sampai saat itu
`br build` pada biner lama tetap ditolak sebagai perintah tak
dikenal dan jalur resmi `br bangun` yang dipakai.

## Batas jujur

- Browser/HP asli belum teruji fase ini (WebGPU compute dan
  shader efek nyata, sentuh nyata, performa). Bukti lokal:
  harness Node DOM/GPU palsu tiga backend tahap 8 + CPU
  tahap 0–8, generate + periksa-web, AST/WASM Inggris sama
  Indonesia. Angka lengkap di laporan fase 6 jalur A.
- Kamus Inggris mencakup kata kunci inti dan API contoh
  arus/teks/berkas/situs/Cherry di atas, bukan seluruh katalog
  API Vue-Lang. Kata Inggris di luar kamus diperlakukan sebagai
  nama pemakai dan akan ditolak compiler bila tidak dikenal,
  bukan diterjemahkan diam-diam.
- Paket Inggris adalah lapisan kamus di compiler yang sama,
  bukan bahasa resmi kedua: dokumentasi, diagnostik, dan CLI
  resmi tetap Bahasa Indonesia.

## Contoh berkas Inggris (disematkan, audit pohon Perify menolak berkas Inggris lepas)

### README.md
```
# contoh/inggris — paket bahasa Inggris satu compiler (fase 6 jalur A)

Satu berkas satu bahasa. Berkas Inggris diawali penanda
`// vue-lang en`, padanan Indonesianya `// vue-lang id`.
Kamus `arsitek-vu/kamus-inggris.vu` memetakan Inggris ke
kanonis Indonesia sebelum parser/AST compiler yang sama,
jadi AST dan WASM contoh Cherry sama persis dengan padanannya.
Jalur resmi tetap full Indo; tanpa penanda berarti Indonesia.

- `utama.en` + `padanan-indo.vu` — program native Inggris/Indonesia.
- `cherry.en` + `cherry-padanan-indo.vu` — adegan Cherry tahap 8
  klik/seret/cubit/profiler Inggris/Indonesia.

```sh
# dari akar repo
bin/br-x86_64 jalankan alat/terjemah-inggris.vu ast docs/FASE6-PARITAS-INGGRIS.md (contoh utama.en).en
bin/br-x86_64 jalankan alat/terjemah-inggris.vu terjemah docs/FASE6-PARITAS-INGGRIS.md (contoh utama.en).en /tmp/utama.en
bin/br-x86_64 jalankan /tmp/utama.en
bin/br-x86_64 jalankan cherry-fase0/b-wasm-situs/wasm-situs.vu \
  docs/FASE6-PARITAS-INGGRIS.md (contoh cherry.en).en /tmp/utama.wasm /tmp/index.html
bin/br-x86_64 jalankan uji/tes_cherry_fase6_paritas_inggris.vu
```

Detail kamus, matriks paritas, dan batas jujur:
`docs/FASE6-PARITAS-INGGRIS.md`.
```

### cherry-padanan-indo.vu
```
// vue-lang id
// Adegan Cherry Inggris AST sama dengan padanan Indonesia
masukan <situs>
masukan <cherry>
masukan <profiler>
masukan <arus>

f shoot() hasil nol {
    score := situs::keadaan_ambil("score") + 1
    situs::keadaan_atur("score", score)
    teks::ubah_angka("label_score", "Score: ", score)
    arus::baris("shoot")
}

f drag_scene() hasil nol {
    teks::ubah("label_message", "Scene dragged.")
}

f pinch_scene() hasil nol {
    teks::ubah("label_message", "Scene pinched.")
}

halaman::dasar {
    judul = "Cherry English - Vue-Lang"
    renderer = gpu::otomatis
    kualitas = kualitas::otomatis
    resolusi = resolusi::dinamis
    tahap = 8
}

judul_besar::teks {
    isi = "Cherry English"
}

teks::biasa {
    id = "label_score"
    isi = "Score: 0"
}

teks::biasa {
    id = "label_message"
    isi = "Click the cube scene to shoot."
}

adegan::dasar {
    id = "scene_game"
    lebar = 720
    tinggi = 405
    @klik = shoot
    @seret = drag_scene
    @cubit = pinch_scene
    kamera::bebas {
        jarak = 6
    }
    kubus::kaca {
        ukuran = 2
        warna = "#a78bfa"
        jumlah = 2000
        kolom = 50
    }
    tier::otomatis {
        aktif = benar
        target_fps = 60
    }
    efek::dasar {
        bloom = benar
        hdr = benar
        ao = benar
        taa = benar
        ssr = benar
    }
    sinar::dasar {
        aktif = benar
        pantulan = 2
        sampel = 4
    }
}

profiler::dasar {
    aktif = benar
    segar = 15
    target_fps = 60
}

tombol::bulat {
    isi = "Shoot"
    @klik = shoot
}

fu() hasil angka {
    situs::keadaan_atur("score", 0)
    cherry::mulai()
    balik 0
}
```

### cherry.en
```
// vue-lang en
// English Cherry scene same AST as the Indonesian pair
import <site>
import <cherry>
import <profiler>
import <stream>

fn shoot() returns void {
    score := site::state_get("score") + 1
    site::state_set("score", score)
    text::set_number("label_score", "Score: ", score)
    stream::line("shoot")
}

fn drag_scene() returns void {
    text::set("label_message", "Scene dragged.")
}

fn pinch_scene() returns void {
    text::set("label_message", "Scene pinched.")
}

page::basic {
    title = "Cherry English - Vue-Lang"
    renderer = gpu::automatic
    quality = quality::automatic
    resolution = resolution::dynamic
    stage = 8
}

heading::text {
    content = "Cherry English"
}

text::plain {
    id = "label_score"
    content = "Score: 0"
}

text::plain {
    id = "label_message"
    content = "Click the cube scene to shoot."
}

scene::basic {
    id = "scene_game"
    width = 720
    height = 405
    @click = shoot
    @drag = drag_scene
    @pinch = pinch_scene
    camera::free {
        distance = 6
    }
    cube::glass {
        size = 2
        color = "#a78bfa"
        count = 2000
        columns = 50
    }
    tier::automatic {
        active = true
        target_fps = 60
    }
    effects::basic {
        bloom = true
        hdr = true
        ao = true
        taa = true
        ssr = true
    }
    ray::basic {
        active = true
        reflections = 2
        samples = 4
    }
}

profiler::basic {
    active = true
    refresh = 15
    target_fps = 60
}

button::round {
    content = "Shoot"
    @click = shoot
}

main() returns number {
    site::state_set("score", 0)
    cherry::start()
    return 0
}
```

### padanan-indo.vu
```
// vue-lang id
// Contoh paket Inggris satu berkas satu bahasa compiler sama
masukan <arus>

f greet(gadai baca name: teks) hasil teks {
    balik "Hello, " + name + "!"
}

fu() hasil angka {
    ready := benar
    score := 0
    selama (score < 3 dan ready) {
        score = score + 1
    }
    kalau (score >= 3) {
        arus::baris(greet("world"))
    } tidak kalau (score == 2) {
        arus::baris("almost")
    } lain {
        arus::baris("not yet")
    }
    arus::baris(score)
    balik 0
}
```

### utama.en
```
// vue-lang en
// English pack example one file one language same compiler
import <stream>

fn greet(borrow read name: text) returns text {
    return "Hello, " + name + "!"
}

main() returns number {
    ready := true
    score := 0
    while (score < 3 and ready) {
        score = score + 1
    }
    if (score >= 3) {
        stream::line(greet("world"))
    } else if (score == 2) {
        stream::line("almost")
    } else {
        stream::line("not yet")
    }
    stream::line(score)
    return 0
}
```
