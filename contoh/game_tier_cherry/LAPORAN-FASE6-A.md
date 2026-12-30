# Cherry fase 6 jalur A — paritas backend + paket Inggris (2026-12-31)

Salinan kerja `vue-lang-cherry-fase6-a/` dari fase 5. Sumber
tetap Vue native `.vu` semua, tepat 1 `install.sh`, Perify
wajib, on-demand per tahap, jalur resmi full Indo. Detail
matriks dan kamus: `docs/FASE6-PARITAS-INGGRIS.md`.
Belum push, belum Zip.

## Paritas WebGPU/WebGL2/CPU

- Matriks fitur tahap 0–8 × 3 backend diterbitkan host di
  `window.__paritasFase6.matriks`, status jujur per sel
  (asli / satu-pass shader / pendekatan / fallback berlabel).
- Fallback tidak lagi diam-diam: semua kegagalan
  WebGPU/WebGL2 (adapter, konteks, shader, device/context
  hilang, mode diminta gagal, jalur ECS2D/fisika/tulang CPU)
  dicatat `catatFallback` dan tampil di lapisan, profiler,
  `profil.ringkas()`, `window.__labelFallback()` sebagai
  `diminta X aktual Y fallback jalur: alasan`.
- Klik/seret/cubit sama: satu `transformInteraksi()` dipakai
  WebGPU (uniform `geser`+`skala` baru), WebGL2
  (`uGeser`/`uSkala`), dan CPU (geser+skala rumus sama).
  Sebelumnya WebGPU abaikan geser/zoom, WebGL2 abaikan zoom,
  CPU abaikan geserY/zoom/skala animasi.
- Profiler sama: `profil.klik/seret/cubit` selalu ada, masuk
  ringkasan dan baris interaksi overlay di tiga backend.

## Paket bahasa Inggris satu compiler

- `arsitek-vu/kamus-inggris.vu`: kamus kata kunci/API Inggris
  ke kanonis Indonesia sebelum parser/AST compiler yang sama.
  Satu berkas satu bahasa lewat penanda baris pertama
  `// vue-lang en` / `// vue-lang id`; tanpa penanda Indonesia
  resmi dan perilaku lama tidak berubah. Campuran ditolak
  Perify bahasa, keluaran tidak ditulis. Tabrakan dengan 29
  kata kunci Indonesia: 0.
- `alat/terjemah-inggris.vu`: `ast` dan `terjemah` native Vue.
- Generator WASM situs/Cherry menerima berkas Inggris langsung
  dengan normalisasi yang sama.
- Contoh `contoh/inggris/` utama + Cherry tahap 8 beserta
  padanan Indonesianya.
- `br build` alias `br bangun` di sumber `arsitek-vu/br-cli.vu`,
  gerbang `berries.vue` dan Perify sama, bantuan resmi tidak
  berubah. Biner `bin/` belum dibangun ulang fase ini.

## Bukti lokal (tanpa browser live)

- [x] `uji/tes_cherry_fase6_paritas_inggris.vu`: 10/10 lulus
  (tabrakan 0, AST Inggris sama Indonesia, campuran dua arah
  ditolak, berkas lama tanpa penanda tidak berubah,
  `file::write` tidak nabrak `text::set`).
- [x] AST Cherry Inggris vs padanan: sama persis, 291 token.
  AST utama Inggris vs padanan: sama persis, 101 token.
- [x] WASM Cherry Inggris vs padanan: sama byte-per-byte,
  4105 byte, sha256
  `74e4c7d26af7ee75ab297b3d70eeedec0ab44ca9534a69aa4e2ec101fb285110`.
  HTML sama kecuali nama berkas wasm. Keluaran native contoh
  utama Inggris terjemahan sama padanan (`Hello, world!` + `3`).
- [x] Berkas campuran Inggris+`kalau` ke generator WASM:
  ditolak exit 1, keluaran tidak ditulis.
- [x] Regresi Indo resmi `game_tier_cherry`: generate lulus,
  wasm 5099 byte, host 80607 byte (sebelum paritas 77432,
  +3175 byte matriks/label), `periksa-web.vu` 40/40 lulus
  (naik dari 35 dengan 5 cek paritas).
- [x] Harness Node DOM/GPU palsu (alat eksternal `/tmp`,
  bukan sumber): 37 cek lulus — WebGPU/WebGL2-fallback/CPU
  tahap 8 (aktual benar, matriks 9, klik/seret/cubit hidup,
  uniform geser/skala WebGPU dan WebGL2 terkirim sama dengan
  `transformInteraksi`, profiler ringkas paritas, lapisan
  paritas, fallback berlabel alasan, tanpa galat layar) +
  CPU tahap 0–8 semua jalan.
- [x] Alias `build`: sumber CLI digabung dan dikompilasi
  compiler ELF x86_64 lokal, `build` dan `bangun` di direktori
  tanpa `berries.vue` sama-sama ditolak exit 1 pesan sama,
  `versi` jalan. Biner terkirim belum diganti.
- [x] Perify bersih berkas baru/diubah utama; tepat 1
  `install.sh`, tidak ada sumber `.py/.js/.html` baru.
- [ ] BELUM: browser/HP asli (WebGPU compute + uniform baru,
  WebGL2, sentuh nyata, performa), ARM64/Termux asli, biner
  `br` hasil bangun ulang dengan alias `build`, kamus Inggris
  di luar API contoh. Buka `?tahap=0` sampai `?tahap=8` di HP
  dan laporkan div `#uji`/`#lapisan`/`#galat` bila ada.
