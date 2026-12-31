# Game Lengkap Cherry — fase 10

Contoh game lengkap Cherry: fluida ungu, kubus instancing 100rb,
partikel, post-chain HD, frame graph anggaran adaptif, keyboard
WASD/panah/spasi, tombol sentuh, HUD skor/nyawa/level, jeda/mulai
ulang, dan multiplayer WebSocket biner asli ke server native Vue.

## Bangkitkan web

Dari akar pohon Vue-Lang:

    bin/br-x86_64 jalankan cherry-fase0/b-wasm-situs/wasm-situs.vu \
      contoh/game_lengkap_cherry/utama.vu \
      contoh/game_lengkap_cherry/hasil-web/utama.wasm \
      contoh/game_lengkap_cherry/hasil-web/index.html

Periksa hasil:

    bin/br-x86_64 jalankan contoh/game_lengkap_cherry/periksa-web.vu \
      contoh/game_lengkap_cherry/hasil-web

## Jalankan server + game

Dari folder ini:

    ../../bin/br-x86_64 jalankan server.vu 18094 300 hasil-web

Buka `http://127.0.0.1:18094/`. Server menyajikan halaman + wasm dan
menerima WebSocket biner di `/ws` asal yang sama. Bot anggur diam
satu pemain supaya ruangan langsung mulai saat klien pertama gabung.

Bangun server lewat Berries (Perify ketat, arsitektur ganda):

    ../../bin/br-x86_64 bangun

## Main

- WASD/panah: gerak (prediksi lokal + input biner ke server).
- Spasi/F/klik adegan: tembak, skor naik, fluida berguncang.
- P/Escape: jeda. R: mulai ulang. Enter: segarkan server (ping).
- Tombol sentuh tersedia untuk HP. Gerakkan penunjuk di adegan
  untuk mengaduk fluida.
- Lapisan bawah menampilkan diagnostik `gpu fase9:` dan
  `gpu fase10:` (fluida, frame graph, anggaran, WebSocket) apa
  adanya termasuk fallback CPU berlabel bila GPU tidak hidup.

## Batas

Fluida WebGPU medan tekanan + viskositas + aduk penunjuk (SPH
tetangga penuh ada di native `stdlib/cherry/fluida.vu`). GPU HP/
Termux ARM64 asli belum teruji untuk contoh ini.
