# Patch parser jaringan (HTTP/WebSocket/webhook/DNS/SSRF/static)

Menjawab audit T-12..T-17, S-23, S-24 (bagian batas), S-26 (bagian
rate-limit/WebSocket). Filosofi tidak berubah: bahasa sistem tepercaya
penuh seperti C; tidak ada sandbox baru, `sys::`/`mem::`/`sistem::jalankan`
tidak dihapus/dibatasi. Perify tetap di semua alur build/test/package
Berries dan CLI Berries tidak diubah sama sekali; patch ini tidak
menambah jalur apa pun yang melewati Perify.

## API baru (aditif)

- `http_framing_aman`, `http_header_aman`, `http_akhir_header`,
  `http_chunked_valid`, `http_chunked_panjang` (stdlib/web/http.vu)
- `ws_kunci_valid`, `ws_handshake_aman(req, origin_izin, token)`,
  `ws_frame_valid_klien`, `ws_frame_panjang_payload`,
  `ws_baca_payload_klien`, `ws_utf8_valid` (stdlib/jaringan/websocket.vu;
  butuh http.vu dimuat lebih dulu)
- `ws_frame_buf_valid` (websocket_bingkai.vu)
- `webhook_hmac_sha256_hex`, `webhook_verifikasi_hmac`,
  `webhook_timestamp_aman` (webhook.vu; butuh `masukan <kripto>`)
- `dns_respons_aman`, `dns_nama_domain_valid`, `dns_nama_sama_domain`
- `url_host_publik_aman`, `klien_ip_publik_aman`,
  `klien_sambung_publik`, `klien_kirim_teks_publik`,
  `statis_gabung_docroot`

## Perubahan perilaku (fail-closed)

- HTTP: hanya CRLF; blok header ≤16 KiB, ≤100 header, baris ≤8 KiB;
  obs-fold, spasi sebelum colon, nama header non-token, kontrol di
  nilai ditolak. Header kritis ganda (CL/TE/Host/Authorization/
  Content-Type) ditolak. TE hanya tepat `chunked`; TE+CL ditolak.
  CL invalid/koma/overflow (>64 MiB) ditolak, tidak lagi jadi 0.
  Body terpotong dan sisa pipelined ditolak `http_framing_aman`.
  `http_ambil_body`: framing invalid atau TE -> `""` (TE pakai
  `http_decode_chunked`); tanpa CL/TE body harus kosong.
  `http_ambil_content_length`: invalid/ganda/konflik -> `-1`
  (dulu 0), CL absen -> 0. `http_hitung_header`: header tak lengkap
  -> `-1`. `http_ambil_header` hanya membaca blok header lengkap
  (body tidak bisa menyamar header).
- Chunked: ukuran ≤8 digit hex, per-chunk ≤16 MiB, total ≤64 MiB,
  CRLF wajib, ekstensi tanpa kontrol, trailer divalidasi dan tidak
  boleh memuat CL/TE/Host/Trailer, tanpa sisa byte.
  `chk_baca_ukuran` sama ketatnya; `hk_baca_angka_ascii` menolak
  non-digit (dulu dilewati).
- `http_baca_lengkap`: loop baca sampai header+body lengkap
  (dulu satu read diasumsikan utuh), maks 64 read, body ≤1 MiB,
  timeout per-read wajib 1..60000 ms, sisa pipelined di luar CL
  dibuang. Tanpa CL/TE tetap close-delimited (kompatibilitas klien).
  Deadline total sejati butuh jam dinding di API baca; yang ada
  batas read × timeout.
- WebSocket: `ws_respons_handshake` menolak key bukan base64-16-byte
  (`""`). Builder frame menolak opcode/RSV invalid, kontrol >125,
  payload >1 MiB, mask nol/di luar byte; bentuk panjang 127 kini
  ditulis benar (dulu byte panjang wrap >65535). `ws_baca_payload`
  menolak frame terpotong/sisa/RSV/opcode invalid/encoding tidak
  minimal. Fragmentasi (FIN=0/opcode 0) ditolak karena belum ada API
  reassembly. Handshake aman memeriksa metode/Host/Upgrade/
  Connection/versi 13/key/Origin persis allowlist/Bearer opsional.
- Webhook: secret demo hardcoded dihapus dari contoh dan ujinya.
  Server contoh membaca berkas secret dua baris (token verifikasi,
  kunci HMAC; masing-masing ≥16 byte; arg1=path, default
  `webhook_secret.txt` di luar repo) dan menolak jalan tanpanya.
  POST wajib Content-Type JSON + `X-Hub-Signature-256` HMAC atas raw
  body sebelum parsing, timestamp opsional ±300 dtk, dedup tanda
  tangan terakhir. GET wajib `hub.mode=subscribe` + challenge ≤512.
- DNS: respons wajib QR=1, opcode=0, TC=0, rcode=0, QD=1, question
  persis domain, kelas IN, semua RR terparse dan paket habis tepat;
  pointer kompresi wajib mundur dan sah. `dns_lewati_nama` invalid
  -> `-1` (dulu panjang paket). ID acak fail-closed tanpa CSPRNG
  (fallback LCG dihapus; parameter seed diabaikan). Klien mengabaikan
  maks 4 paket spoof/rusak. Domain divalidasi LDH, FQDN titik akhir
  diterima. Alamat sumber tidak terekspos `jaringan::baca`, jadi
  spoof yang menebak ID+question tetap mungkin: DoT/DoH/DNSSEC di
  luar cakupan patch ini.
- SSRF/static: guard opt-in (API sambung biasa tetap bebas untuk
  jaringan lokal tepercaya). `ip4_cek_privat` kini mencakup CGNAT,
  link-local/metadata, multicast, reserved, dokumentasi, benchmark;
  input invalid -> 1. URL guard menolak userinfo, skema selain
  http/https, localhost/*.local/*.internal/*.home.arpa, literal IPv6,
  dan bentuk IP alternatif (integer/hex/oktal). Pemanggil wajib
  resolve + validasi semua hasil DNS + pin IP (lihat komentar
  url.vu). `statis_path_aman` menolak dotfile, query/fragment, `%`
  invalid, panjang >1024. Canonicalization/symlink belum bisa
  diperiksa API berkas saat ini.
- Contoh server (server_halo, ws_halo, ws_chat, template_bot_webhook)
  digerbangi `ketat_baca_request`: maks 10 read × 1000 ms, ≤64 KiB,
  framing ketat, TE ditolak (contoh tidak mendukung chunked).
  WS contoh: Origin default `http://127.0.0.1` (arg1 override),
  token Bearer opsional dari berkas (arg2), frame klien wajib mask
  dan sah, log payload diganti panjangnya. Klien WS contoh mengirim
  Origin, mask acak CSPRNG, close termask.
- `rate_hitung_boleh`: parameter invalid -> 0 (dulu mengizinkan).

## Sisa / blocker

- Salinan inline stdlib lama di contoh/uji lain (uji_jaringan_*,
  tes_audit_net_vdk, dll.) belum diregenerasi; yang digerbangi hanya
  empat server contoh di atas. Regenerasi bundel contoh adalah
  pekerjaan integrator.
- `ws_baca_opcode` bertabrakan nama antara websocket.vu (teks) dan
  websocket_bingkai.vu (buf) sejak sebelum patch; tidak diubah demi
  kompatibilitas API, tetapi keduanya tidak bisa dimuat bersama.
- ServerHello/TLS tidak disentuh (area subagent TLS).
- Streaming frame WebSocket terfragmentasi dan reassembly pesan
  belum ada; frame >1 MiB ditolak.
- Test .vu belum dijalankan dengan toolchain (biner arsip tidak
  dijalankan dalam patch ini); jalankan
  `uji/batch_net/tes_net_parser_ketat.vu` lewat alur Berries biasa
  termasuk Perify. Harness Python hanya cek invariant statis +
  vektor port, bukan pengganti jalur test itu.
