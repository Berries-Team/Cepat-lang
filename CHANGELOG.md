# Changelog Vue-Lang

Format longgar mengikuti Keep a Changelog. Entri hanya untuk yang terbukti/
terintegrasi; target ditulis sebagai target.

## [Belum rilis] — Fase 13: Berries + Perify + target macOS

- Berries jauh lebih cepat di proyek besar: Perify batch
  (satu proses per 128 berkas, dulu per modul), tabel hash
  memo/graf, sidik graf dipakai ulang. Cache-hit 1000 modul
  A/B sesi sama 1782,4 -> 308,4 ms = 5,78x, `br jalankan`
  1000 modul 6,47x; dingin 3,74x dan inkremental 4,20x
  dicatat jujur di bawah 5x. TOCTOU memo-hit ditutup
  (sidik ulang sebelum putusan memo dipakai).
- Target macOS rasa sama: `backend "macho"` +
  `arsitektur "ganda"` di `berries.vue` membangun Mach-O
  ARM64 + x86_64 lewat subset compiler
  `arsitek-vu/macho-alat.vu`, Perify yang sama sebelum
  bangun, validasi Mach-O keluaran, cache per-sasaran
  (`elf64-<host>`/`macho-arm64`/`macho-x86_64` tidak
  tercampur). Di luar subset ditolak fail-closed.
  Contoh `contoh/macos-halo`, workflow `macos-fase13.yml`.
  Runtime macOS penuh dan `br` di Mac belum ada.
- Perify mengenali escape kepemilikan ke field bentuk
  `gadai ubah` (timpa tanpa bebas tetap ditolak), sehingga
  tabel hash Berries lolos Perify di x86_64 + Termux ARM64.
- Hijau sandbox x86_64 + Termux ARM64 asli via MCP
  (macho ganda bangun di HP 0,433 dtk, cache-hit 0,039 dtk)
  + Mac asli GitHub Actions macos-latest run 53028790005
  (codesign valid, br-halo/br-fib native ARM64 benar,
  Intel lewat Rosetta).
- Laporan: `benchmark/Fase13-Benchmark-Laporan.md`.

## [Belum rilis] — Fase 12: bahasa inti + fondasi Mach-O macOS

- Compiler x86_64: trap indeks/bagi nol/ukuran larik/kosong
  jadi stub bersama rel32, kompaksi prolog dan geser posisi
  call/relokasi di tempat. Kompilasi 600 fungsi A/B sesi sama
  14,98x pra-fase 12 (median), ELF 434.432 -> 262.212 byte;
  800 fungsi yang dulu segfault kini selesai. Self-host
  fixed-point, cek batas dan pesan galat tidak dilonggarkan.
- Stdlib `matriks`: kernel i32 vektor i32x4 (SSE/NEON) +
  jalur angka umum, fail-closed termasuk alias C=A/C=B.
  n=128 vektor 3,26x jalur angka sandbox, 2,60x Termux.
- Fondasi macOS: `arsitek-vu/macho.vu` full .vu menulis
  Mach-O ARM64 + x86_64 bertanda tangan ad-hoc buatan
  sendiri. GitHub Actions macos-latest hijau: codesign
  valid, native ARM64 halo + fib 6765, angka dasar fib20
  3,204 ms/run, Intel jalan lewat Rosetta (bukan benchmark
  native). Runtime macOS penuh belum ada.
- Laporan: `benchmark/Fase12-Benchmark-Laporan.md`.

## [Belum rilis] — Pematangan bahasa pra-fase 12: Berries, Perify, compiler, stdlib

- Berries: `br jalankan` memeriksa Perify seluruh graf
  modul, diagnostik graf modul dibedakan (kedalaman lewat
  64, masukan absolut, berkas modul hilang) dengan saran
  Indonesia, semua kode `VUE###` compiler diteruskan,
  kunci cache `vue-cache-3.1-a2` mengikat mode grafis dan
  sidik compiler/Perify fail-closed, sapuan kuadratik
  diganti linear, dan `br bangun` akar dari pohon bersih
  membangkitkan `hasil/libvue_*.so` dari sumber Vue
  (terbukti rc 0 skor 100/100 di salinan pohon sandbox;
  fase 11 gagal di titik itu).
- Perify: jalur dan rekursi audit dibatasi fail-closed
  tanpa melewati subpohon diam-diam, urut dan gabung audit
  tidak kuadratik, keselarasan 16 KB dinilai dari segmen
  `PT_LOAD`, dan satu-satunya berkas mentah sah adalah
  `hasil-web/index.html` berdampingan `utama.wasm` sah.
  Audit mandiri akar 0,171 detik rc 0 skor 100 lawan fase
  11 0,283 detik rc 1 (1,65x, hasil tidak setara). Batas:
  Perify graf `br jalankan` masih menolak harness stdlib
  JSON, PNG, dan audio, belum dibereskan.
- Compiler x86_64 dan ARM64: perbandingan teks, literal
  19–20 digit ARM64, dan grup kurung aritmetika sebelum
  perbandingan diperbaiki (regresi
  `uji/compiler/tes_mateng_slice_b.vu` hijau); kali 3/5/9
  satu instruksi geser, penolkan alokasi `rep stosq`,
  arena `MAP_NORESERVE`. fib35 1,004x fase 11, paritas.
- Stdlib: WAV 1,935x, batch GLB 1,115x, fluida 1,048x
  fase 11 pada A/B final sesi sama; PNG palet/tRNS/
  sub-byte dibuka persis PIL, websocket memvalidasi UTF-8
  dan kode tutup, i64 minimum ditulis persis. JSON/PNG/
  resize 0,906x–1,012x fase 11.
- Gerbang jujur: belum ada area fokus 5x lawan fase 11,
  gerbang 5x gambar/JSON lawan Node/PIL belum lulus
  (terbaik JSON tulis pool 4,31x Node, PNG buka pool 1,31x
  PIL), paritas belum penuh, Termux ARM64 asli via MCP
  belum diuji pada sesi final. Belum push, belum naik
  fase 12, versi tetap 3.3.0.
- Sesi lanjutan: intrinsic bulk `teks::dari_mem(ptr, panjang)`
  di compiler x86_64 dan ARM64, fail-closed batas panjang dan
  ptr, nama Inggris `text::from_mem`; encode WAV Cherry ke
  buffer mem lalu satu konversi bulk, median 556 lawan 14566
  mikrodetik fase 11 pada A/B sesi sama pin CPU (26,2x),
  keluaran identik 192.044 byte cek 80904548, regresi
  `uji/compiler/tes_teks_dari_mem_bulk.vu` dan `AUD11_LULUS`
  hijau, self-host fixed-point kedua arsitektur dengan ARM64
  lewat emulasi sandbox bukan perangkat asli. Area WAV kini
  melewati 5x, gerbang keseluruhan tetap belum lulus. Detail:
  `docs/MATENG-BAHASA.md`,
  `benchmark/Mateng-Benchmark-Laporan.md`,
  `benchmark/Mateng-Benchmark-Final.csv`.

## [Belum rilis] — Cherry fase 11: rekursi, JSON/PNG, SPH GPU, audio, GLB

- Compiler prolog ramping kedua arsitektur (x86_64 kompaksi byte
  mati prolog, ARM64 pasangan callee tak terpakai + muat canary
  ringkas, canary tetap diperiksa fail-closed); fib/rekursi
  1,121x terhadap fase 10.
- JSON kunci pendek SWAR sebaris 1,070x dan bug penulis anggota
  24–31 byte beres; PNG tabel Huffman 10 bit + inflate pola
  jarak di bawah 8 sebesar 1,059x. Gerbang 5x gambar/JSON belum
  lulus, tidak diklaim.
- Fluida browser WebGPU naik jadi SPH tetangga hash-grid
  (kepala sel atomik, kerapatan poly6, tekanan spiky,
  viskositas tetangga, sublangkah CFL, adaptif sampai 100rb);
  fallback WebGL2/CPU berlabel bukan SPH. WGSL belum terbukti
  di GPU asli/HP, FPS HP belum terukur.
- Audio Cherry: native `stdlib/cherry/audio.vu` sintesis
  deterministik titik tetap (osilator, ADSR, mixer, pan, gain,
  nada Hz/MIDI, WAV PCM16 tulis/baca, Perify fail-closed;
  bukan pemutar perangkat) + blok browser `audio::dasar
  { aktif, volume, gelombang }`, `audio::bunyi`,
  `audio::keadaan` WebAudio synth on-demand. Kamus Inggris:
  `waveform`, `audio tone/state`.
- GLB instance+PBR native (`stdlib/cherry/impor_model.vu`):
  transform node + `EXT_mesh_gpu_instancing`, bahan PBR
  terikat objek material, batch terkemas CHIB kepala 48 byte
  rekaman 64 byte per instance siap unggah host; fetch browser
  tetap urusan host `situs`.
- Batas jujur: segfault arena teks besar teramati x86_64
  (teks biner besar berulang satu proses, kira-kira 64 encode
  WAV 176 KB) — batas runtime teks umum, encode/kemas
  seperlunya; fase 11 teruji Termux ARM64 asli via MCP sesudah perbaikan compiler ARM64 kurung/atom/literal u64, versi
  tetap 3.3.0. Detail: `docs/FASE11-SPH-AUDIO-GLB.md`.

## [Belum rilis] — Cherry fase 10: fluida, WS biner, frame graph, pool, game

- Fluida lengkap: native SPH hash grid deterministik
  (`stdlib/cherry/fluida.vu`), blok `fluida::dasar` WebGPU compute
  medan tekanan/vertex WebGL2/CPU berlabel, toggle FLUIDA, ikut
  rantai post. Detail: `docs/FASE10-FLUIDA-WS-GAME.md`.
- Klien browser WebSocket biner (`situs::ws_*` sama asal, antre frame
  berbingkai) + keyboard `@tombol` WASD/panah/spasi; paket multiplayer
  dibangun di `.vu`, server otoritatif fase 9 tidak berubah protokol.
- Frame graph terpadu instancing/partikel/fluida/post dengan anggaran
  adaptif EMA dan diagnostik `gpu fase10:` di lapisan.
- Pool arena JSON/PNG eksplisit (`jc_pool_*`, `gc_pool_*`) fail-closed;
  median A/B fase 9 parse 1,13x, parse+tulis 1,22x, tulis 1,54x,
  PNG decode 1,16x; gerbang 5x belum lulus, tidak diklaim.
- Contoh `contoh/game_lengkap_cherry/` game lengkap + server native.
- Perbaikan hang ARM64: `arsitek-vu/br-cache.vu` sapuan linear
  (sebelumnya pindai ulang per baris + gabung per baris, kuadratik,
  `br bangun` terlihat nyangkut); perilaku fail-closed sama.
- Final teruji Termux ARM64 asli via MCP 3x berturut
  `UJI_FASE10_LULUS` (fluida cek 1678083858, periksa web, `br bangun`
  Perify ketat, server sehat + wasm magic); fluida 20rb median
  23.174 µs/langkah ARM64, 20.588 µs x86_64. Biner kedua arsitektur
  dibangun ulang, SHA-256 di `docs/FASE10-FLUIDA-WS-GAME.md`, dibawa
  Zip terpisah (bukan commit teks). GPU/browser HP asli dan gerbang
  5x gambar/JSON belum teruji/lulus, tidak diklaim.

## [Belum rilis] — Cherry fase 9: instancing GPU, WebSocket, JSON/PNG

- Instancing GPU penuh 100 ribu kubus 1 draw (`drawIndexedIndirect`/
  `drawElementsInstanced`), post-chain HD nyata TAA/bloom/AO/SSR/HDR
  on-demand, partikel GPU compute/vertex 50rb, diagnostik GPU HP
  berlangkah konkret. Detail: `docs/FASE9-GPU-WS-JSON.md`.
- Multiplayer WebSocket browser: `stdlib/situs/websocket.vu` RFC6455
  ketat + `mp_server_paket`, contoh `contoh/multiplayer_ws_cherry/`;
  byte delta 12,46x lebih kecil dari JSON. Klien browser biner WS
  menunggu impor host baru, jembatan HTTP sementara.
- JSON tape 16 byte kemas (parse 1,27x fase 8), PNG inflate tanpa
  salin IDAT (decode 1,04x); gerbang 5x belum lulus, tidak diklaim.
- Belum teruji GPU HP/Termux ARM64 asli.

## [Belum rilis] — Cherry fase 8: GPU tidak terkunci CPU + ARM64 teks

- Akar renderer CPU di HP ketemu: balapan async probe WebGPU mengunci
  kanvas ke `2d`. Host kini menahan gambar selama probe, probe GPU
  berjenjang di kanvas sekali pakai, kanvas terkunci diganti segar,
  diagnostik GPU tampil di layar, HD tier naik (piksel 4,84× profil
  sama). Detail: `docs/FASE8-GPU-ARM64.md`.
- Compiler ARM64 teks lengkap (`arsitek-vu/elf-arm64.vu`): konkatenasi
  di argumen `teks::`, field teks, kurung teks, logika sebagai argumen,
  `c += b` teks; regresi `uji/compiler/tes_teks_ekspresi_fase8.vu`.
  Biner `vue-elf64-arm64`/`vue-elf64-x86_64` dibangun ulang self-host
  fixed-point, SHA-256 dicatat di `bin/*.source.sha256` (biner masuk
  Zip uji, bukan commit teks).
- Benchmark A/B vs fase 7: batch/JSON/gambar paritas; menang di GPU
  dan HD. Belum teruji GPU HP/Termux ARM64 asli.

## [3.3.0] — Cherry Engine fase 0–7: mesin game web

Rilis Cherry Engine, mesin game 2D/3D Vue-Lang untuk **game di web**
(WASM + WebGPU utama/WebGL2/CPU browser + backend native Vue di atas
modul `jaringan`), sintaks biasa Vue full Indo (`masukan <cherry>`,
`adegan::dasar`, `kamera::bebas`, `@klik =`, `cherry::mulai()`),
canvas semua mirip Three.js versi Vue, bebas custom, Smart On-Demand
Execution (API tersedia ≠ aktif ≠ jalan tiap frame) dan Perify di
semua jalur. Tiap fase melewati gerbang benchmark: fase tidak ditutup
sebelum lebih cepat dari fase sebelumnya (host x86_64).

- **Fase 0** — fondasi Cherry + modul `situs` (web full Vue, sintaks
  biasa bukan markup lancip); JSON tape arena nol-salin dan gambar
  cepat native (resize SWAR, blur jendela geser, PNG encode/decode).
- **Fase 1–2** — batch instancing besar dan optimasi ulang; compiler
  dibangun ulang dari sumber kedua arsitektur (self-host gen2 = gen3
  identik, ARM64 lewat emulasi host). Batch 100 ribu instance
  0,2022 ms, sekitar 61× Three InstancedMesh CPU update saja
  (benchmark/cherry-fase2).
- **Fase 3–4** — optimasi lanjutan batch/gambar/JSON dan impor model
  GLB/OBJ/STL diperluas (`stdlib/cherry/impor_model.vu`).
- **Fase 5** — tier otomatis kemampuan perangkat, efek on-demand,
  ray tracing adaptif BVH (`cherry::sinar`); batch 100 ribu
  0,09087 ms, sekitar 137× Three CPU.
- **Fase 6** — paritas backend WebGPU/WebGL2/CPU, paket bahasa
  Inggris satu compiler, uji browser langsung Chrome headless
  tahap 0–8 nol console error (backend tampil CPU fallback);
  batch 100 ribu 0,03130 ms, sekitar 396× Three CPU.
- **Fase 7** — multiplayer otoritatif: snapshot delta dan anti-cheat;
  16 pemain 9,6× lebih cepat dan 9,8× lebih kecil dari JSON fase 6;
  batch 100 ribu 0,03026 ms, sekitar 410× Three CPU
  (docs/FASE7-MULTIPLAYER.md).
- Lisensi diselaraskan: `COPYRIGHT.md` kini Apache-2.0 mengikuti
  `LICENSE` (klaim GPL-3.0 lama dihapus); catatan merek/logo
  Viana Studio dipertahankan (Apache-2.0 Pasal 6).
- Biner `br` kedua arsitektur dibangun ulang dari
  `arsitek-vu/br-cli.vu` dengan compiler Vue sendiri dan mencetak
  3.3.0; gerbang versi `install.sh` diperbarui ke 3.3.0.
- Batas jujur: gambar/JSON belum semua 5× (resize 512 sudah
  5,38–6,03× PIL, decode masih kalah); WebGPU/WebGL2 hidup di
  browser asli, HP, dan Termux ARM64 asli belum teruji untuk
  Cherry/3.3.0; FBX dan model PBR/fetch browser belum lengkap.

## [3.2.3]

- Renderer Android native nyata menggantikan shell template cokelat:
  satu definisi program `.vu` dirakit ke `libvueapp.so` ARM64 dan
  x86_64 dengan ekspor `ANativeActivity_onCreate`, dependensi
  `libandroid.so`/`liblog.so`, relokasi GOT, section header sinkron.
- NativeActivity lifecycle lengkap, `ANativeWindow_acquire/release`,
  present CPU `lock/unlockAndPost`, event loop `ALooper` untuk
  sentuh, Berry Cair framebuffer (gradasi, kaca pil, rim kiri-atas,
  bayangan, font goresan sendiri), tombol uji dan counter.
- Sumber pengguna `utama.vu` + `app_warna.vu` diurai ketat
  (judul, tombol, warna, counter awal/langkah, sidik sumber) dan
  masuk kedua ABI; ekspresi literal dan komentar/string aman.
- Backend aktif jujur CPU; tidak ada klaim GLES/Vulkan di APK.
- Manifest `configChanges`, `has_code`/`extract_native_libs` dari
  `app.conf`, UTF-8 ke UTF-16 surrogate, angka ketat; ZIP extra
  field alignment Android `0xd935`; Perify semantik `.so` di pipeline.
- Template VDK memakai renderer dinamis yang sama, warna Berry Cair
  gelap, tanpa syarat basi `vue16.vu`; template stub `vue-so.vu` dihapus.
- Batas jujur: belum terverifikasi di perangkat fisik/Termux ARM64
  asli; fungsi konfigurasi pengguna yang terhubung, bukan seluruh
  `fu()` umum diterjemahkan menjadi shared library Android.

## [3.2.2]

- Perbaikan compiler ARM64: argumen `teks::dari_byte(...)` ekspresi
  penuh (mis. `vhi * 16 + vlo`) kini terurai utuh pada jalur ekspresi.
  Bentuk itu dulu salah kompilasi sehingga `br bangun` apk segfault
  sesudah kunci debug lokal dibuat, saat sidik jari sertifikat dihitung.

## [3.2.1]

- Kunci debug APK native full Vue tanpa openssl eksternal (RSA-2048 Montgomery + Miller-Rabin, sertifikat X.509 self-signed SHA256withRSA).

## [3.2.0] — Berry Cair: UI kaca cair bawaan

- Mesin material Berry Cair `.vu`: token jernih/biasa/tebal/pekat x
  terang/gelap, SDF, tangkap+blur latar resolusi turun, saturasi,
  tint adaptif kontras, pembiasan tepi, rim specular kiri-atas,
  bayangan, radius konsentris (docs/TOKEN-BERRY-CAIR.md).
- Renderer CPU asli `stdlib/berry/cair.vu` menggambar piksel
  (390x844, sekitar 120 ms/frame gambar-ulang-total x86_64);
  pembangkit shader Vulkan 450/GLES 3.0 dari string `.vu`
  (`cair_shader.vu`) + probe jalur Vulkan->GLES->CPU
  (`cair_jalur.vu`); berkas `.frag` dihapus dari paket.
- Sintaks deklaratif full Indo `tema = berry::cair`, properti
  kaca_cair/buram/tembus/pantulan/bias/sudut/bayangan/tepi_cahaya,
  26 komponen bawaan, event @lepasfokus/@pintasan/@tombolbawah/
  @tombolatas (nama lama diperingatkan, mode ketat menolak).
- Contoh musik/chat/panel kontrol/kesehatan/deretan tab di
  contoh/berry_cair/, Kitab Berry Cair di docs/.
- Berries bebas ala Cargo+CMake lebih canggih: `berries.vue` otak
  proyek, format bebas `#target` banyak target + graf bergantung,
  `#ketergantungan`, `#perintah` kustom `.vu`, tanpa modul/blueprint
  tetap eksekusi, tidak dibatasi jenis. `jenis "apk"` kini
  `br bangun` dari direktori pengguna menghasilkan APK bertanda
  tangan (terbukti VueSmokeTest), kunci debug lokal otomatis.
  Lihat docs/BERRIES-BEBAS.md.

## [3.1.4] — Gerbang berries.vue dan perbaikan allocator ARM64

- `br bangun` hanya sah di direktori proyek yang punya
  `berries.vue` reguler tidak kosong (bukan symlink/direktori);
  tanpa itu ditolak seketika sebelum kerja berat, tidak membangun
  sembarang, dan tidak pindah ke payload toolchain di share.
  Mode `--bebas` dihapus dari Berries dan Perify.
- `br jalankan halo.vu` menjalankan satu berkas langsung tanpa
  `berries.vue` dan tanpa `br bangun` dulu (Perify tetap aktif).
- Akar toolchain terpisah dari akar proyek: `br` di `$PREFIX/bin`
  menemukan payload `$PREFIX/share/vue-lang` dan memakai biner
  Perify/compiler/alat absolut dari sana; cwd pengguna tidak pindah.
- Allocator ARM64: cabang `b.ne` pemindaian cache `mem::alok`
  kini ke slot cache berikutnya (+19 instruksi), bukan +26 ke
  tengah jalur mmap yang membuat mmap menerima sampah register
  (segfault / `br versi` kosong di Termux ARM64 asli).
- Installer dan postinst `.deb` membuat contoh proyek
  `~/halo-vue` di home (tidak menimpa yang lama), bukan mengarahkan
  bangun di share. Paket `vuelang_3.1.4_aarch64.deb` +
  `Vue-Lang-Termux-3.1.4.zip`.

## [3.1.3] — Perbaikan alias teks ARM64

- Konkatenasi teks ARM64: bila panjang terekspos buffer beda dari
  operand kiri (view hasil `teks::potong`), wajib alokasi baru.
  Cabang lama melompat ke selesai tanpa menyalin operand kanan,
  lalu append berikutnya menimpa view bersama sehingga jalur
  sumber installer `.../bin` berubah menjadi `.../ber` di Termux.
- `larik::ubah` dan `larik_byte::ubah` ARM64 sebagai ekspresi
  assignment kini benar-benar menyimpan nilai; sebelumnya
  `urut_baris` installer menduplikasi baris pertama.
- Paket `.deb` lokal `vuelang_3.1.3_aarch64.deb` dan satu
  `install.sh` sederhana khusus installer atas izin Gagahs;
  inti bahasa dan alat tetap `.vu` full Indo tanpa Python.

## [3.1.2] — Perbaikan jalur sumber Termux

- Normalisasi jalur tidak lagi membuang segmen berulang yang sah.
  Jalur home Termux `/data/data/com.termux/files/home/...` sebelumnya
  berubah menjadi `/data/com.termux/...`, sehingga installer yang
  dipanggil dari home gagal menemukan sumber paket.
- Perbaikan yang sama diterapkan ke semua alat native yang
  menduplikasi pembantu jalur. Pesan galat menampilkan jalur lengkap.
- Installer tetap tanpa `/tmp`, shell, dan Python; folder paket
  tetap di home dan `storage` tidak disentuh.

## [3.1.1] — Perbaikan installer Termux

- Environment dibaca langsung dari proses, tanpa shell dan tanpa
  berkas sementara; tidak ada fallback `/tmp`.
- Direktori sementara memakai `TMPDIR` yang terbukti dapat ditulis,
  selain itu `$HOME/.cache/vue-lang/sementara`, lalu folder
  `sementara` paket di home.
- Installer menemukan sumber dari lokasi executable, sehingga jalan
  dari home maupun folder paket; `bin/br` dan launcher terpasang
  adalah biner native Berries 3.1.1 berwarna.

## [3.1.0] — FULL VUE FULL INDO

Integrasi Bagian A–H dalam satu paket. Paket inti berisi **0 sumber**
`.sh/.py/.c/.cpp/.h/.js/.ts/.html/.css/.hex/.pyc` dan 0 wrapper bahasa
lain; ekstensi VSCode dan emulator ARM64 host (`armrun.py`) berada di
luar paket inti. Folder/manifest/referensi `seed` dihapus; bootstrap
hanya sumber `.vu` + biner native compiler per arsitektur. Perify
bernama **v4** konsisten (`arsitek-vu/perify-v4.vu`,
`bin/perify-v4-<arch>`).

- **Berries native (A)**: `br` berwarna + pipeline/cache/diagnostik
  `.vu` native, kontrak audit Perify + runner uji + registry
  fail-closed. Subperintah alat: `format`, `lsp`, `registry`, `pkg`,
  `silang`, `kunci-apk`, `tanda-apk`, `pasang`.
- **Perify audit + runner (B)**: audit `.vu` native, runner uji dan
  benchmark `.vu`, fixture `.vfx`; suite `.sh`/`.py` dan fixture
  `.hex`/`.pyc` dihapus.
- **Tools + installer (C)**: formatter/LSP/registry/pkg/silang/
  kunci/tanda/pasang `.vu` + biner kedua arsitektur; ekstensi
  VSCode keluar dari paket inti, LSP native tetap jalan di editor
  mana pun. Installer `pasang` native dari home Termux, tanpa
  `install.sh`/Python.
- **Compiler program besar (D)**: patch lompatan in-place, tabel
  hash fungsi 65536 slot, variabel bentuk dari panggilan/alias,
  `balik kurir` x86_64, escape teks terverifikasi kedua arsitektur.
- **Rantai cabang (E)**: `tidak kalau`/`lain` sejati kedua backend,
  yatim ditolak `VUE012`; `arus::baca_byte()` untuk framing LSP.
- **Token bersama + Perify v4 (F)**: satu tabel kata kunci kanonis
  (kini 29 kata termasuk `lain`/`henti`/`lanjut`/`bukan`), resolver
  `masukan "..."` nyata di backend/transpiler/IR, Perify menolak
  sumber bahasa lain dan referensi awal lama, optimasi panggilan
  rekursif fib x86_64, `benchmark/bench.c`/`bench.py` dihapus
  (pembanding C digenerate runtime oleh `benchmark/ukur.vu`).
- **Diagnostik + atomik (G)**: `VUE013` pernyataan tak dikenal,
  `VUE014` `untuk`, `VUE015` nama tak dikenal, `VUE016` argumen
  tak sah — posisi + saran Indonesia, tanpa ELF/crash;
  `berkas::hapus`/`berkas::ganti_nama`, keluaran compiler atomik
  `.tmp` + ganti nama, invalidasi target sebelum bangun,
  perbaikan `render_queue` fail-closed.
- **Kata kunci (H)**: `henti`/`lanjut`/`bukan` bekerja kedua
  backend; `pilih` ditolak `VUE013`, `untuk` `VUE014`; variabel
  lama `lanjut`/`pilih` tetap sah; alias API Indonesia
  `bit::dan/atau/xatau/bukan`, `kripto::sandi_heksa` resmi.
- Perbandingan/`dan`/`atau` sebagai nilai di penugasan, `balik`,
  dan argumen kedua arsitektur; sisa tak sah tetap `VUE016`.
- Self-host fixed-point gen2 = gen3 kedua arsitektur (ARM64 lewat
  emulasi host; verifikasi Termux ARM64 asli menunggu perangkat).
- Bukti integrasi: audit `SUMMARY 43 2 1 0 0 100 0`; regresi
  D/E/G/H kedua arsitektur; korpus F 6/6 sama; runner `semua`
  **549 lolos / 0 gagal / 2 lewati** (lewati = emulasi ARM64 host
  tidak diatur) dan `br bangun` penuh hijau tanpa `python3` di
  PATH (54 berkas, 249 kasus VDK + 53 inti, offline, skor 100/100).
- Perbaikan sisa integrasi: `vg_cek_siap_gambar` kini per backend
  (CPU wajib framebuffer persis, GLES wajib state EGL, lain
  ditolak) dengan `vg_cek_siap_cpu` khusus jalur tulis CPU;
  inisialisasi `vdk_layout_run` tidak lagi menimpa mode
  fill/wrap/persen eksplisit menjadi fixed; runner `br-pkg`
  memakai nama kunci hasil `gen-keys`
  (`ed25519-priv.pem`/`ed25519-pub.pem`); ekspektasi uji VDK
  diselaraskan (jenis touch 5, titik piksel, hitungan dispatch dan
  listener) setelah compiler memperbaiki
  perbandingan/`dan` sebagai nilai yang dulu memotong ekspresi.
  Installer `pasang` kini mengenali pemakaian resmi
  `./bin/pasang-<arch>` dari akar paket (sumber bawaan adalah
  induk `bin/`, bukan `bin/` itu sendiri).
- Batas jujur: pralintas VUE015 dilewati bila tabel fungsi
  >4096 byte (panggilan asing tetap gagal di fixup tanpa posisi
  VUE015); frame lokal ARM64 4080 byte; `dan`/`atau` ARM64
  mengevaluasi kedua sisi.

## [3.0.0] — paket 3.0

Cakupan Bagian A/B/C/D terintegrasi dalam satu paket: Bagian A terintegrasi,
Bagian B terintegrasi, Bagian C terintegrasi.
Status final dicatat di laporan 3.0.

Bagian D (dokumentasi, sudah dikerjakan di cabang D):
- Spesifikasi bahasa jujur (`docs/SPESIFIKASI-BAHASA.md`), Learn berurutan
  (`docs/LEARN.md`), Docs fungsi/tools/sintaks/pemakaian (`docs/DOCS.md`).
- Contoh proyek `contoh/halo-3.0/` terbukti `br bangun`+`br jalankan`.
- Benchmark publik reproduksibel `benchmark/publik.py` + metadata lingkungan.
- `CONTRIBUTING.md`, `SECURITY.md`, `ROADMAP.md`, changelog ini.

## [2.2.0] — baseline

- `br bangun` terverifikasi di Termux ARM64 asli: 76 berkas, 267 kasus VDK +
  52 inti, offline, skor Perify 100/100. Tema kuning Berries persisten.
- ELF: static PIE (ET_DYN), W^X terpisah, GNU_RELRO, NX stack, stack canary
  acak, CET x86_64, BTI/PAC ARM64.
- TLS 1.3 autentikasi server X.509/CertificateVerify cakupan terbatas
  (trust anchor eksplisit; belum trust store bawaan/CRL/OCSP) —
  `TLS-X509-2.2.0.md`.
- Handler `mem::`/`sys::`/`bit::`/`kripto::`/jaringan/sistem menerima
  argumen ekspresi penuh; aliasing konkatenasi teks diperbaiki.
- Catatan escape literal teks pada masa itu belum terverifikasi ulang;
  ditutup di 3.1 (lihat entri 3.1.0).

## [2.1.6] / [2.1.5] / [2.1.4]

- 2.1.6: allocator cache blok terbatas (0 GC), benchmark alloc ±119× lebih
  cepat dari 2.1.5 pada pengukuran x86_64 yang sama; 2.1.6.1 memperbaiki
  mode berkas blueprint (tidak executable; Perify menolak yang executable).
- 2.1.4: `br bangun` terverifikasi Termux ARM64 (71 berkas, 235 VDK + 48
  inti, offline, Perify 100/100). 2.1.5 disampaikan sebagai Zip; verifikasi
  x86_64 native + ARM64 emulasi, belum terkonfirmasi di Termux ARM64 asli.
