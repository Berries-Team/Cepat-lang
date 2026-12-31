# Cherry Fase 9 — Instancing GPU Penuh, Multiplayer WebSocket, JSON/PNG Lebih Cepat

Tanggal: 31 Desember 2026. Status: terintegrasi, **bukan paket rilis**
(versi tetap 3.3.0). Target tiap fase: 5 hal baru menarik, lebih cepat,
lebih HD, lebih keren, lebih mantap — dibuktikan benchmark A/B sesi sama
dan uji perangkat, bukan klaim. ARM64 lengkap: sumber yang sama untuk
kedua arsitektur, pola rawan ARM64 dihindari (konkatenasi disimpan ke
variabel dulu), biner ARM64+x86_64 masuk Zip uji.

## 5 hal baru

1. **Instancing GPU penuh** — kubus 24 simpul terindeks (36 indeks).
   WebGPU `drawIndexedIndirect` (fallback `drawIndexed` berlabel),
   WebGL2 `drawElementsInstanced`. Buffer instance dialokasi sekali
   kapasitas penuh, plafon gambar GPU per tier 10rb/30rb/60rb/**100rb**
   (sebelumnya maks 20rb), upload hanya rentang kotor, argumen indirect
   hanya ditulis ulang bila jumlah berubah. Satu draw call untuk 100
   ribu kubus. CPU tetap sampel tier berlabel.
2. **Post-chain HD nyata** — adegan ke target `rgba16float` (WebGPU) /
   FBO float (WebGL2, `rgba8` berlabel bila ekstensi tidak ada).
   Rantai TAA ping-pong → bloom terang+blur 2 arah → komposit
   AO/SSR ruang-layar + HDR ACES. Toggle efek benar-benar mematikan
   pass-nya; semua mati = post idle total (on-demand). Setup gagal =
   fallback langsung berlabel, tidak mengklaim post jalan.
3. **Partikel GPU** — WebGPU compute (kapasitas 50rb, dispatch
   `ceil(N/64)`, quad instanced 1 draw, blend aditif); WebGL2
   vertex-shader analitik 1 draw `POINTS` berlabel jujur. Jumlah
   adaptif tier 2rb/8rb/20rb/50rb, separuh bila bingkai berat,
   tombol PARTIKEL di lapisan.
4. **Multiplayer WebSocket browser** — `stdlib/situs/websocket.vu`
   (baru, on-demand): upgrade RFC6455 ketat (SHA1+base64, Origin
   same-origin, 400 fail-closed), parser frame stream (terpotong/
   menempel antar-baca, mask klien wajib, fragmentasi/RSV ditolak).
   `mp_server_paket` di `stdlib/cherry/multiplayer.vu`: dispatch
   gabung/input/ping/ack/keluar, identitas terikat koneksi (spoof
   ditolak), anti-cheat fase 7 utuh. Contoh
   `contoh/multiplayer_ws_cherry/` server native 16 slot, tick 20 Hz,
   snapshot delta frame biner, curang berulang tutup 1008.
5. **JSON/PNG lebih cepat + diagnostik GPU HP** — tape JSON 32→16 byte
   kemas, penulis batas subpohon; PNG inflate segment-aware tanpa
   salin gabungan IDAT 2,5 MB. Diagnostik GPU kini memberi langkah
   konkret per alasan (https/localhost, flags WebGPU, akselerasi
   perangkat keras, `chrome://gpu`) tampil di status/lapisan.

## Benchmark A/B sesi sama vs fase 8 (x86_64, median)

| uji | fase8 | fase9 | rasio |
|---|---:|---:|---:|
| json_parse µs | 23.186 | 18.222 | **1,27×** |
| json_parse_tulis µs | 31.461 | 26.587 | **1,18×** |
| json_tulis µs | 8.186 | 8.074 | 1,01× |
| png_decode µs | 71.338 | 68.365 | **1,04×** |
| WS delta byte/tick 16 klien | JSON 19.563 | **1.569** | **12,46× lebih kecil** |
| kubus GPU per draw | maks 20rb | **100rb** | 5× plafon |
| post pass semua efek | 0 (satu-pass) | 5 pass nyata | toggle → 0 |

Detail: `benchmark/Cherry-Fase9-Benchmark-Laporan.md` + `.csv`.
**Gerbang 5× gambar/JSON belum lulus** (parse 1,42× Node, PNG decode
0,75× PIL) — tidak diklaim. Lantai fisik: arena mmap segar page-fault;
pool arena butuh global/runtime, pekerjaan fase berikutnya.

## Bukti uji

- Host: generate ulang `game_tier_cherry` + Lab Anggur Web,
  `periksa-web` PERIKSA_WEB_LULUS dua-duanya, `node --check` lulus,
  regresi generate 8 contoh lain lulus. Harness GPU palsu 23/23:
  `drawIndexedIndirect` 1× args `[36,100000,0,0,0]`, dispatch
  partikel 782, post 5→2→0 pass sesuai toggle, WebGL2 instanced
  100rb. Chrome headless asli + server native tahap 8: `#galat`
  kosong, nol console error, diagnostik tampil (backend CPU fallback
  di VM ini — GPU asli belum teruji, perlu HP Gagahs).
- Multiplayer: `br bangun` contoh Perify ketat lolos; uji paket
  27/27; soket nyata 2 klien WS 24/24 (handshake 101, snapshot
  delta, spoof ditolak, teleport 3× tutup 1008); regresi fase 7 ok.
- JSON/PNG: regresi kebenaran gagal 0 semua, keluaran identik.

## Batas jujur

- GPU HP/Termux ARM64 asli belum teruji fase 9; compile shader
  WGSL/GLSL baru belum terbukti di GPU nyata.
- Klien browser multiplayer belum jalur biner WS: impor host
  `ws_sambung/ws_kirim_biner`/keyboard belum ada di WASM, jembatan
  HTTP dipakai sementara. Server satu utas, maks 16 klien, belum WSS.
- AO/SSR pendekatan ruang-layar dari warna, bukan SSAO/ray-march.
- `br bangun` akar pohon masih ditolak Perify karena
  `contoh/game_tier_cherry/hasil-web/index.html` mentah (sama di
  fase 8, bukan regresi fase 9); `br bangun` contoh lolos.
