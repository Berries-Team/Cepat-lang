# stdlib/situs — backend native Vue-Lang

Permukaan API dituju `masukan <situs>` + `situs::rute_ambil/rute_kirim/
json/teks/html/sesi_buat/csrf_buat/csrf_cek/dengar/terima/kirim_json`.
Batas fase 0: compiler 3.2.3 belum mendaftarkan ruang nama `situs::`
(VUE015 nama tidak dikenal), jadi fungsi yang sama tersedia sebagai
`situs_*` lewat `masukan "../../stdlib/situs/situs.vu"` setelah
`masukan <arus> <teks> <mem> <bit> <jaringan> <kripto>`.

Native saja (soket `jaringan`, framing HTTP ketat dari `stdlib/web`),
rahasia backend hanya di memori proses native, sesi acak
`kripto::acak_byte`, CSRF `sha256(sesi:rahasia)` + `banding_aman`.
Modul ini tidak untuk target WASM/web.
Contoh: `contoh/situs_biasa/`.

Cherry fase 1 sistem: keep-alive terbatas (maks 8 request/koneksi,
tunggu request berikut maks 5 ms, negosiasi HTTP/1.0/1.1 +
`Connection`), di atas `jaringan::server_buka` backlog 1024 dan
`jaringan::terima` TCP_NODELAY. Angka: `benchmark/situs-fase1/`.

Cherry fase 2 web: `situs_tipe_isi` (termasuk `application/wasm`
persis untuk `instantiateStreaming`), `situs_etag` (sha256 dipotong
32 heksa, hitung sekali saat muat cache), dan
`situs_kirim_statis(s, req, jalur, isi, etag, cache_detik)` —
Cache-Control immutable/no-cache + ETag + `If-None-Match` → 304
tanpa badan, isi dari cache memori pemanggil. Kepala ekstra
multi-baris hanya diterima bila tiap baris `Nama: nilai` tercetak
dengan pemisah CRLF persis (`situs_kepala_ekstra_sah`), selain itu
dibersihkan satu baris seperti sebelumnya. Contoh:
`contoh/game_web/`; uji: `uji/batch_net/tes_situs_statis_fase2.vu`.

Cherry fase 9 multiplayer websocket: `stdlib/situs/websocket.vu`
(dimuat hanya bila perlu, sesudah `situs.vu`) menyediakan upgrade
RFC 6455 `situs_ws_upgrade` (handshake ketat SHA1+base64, Origin
same-origin bawaan), parser frame stream `situs_ws_bingkai_total`
(frame terpotong/menempel, mask klien wajib, fragmentasi data dirakit situs_ws_rakit_*, kontrol wajib FIN,
payload dibatasi pemanggil), dan kirim biner/teks/ping/pong/tutup.
Dispatch paket game murni ada di `mp_server_paket`
(stdlib/cherry/multiplayer.vu). Contoh: `contoh/multiplayer_ws_cherry/`.

Cherry fase 10 klien browser: generator `wasm-situs` kini menyediakan
impor host WebSocket biner sama asal (`situs::ws_sambung/ws_antre/
ws_kirim/ws_tutup/ws_keadaan/ws_terima_panjang/ws_terima_byte/
ws_terima_buang`) dan keyboard (`@tombol = penangan` kode WASD/panah/
spasi/enter/escape/F/P/R, lepas +100) untuk target WASM/web, di atas
server WebSocket native `websocket.vu` yang sama. Contoh:
`contoh/game_lengkap_cherry/`. Detail: `docs/FASE10-FLUIDA-WS-GAME.md`.
