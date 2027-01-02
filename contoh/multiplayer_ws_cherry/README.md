# multiplayer_ws_cherry — multiplayer WebSocket Cherry fase 9

Server native Vue (`server.vu`, `masukan <situs>` jalur berkas +
`<cherry>` multiplayer) menerima upgrade WebSocket RFC 6455,
menjalankan ruangan/tick 20 Hz/snapshot delta biner fase 7 di atas
frame biner, anti-cheat server otoritatif tetap. Klien browser
(`utama.vu`, sintaks biasa Vue `masukan <situs> <cherry>`) jalan
dengan impor host yang sudah ada lewat jembatan HTTP.

## Jalankan

```sh
# dari akar repo: bangkitkan klien browser (wasm + host hasil generate)
bin/br-x86_64 jalankan cherry-fase0/b-wasm-situs/wasm-situs.vu \
  contoh/multiplayer_ws_cherry/utama.vu \
  contoh/multiplayer_ws_cherry/hasil-web/utama.wasm \
  contoh/multiplayer_ws_cherry/hasil-web/index.html

# server: port, batas detik jalan, folder hasil-web (opsional)
cd contoh/multiplayer_ws_cherry
../../bin/br-x86_64 bangun          # Perify profil ketat
../../bin/br-x86_64 jalankan server.vu 18093 120 hasil-web
```

Buka `http://127.0.0.1:18093/`. Argumen server: `<port> <detik>
<folder_hasil_web>`.

## Rute dan protokol

- `GET /ws` upgrade WebSocket: handshake ketat (GET, Host tunggal,
  token Upgrade/Connection utuh, versi 13, kunci base64 16 byte,
  SHA1+base64 `Sec-WebSocket-Accept`), Origin same-origin secara
  bawaan (tanpa Origin diterima untuk klien non-browser; Origin
  yang hadir wajib sama persis dengan izin).
  Subprotokol/ekstensi tidak dinegosiasikan; frame klien wajib mask,
  fragmentasi data dirakit (frame kontrol wajib FIN 1), RSV
  ditolak, payload maks
  64 KiB, frame terpotong antar-baca dan frame menempel dalam satu
  baca ditangani parser stream `situs_ws_bingkai_total`.
- Frame biner = satu paket multiplayer fase 7 (kepala 16 byte,
  varint LEB128 zigzag, checksum): gabung (1), input (2), ping (5),
  ack (7), keluar (8), lobi (10) dari klien; sambutan (11), mulai
  (12), snapshot penuh (3)/delta (4) per pengamat tiap tick, pong
  (6), tolak (9) dari server. Identitas pemain terikat koneksi:
  input mengaku pemain/ruangan lain ditolak `-8` + pelanggaran;
  teleport `-4`, arah liar `-3`, seq replay `-2`, banjir `-5`;
  3 pelanggaran = dikeluarkan + frame tutup 1008. Paket rusak
  (checksum/magic) = tutup 1002, buffer raksasa = 1009.
- Frame teks = perintah manusia: `ping` → `pong`, `keadaan` →
  snapshot JSON. Ping WebSocket dibalas pong; server ping tiap
  2 detik, pong jadi detak jantung (timeout pemain 5 detik).
- Jembatan HTTP untuk klien browser saat ini: `GET /api/sehat`,
  `GET /api/keadaan` (snapshot JSON), `GET /api/gerak?arah=
  kanan|kiri|atas|bawah|tembak` (satu pemain bersama `browser`;
  `bot-demo` diam ditambah hanya bila ruangan baru 1 pemain supaya
  pertandingan bisa mulai, dan timeout sendiri). `/` dan
  `/utama.wasm` dilayani dari folder hasil-web bila diberikan.

## Klien browser dan kebutuhan impor host baru

`utama.vu` terkompilasi wasm-situs (Perify situs bersih) dengan
impor host yang sudah ada saja: prediksi lokal tombol arah,
interpolasi render, `situs::ambil` ke jembatan HTTP. Impor host
terbit saat ini tidak punya WebSocket, keyboard, atau timer masuk
ke WASM, jadi klien browser belum bisa memakai jalur biner WS.
Kebutuhan persis untuk jalur pemilik `wasm-situs.vu` (tidak
disentuh di fase ini):

1. `situs::ws_sambung(url, nama_penangan)` — buka WebSocket
   `binaryType=arraybuffer`, tanpa subprotokol.
2. Penangan terima biner masuk ke WASM: callback ekspor dengan
   byte payload (mis. `ws_terima(ptr, pj)` di memori WASM atau
   impor `ws_ambil_byte(i)`), supaya `mp_klien_terapkan` cermin
   fase 7 bisa jalan di browser.
3. `situs::ws_kirim_biner(...)` dari buffer WASM untuk paket
   gabung/input/ack/ping.
4. Kejadian papan ketik (`@tombol_turun/@tombol_naik`) dan detak
   bingkai masuk WASM untuk prediksi+interpolasi per frame
   (sekarang interpolasi hanya melangkah saat tombol segarkan).

Sampai impor itu ada, prediksi+interpolasi penuh tersedia di
klien cermin native `mp_klien_*` (stdlib/cherry/multiplayer.vu).

## Uji dan benchmark

```sh
../../bin/br-x86_64 jalankan uji_paket.vu   # parser frame + dispatch murni
../../bin/br-x86_64 jalankan bench_ws.vu    # tick+delta vs JSON
```

Uji soket nyata (alat Node di luar paket, klien WS mentah):
2 klien handshake+gabung+mulai, snapshot penuh lalu delta,
ping/pong WS dan teks, frame terpotong dan menempel, spoof
identitas ditolak, teleport 3x ditolak lalu tutup 1008, klien
lain tetap menerima snapshot, jembatan HTTP gerak. Hasil dan
angka benchmark dicatat di laporan fase 9.

Batas jujur: server satu utas sekuensial (baca kepala koneksi baru
dibatasi putaran/tunggu pendek, klien lambat bisa menunda tick
sesingkat itu), maks 16 klien WS per proses, satu ruangan contoh,
belum teruji di HP/Termux ARM64 asli dan browser asli (utama baru
terbukti terkompilasi + disajikan HTTP), WSS/TLS belum ada.
