# Game Lengkap Cherry — fase 11

Contoh game lengkap Cherry: fluida ungu SPH tetangga hash grid
(WebGPU compute), audio synth WebAudio on-demand, kubus instancing 100rb,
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
- Spasi/F/klik adegan: tembak, skor naik, fluida berguncang, nada synth berbunyi.
- P/Escape: jeda. R: mulai ulang. Enter: segarkan server (ping).
- Tombol sentuh tersedia untuk HP. Gerakkan penunjuk di adegan
  untuk mengaduk fluida.
- Lapisan bawah menampilkan diagnostik `gpu fase9:`, `gpu fase10:`
  (fluida SPH h/sel/sublangkah, frame graph, anggaran, WebSocket),
  dan `gpu fase11:` (audio) apa adanya termasuk fallback berlabel
  bila GPU/WebAudio tidak hidup. Tombol FLUIDA/AUDIO di lapisan
  mematikan dan menghidupkan subsistemnya.

## Batas

Fluida WebGPU SPH tetangga hash grid compute (kerapatan poly6,
tekanan spiky, viskositas tetangga, sublangkah CFL adaptif,
jumlah adaptif tier/anggaran sampai 100rb). Fallback WebGL2
analitik dan CPU sampel berlabel jujur bukan SPH. Audio WebAudio
synth osilator segitiga, konteks hanya dibuat saat bunyi/toggle
pertama. GPU/WebAudio HP dan Termux ARM64 asli belum teruji
untuk contoh ini.
