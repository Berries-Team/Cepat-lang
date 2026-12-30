# Cherry Fase 1 Sistem — backlog 1024, TCP_NODELAY, keep-alive situs

Salinan `vue-lang-cherry-fase1-sistem` dari `vue-lang-cherry-fase0`.
Native Vue semua, Perify on-demand (profil ketat saat `br bangun`
contoh situs). Alat ukur klien HTTP mentah eksternal di luar pohon
(`/tmp`, bukan sumber/paket); angka mentah di folder ini
(`ab-backlog.jsonl`, `akhir.jsonl`, `nodelay.jsonl`, `ringkasan.csv`).
Tidak push, tidak package. Tepat satu `install.sh` (tidak diubah).

## Diagnosis

`jaringan::server_buka` memanggil `listen(fd, 16)` di kedua backend
(x86_64 hex runtime, ARM64 `mov x1, #16`). Ledakan 50 koneksi
bersamaan melampaui antrean accept 16, SYN hilang, klien menunggu
retransmisi TCP ~1 detik. Itu p99 ~1020 ms konkurensi 50 di laporan
Fase 0 Bagian D, bukan waktu handler (c1 ~0,09 ms/request).

## Perubahan

1. **Backlog 1024** — `arsitek-vu/elf-x86_64.vu`
   (`mov esi, 1024` sebelum `listen`) dan `arsitek-vu/elf-arm64.vu`
   (`mov x1, #1024`, opcode 3531636737). Dijepit `somaxconn` kernel
   bila lebih kecil (host ukur: 4096).
2. **TCP_NODELAY** — `jaringan::terima` memasang
   `setsockopt(fd, IPPROTO_TCP=6, TCP_NODELAY=1)` pada soket klien
   (x86_64 fungsi runtime; ARM64 inline, x19 disimpan/dipulihkan).
   Gagal setsockopt diabaikan, fd tetap dibalikkan.
3. **Keep-alive terbatas** — `stdlib/situs/situs.vu`:
   negosiasi `Connection: close` menang, HTTP/1.0 hanya eksplisit
   keep-alive, HTTP/1.1 bawaan keep-alive; maks 8 request/koneksi
   lalu `Connection: close` bergiliran (server sekuensial satu utas,
   adil ke antrean backlog); request berikutnya ditunggu maks 5 ms
   sebelum koneksi ditutup dan klien berikutnya diterima
   (anti penahanan idle). `situs_bebas` kini juga menutup fd klien.
   Pembangun murni lama (`situs_json` dll.) tetap `Connection: close`
   dan `situs_kirim` menghormatinya.
4. **Compiler dibangun ulang dari sumber `.vu`** (bukan patch biner):
   `bin/vue-elf64-x86_64` self-host konvergen (genC=genD identik),
   `bin/vue-elf64-arm64` lewat emulasi Unicorn host di luar paket
   (gen1=gen2 identik). Situs ARM64 terkompilasi di emulasi dan
   memuat `mov x1, #1024` + setsockopt NODELAY + keep-alive.
   Belum teruji Termux/ARM64 perangkat asli.

## Benchmark (loopback x86_64 host bersama, situs_biasa nyata)

`GET /api/sehat`, 2000 request, konkurensi 50, median 3 run.
A/B selang-seling pada biner akhir yang sama, hanya immediate
backlog dibalik 1024↔16 sebagai varian ukur (bukan deliverable):

| Varian c50 | req/s | p50 ms | p95 ms | p99 ms |
|---|---:|---:|---:|---:|
| backlog 16, koneksi baru | 917 | 2,15 | 11,5 | 1022 |
| **backlog 1024, koneksi baru** | **5032 (5,49×)** | 5,74 | 42,8 | **46,5 (22× lebih rendah)** |
| backlog 16, keep-alive | 954 | 0,06 | 7,5 | 1023 |
| **backlog 1024, keep-alive** | **14959 (15,7×)** | **0,06** | 24,5 | **26,2** |

Sebelum semua perubahan (biner Fase 0, backlog 16, close):
c50 median 943 req/s, p50 1,99 ms, p95 7,34 ms, p99 1029 ms;
c1 7776 req/s. Sesudah akhir: c1 koneksi baru ~7908–11289 req/s
(derau host bersama), c1 keep-alive 14184 req/s p50 0,061 ms,
c10 keep-alive 16539 req/s. Beranda `GET /` c50 backlog 1024:
4369–6508 req/s, p99 15–52 ms (sebelum: 467 req/s, p99 1243 ms).

Jujur soal p50/p95 koneksi-baru yang naik (2,15→5,74 / 11,5→42,8):
sebelumnya beban tersebar oleh retransmisi SYN 1 detik sehingga
antrean handler jarang penuh; sesudahnya 50 klien benar-benar
mengantre di server sekuensial satu utas. Throughput dan p99 yang
jadi gerbang 5× lolos; latensi antrean itu batas arsitektur
sekuensial, bukan backlog. Keep-alive memotongnya (p50 0,06 ms)
karena accept/connect diamortisasi 8 request/koneksi.

TCP_NODELAY sendiri tidak mengubah angka loopback (c50 median
4392 vs 4909 backlog-saja, dalam derau host; respons satu `write`
kecil tidak ditahan Nagle di loopback). Dipasang karena benar untuk
jaringan nyata (respons kecil tidak menunggu ACK tertunda), bukan
karena terbukti bottleneck di sini.

## Verifikasi

- `br bangun` contoh/situs_biasa: Perify profil ketat lolos.
- Fungsional: 7× `Connection: keep-alive` lalu ke-8 `close` di satu
  soket; curl memakai ulang koneksi; HTTP/1.0 close, HTTP/1.0
  keep-alive eksplisit, HTTP/1.1 `Connection: close` semua benar;
  semua status benchmark 200, 0 eror pada run A/B.
- `uji/batch_net/tes_situs_keepalive.vu`: `TES_SITUS_KEEPALIVE:ok`
  lewat `br jalankan` (Perify ikut).
- `uji/batch_net/tes_net_parser_ketat.vu` gagal VUE015 `i1` —
  identik dengan toolchain Fase 0, pra-ada, tidak diubah di sini.
- Batas: belum teruji Termux/Android asli dan jaringan non-loopback;
  server tetap sekuensial satu utas (konkurensi handler = pekerjaan
  berikutnya bila p50/p95 koneksi-baru mau turun lagi).
