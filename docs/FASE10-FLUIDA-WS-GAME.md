# Cherry fase 10 — fluida, klien WebSocket biner, frame graph, pool, game lengkap

Status: **final fase 10, teruji Termux ARM64 asli** (2026-12-31),
versi tetap 3.3.0 (belum rilis versi baru). Teks fase 10 + perbaikan
hang ARM64 di-push ke `main` sesudah gerbang di bawah lulus semua;
biner tidak masuk commit teks, SHA-256-nya dicatat di bawah dan
binernya dibawa Zip terpisah.

Pengguna meminta "flurida ada dan semua nya ada ya biar makin keren";
ditafsirkan **fluida lengkap** plus semua kandidat fase 10. Lima hal:

## 1. Fluida lengkap

- Native `stdlib/cherry/fluida.vu`: SPH titik tetap milli, hash grid
  sel sebesar jari (9 sel tetangga), tekanan koefisien tumpang kuadrat
  tanpa akar, viskositas, gravitasi, dinding pantul teredam,
  deterministik benih sama, Perify fail-closed, on-demand (tidak ada
  kerja latar). API `flu_buat/atur/tambah/isi_awal/guncang/langkah/
  posisi/stat/cek_jumlah/bebas`, kapasitas 1–200.000.
- Browser blok `fluida::dasar { aktif, jumlah, kekentalan, warna }`
  di dalam `adegan::dasar`, wajib `cherry::mulai`. Jumlah
  100–100.000, kekentalan 0–1000, warna `#rrggbb`; kombinasi dengan
  ecs/fisika/tulang/sinar adaptif/render3d ditolak Perify karena
  jalur gambarnya terpisah dan belum terintegrasi.
- WebGPU: compute medan tekanan + viskositas + aduk penunjuk, quad
  instanced 1 draw, dispatch `ceil(N/64)`, kapasitas 50rb, jumlah
  adaptif tier (2rb/8rb/20rb/50rb) × anggaran frame graph. Ini
  **bukan** SPH tetangga penuh di GPU; SPH tetangga penuh ada di
  native. Label di lapisan menyebutnya apa adanya.
- WebGL2: vertex-shader analitik gelombang + aduk penunjuk, titik,
  berlabel bukan transform-feedback.
- CPU: sampel 2D maks 2000 berlabel bukan GPU.
- Toggle tombol FLUIDA di lapisan, `fluida::guncang()` dan
  `fluida::jumlah()` dari Vue, penunjuk mengaduk, klik mengguncang.
- Fluida digambar ke target post bila post-chain aktif, langsung ke
  kanvas bila tidak.

## 2. Klien browser WebSocket biner + keyboard

API situs browser baru (semua terimplementasi + teruji, bukan pajangan):

- `situs::ws_sambung("ws", "label_ws")` — URL relatif sama asal saja,
  Perify menolak alamat luar; `binaryType=arraybuffer`.
- `situs::ws_antre(byte)`, `situs::ws_kirim()`, `situs::ws_tutup()`.
  Antre kirim maks 64 KiB, ter-flush otomatis saat soket terbuka.
- `situs::ws_keadaan()` 0 menyambung, 1 tersambung, 2 tertutup.
- `situs::ws_terima_panjang()`, `situs::ws_terima_byte(i)`,
  `situs::ws_terima_buang()` — antre frame masuk maks 64, overflow
  dibuang dan dihitung berlabel di lapisan `gpu fase10:`.
- Handler `@tombol = penangan` menerima kode angka: WASD/panah
  1 atas 2 bawah 3 kiri 4 kanan, spasi 5, enter 6, escape 7, F 8,
  P 9, R 10; lepas tombol kode + 100. Ekspor WASM `tangani_tombol`,
  impor host `daftar_tombol`. Input di dalam kolom teks diabaikan.
- Kamus Inggris: `fluid/viscosity/@key`, `site ws_connect/ws_queue/
  ws_send/ws_close/ws_state/ws_recv_len/ws_recv_byte/ws_recv_drop`,
  `fluid shake/count`.

Paket multiplayer dibangun byte demi byte di `.vu` pemakai (kepala
16 byte, varint zigzag, checksum) sesuai protokol
`stdlib/cherry/multiplayer.vu`; host JS tidak menduplikasi protokol.

## 3. Frame graph GPU terpadu + diagnostik

Instancing + partikel + fluida + post dalam satu frame graph
on-demand. Anggaran adaptif dari EMA waktu bingkai: penuh (≤20 ms),
sedang faktor 0,75 (>20 ms), berat faktor 0,5 (>26 ms) untuk jumlah
partikel dan fluida; naik lagi saat ringan. Lapisan `gpu fase10:`
menampilkan jalur fluida, jumlah/kapasitas, draw, dispatch, pass
frame graph, anggaran + alasan, keadaan WS byte terima/kirim/buang.
Diagnostik GPU fase 8/9 dipertahankan.

## 4. JSON/PNG pool arena

Pool eksplisit per modul, tanpa global, on-demand:

- JSON `jc_pool_buat/bebas/stat`, `jc_urai_mem_pool`,
  `jc_urai_teks_pool`, `jc_bebas_pool`, `jc_tulis_mem_pool`,
  `jc_tulis_bebas_pool`.
- PNG `gc_pool_buat/bebas/stat`, `gc_png_buka_pool`, `gc_png_bebas_pool`.
- Satu pool satu dokumen/gambar hidup; pool sedang dipakai ditolak
  fail-closed. Dokumen/gambar pool wajib bebas lewat API pool; jalur
  bebas biasa ditolak, dan sebaliknya.

## 5. Contoh game lengkap

`contoh/game_lengkap_cherry/`: `utama.vu` (adegan kubus 100rb tier +
efek + sinar dasar + fluida 20rb + profiler, HUD skor/nyawa/level/
posisi/fluida, keyboard + tombol sentuh, jeda/mulai ulang, tembak
mengguncang fluida, WS biner gabung/input/ping/ack/snapshot),
`server.vu` (server native fase 9 + bot anggur supaya ruangan mulai
saat klien pertama masuk, port bawaan 18094), `berries.vue`,
`periksa-web.vu`, `hasil-web/` hasil generate, `README.md`.

## Bukti uji (2026-12-31, x86_64)

- `uji/tes_cherry_fluida_fase10.vu` FLU10_LULUS; cek deterministik
  1678083858 sama di x86_64 dan ARM64 emulasi Unicorn.
- `uji/tes_pool_json_png_fase10.vu` POOL10_LULUS.
- Generate game lengkap Perify bersih, wasm 10.011 B, html 144.085 B;
  regresi generate `game_tier_cherry` + `multiplayer_ws_cherry` lulus.
- `periksa-web` PERIKSA_WEB_LULUS (50 cek termasuk fluida/WS/keyboard).
- `node --check` host JS lulus; WASM di Node: paket gabung 27 byte
  checksum cocok, `tangani_tombol` menghasilkan paket input.
- Server native: `GET /` 200 html, `GET /utama.wasm` 200
  `application/wasm`, `br bangun` contoh Perify ketat lulus.
- WS nyata Node ke server: sambutan jenis 11, mulai 12, snapshot
  penuh 3 + delta 4, pong 6, input diterima tanpa tolak, checksum
  semua cocok.
- Chrome headless asli + server native lewat intercept CDP (pola
  fase 6): `#galat` kosong, nol console error aplikasi, keyboard
  KeyD/Space/KeyW jalan (posisi 10300, skor 1), fluida CPU berlabel
  1000/50000, frame graph anggaran berat faktor 0,5 saat EMA
  107,6 ms, tombol FLUIDA tampil. Backend tampil CPU fallback di VM
  ini; WebSocket browser terblokir kebijakan jaringan lokal Chrome
  VM (`ERR_BLOCKED_BY_LOCAL_NETWORK_ACCESS_CHECKS`), bukan galat
  kode — jalur WS dibuktikan lewat Node ke server yang sama.
- Harness GPU palsu: fluida WebGPU dispatch 313 = ceil(20000/64),
  draw quad 6×20000 ke target post `rgba16float`, 3 buffer, 3 pipa.
  Harness, bukan GPU nyata.
- ARM64 emulasi: `tes_cherry_fluida_fase10` ELF aarch64 65.913 B,
  FLU10_LULUS di Unicorn, cek sama persis x86_64.
- **Termux ARM64 asli (HP Gagahs, via MCP, 2026-12-31): 3x
  `uji-termux` berturut lulus semua** (`UJI_FASE10_LULUS`, kode 0),
  sesudah perbaikan hang di bawah. Tiap run: `br versi` 3.3.0 arm64,
  FLU10_LULUS cek 1678083858, PERIKSA_WEB_LULUS, benchmark fluida
  pasangan 250418, `br bangun` game lengkap Perify ketat lulus
  (app 396.917 B), server `GET /api/sehat` hidup, `GET /` 200,
  `GET /utama.wasm` 200 `application/wasm` magic `0061736d`.
  Fluida 20rb: 23.097 / 23.382 / 23.174 µs per langkah,
  **median 23.174 µs**; taksiran naif median 1.030.200 µs
  (44,5x, taksiran skala kuadrat, bukan ukur naif penuh 20rb).
  Log: `uji/mcp-fase10/hasil-uji-fase10-termux-{1,2,3}.log`.
- x86_64 sesi final: fluida 21.022 / 20.588 / 20.567 µs,
  median 20.588 µs (ARM64 HP 1,13x dari median x86_64 ini);
  FLU10_LULUS dan POOL10_LULUS diulang lulus.

## Perbaikan hang ARM64 (gerbang final)

`br bangun` terlihat nyangkut di ARM64 karena `arsitek-vu/br-cache.vu`
memindai ulang berkas dari awal untuk tiap baris (`sis_baris_ke`) dan
menggabung teks per baris — dua-duanya kuadratik pada gabungan modul
besar. Diperbaiki jadi satu sapuan linear + salin segmen utuh antar
baris `masukan`; urutan kunjungan, pembuangan duplikat, dan penolakan
fail-closed sama persis. Sesudahnya `br bangun` contoh lulus Perify
ketat di Termux asli 3x berturut tanpa hang/crash/server nyangkut.
Biner dibangun ulang kedua arsitektur, SHA-256:

- `bin/br-arm64` 747.755 B
  `55e2838039704addac616552c071b1c4d36aeb1536b27bca0cd7972e8e47c6bb`
- `bin/br-x86_64` 258.154 B
  `8af5815b0399d6a04e405174bf493a23700cd81d5e1d70746ae67c384f4ac0d3`
- `bin/vue-elf64-arm64` 532.107 B
  `bf23e8100e8d777ec6508dfe28e66b489acb270cf8cab5e03b41381bf3ccfc80`
- `bin/vue-elf64-x86_64` 322.771 B
  `6213ef16fc7128f65c885d28a357335e54891cc45dc51d07eeb04075e7267616`

Zip kecil uji Termux (21 berkas, tanpa compiler):
`Cherry-Fase10-Uji-Termux-Kecil.zip` 432.615 B, SHA-256
`2fe80d81195acc1097c3dc5f81d973b45f6df48ea14a7553c20534036e84d04d`.
Biner di atas dibawa Zip terpisah `Cherry-Fase10-Biner-Kecil.zip`
1.862.437 B, SHA-256
`088ee50d4570ad97a007cdb8f76d8531e8a6dc4001da7702bd7b6f87b4c33482`
(SHA256SUMS di dalamnya untuk verifikasi per biner).

## Batas jujur

- Runtime/native Termux ARM64 asli **sudah** teruji di atas; yang
  belum: GPU/browser HP asli. Shader WGSL/GLSL fluida belum terbukti
  di GPU nyata, baru harness + CPU fallback browser; FPS HP belum
  terukur. Klaim GPU/FPS menunggu dibuka di browser HP.
- Fluida browser WebGPU medan tekanan, bukan SPH tetangga; native
  SPH tetangga penuh.
- Gerbang 5× gambar/JSON belum lulus; pool memberi 1,13–1,54×
  median A/B sesi ini (lihat laporan benchmark).
- AO/SSR tetap pendekatan ruang layar fase 9.
- `br bangun` akar pohon tetap ditolak Perify karena
  `contoh/game_tier_cherry/hasil-web/index.html` mentah (sama fase 8/9).
