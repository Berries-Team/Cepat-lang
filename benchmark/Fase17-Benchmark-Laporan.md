# Laporan Benchmark Fase 17 — Situs dan Jaringan

Tanggal: 2027-01-01. Baseline fase 16 (`~/workspace/vue-lang-fase16`,
tidak diubah), pohon fase 17. Sandbox x86_64 hijau
(FASE17_LULUS 47 cek rc 0, paritas FASE16_LULUS rc 0).
Pembeda murni stdlib `.vu` baru `stdlib/jaringan/cepat17.vu`
(2.044 baris); CLI Berries tidak diubah. Modul lama kemudian
diubah hanya alias `bit::dan`/`bit::atau`→`bit::and`/`bit::or`
pada audit balik ARM64 (lihat sisa celah di bawah).
Metode: `taskset -c 2`, waktu internal program
(`waktu::sekarang_ns`), 15 repetisi proses per program, A/B
berselang urutan dibalik tiap repetisi, median. Server/jaringan
dibenchmark di x86_64. Mentah lengkap:
`benchmark/fase17-mentah.txt`. Program lama memakai API asli
fase 16; program baru beban dan cek keluaran sama, kecuali rute
dan sesi baru dihitung 10× lebih banyak pengulangan karena
terlalu cepat diukur pada hitungan lama (dinormalisasi di tabel).

Catatan jujur variansi: jalur lama yang berat teks
(chunked, sesi, rute, bingkai) bimodal antar proses di sandbox
ini, misalnya chunked lama 8.382–176.458 µs untuk beban sama.
Median dipakai sebagai angka utama, dan rasio lawan repetisi
lama tercepat juga dilaporkan agar tidak menggelembungkan klaim.

## Audit bottleneck

- `ws_sha1_raw` menghitung xor/and/or 32 bit per byte dengan
  loop pembagian dan menggabungkan teks jadwal kata per kata;
  kunci terima WebSocket median 43,3 µs per jabat tangan.
- Membaca kepala HTTP mengulang pindai: `http_framing_aman`
  sekali, lalu tiap `http_ambil_header` memindai ulang dari
  awal termasuk `http_akhir_header`. Request 1.481 byte 41
  kepala dibaca 12 nama = median 158,4 µs per request.
- `situs_rute_cocok` linear maks 32 rute dan membangun ulang
  teks metode/pola dari slot per rute per lookup; lookup rute
  terakhir/miss median 20,6 µs. Kapasitas 32 rute juga sempit
  untuk gateway.
- `situs_sesi_sah` linear maks 16 sesi dan membangun ulang teks
  id 32 char per slot sebelum banding; lookup terakhir/miss
  median 13,8 µs dan hanya 16 sesi hidup.
- Bingkai klien WebSocket divalidasi dan payload dibuka dalam
  lintasan terpisah (`ws_frame_valid_klien` membuka payload
  untuk UTF-8, lalu `ws_baca_payload` membuka lagi), alokasi
  teks per bingkai; median 2,75 µs per bingkai 256 byte.
  `situs_ws_sisa` juga menyalin sisa buffer per bingkai bila
  dipakai apa adanya pada aliran, kuadratik terhadap sisa;
  temuan ini tidak dipakai menggelembungkan rasio benchmark.
- `http_decode_chunked` memvalidasi lalu menggabungkan teks per
  chunk; pada mode lambatnya 1 MiB dari 1.024 chunk 1 KiB
  median 8,2 ms per decode, tetapi mode cepatnya setara jalur
  baru (lihat vonis).

## Lima hal baru fase 17 (`stdlib/jaringan/cepat17.vu`, full .vu Indo)

1. **`j17_sha1_raw` / `j17_ws_accept` /
   `j17_ws_respons_handshake`** — SHA1 bit native kata mem,
   base64 penyangga mem, hasil sama persis `ws_sha1_raw`,
   `ws_accept_key`, `ws_respons_handshake`. Batas pesan
   16 MiB fail-closed, lebih ketat dari lama.
2. **`j17_kepala_*` + `j17_chunked_urai`** — indeks kepala
   HTTP sekali urai dengan validasi dan penolakan sama persis
   `http_framing_aman` (baris pertama, kepala kritis ganda,
   TE+CL, TE bukan chunked, badan CL/chunked), lalu ambil dan
   hitung kepala lewat hash nama tanpa pindai ulang; metode,
   jalur, query, CL, TE ikut terindeks. Indeks meminjam teks
   request, pemanggil menjaga request hidup dan panjang sama.
   Lebih ketat dari `http_ambil_header` sendirian: request
   framing rusak ditolak di urai. `j17_chunked_urai` dekode
   chunked satu lintasan mem ke mem validasi persis
   `http_chunked_panjang`, dst kurang ditolak dan isi tertulis
   dinolkan, buf/dst tumpang tindih ditolak.
3. **`j17_rute_*`** — tabel hash rute persis kapasitas sampai
   8.192 rute, batas daftar sama situs (metode 1–15, pola
   1–103 mulai `/`). Pola parameter/bintang tetap daftar
   urutan dan yang pertama daftar menang sama persis
   `situs_rute_cocok`, termasuk pola yang didaftar sebelum
   rute persis. `j17_rute_param` sama `situs_rute_param`.
4. **`j17_ws_batch_urai`** — urai banyak bingkai klien termask
   sekaligus di penyangga mem, buka mask kata u64 di tempat,
   indeks opcode/geser/panjang/total per bingkai nol salin,
   UTF-8 teks dicek cepat ASCII SWAR lalu DFA persis
   `ws_utf8_valid` bila ada byte tinggi, kode dan alasan tutup
   divalidasi. Penolakan sama ketat `ws_frame_valid_klien`
   plus alasan tutup UTF-8. Seluruh penyangga wajib bingkai
   utuh; bingkai rusak hasil -1 dan koneksi wajib ditutup.
5. **`j17_klien_*`** — tabel hash sesi dan batas laju per
   kunci (sesi kedaluwarsa, ember token milli per kunci,
   isi ulang dari waktu lewat, jam mundur tidak mengisi),
   slot 16–65.536, muatan maks 3/4 slot, kunci tercetak
   1–48 byte. Perbandingan kunci kandidat memeriksa semua
   byte tanpa keluar awal; urutan probe tabrakan tetap bisa
   bocor lewat waktu.

Pemanggil wajib `masukan <arus> <teks> <mem> <bit> <jaringan>
<kripto>` lalu `stdlib/web/http.vu` sebelum `cepat17.vu`.
Modul situs tetap sintaks biasa Vue bukan markup lancip;
backend native tetap di atas modul jaringan. Semua fungsi
bebas hanya sekali per objek.

## Angka A/B sesi sama (median 15×, µs)

Beban: SHA1 accept 5.000×; kepala request 41 kepala framing
plus 12 ambil nama 2.000×; rute 32 rute lookup terakhir+miss;
sesi 16 sesi lookup terakhir+miss; bingkai mask teks 256 byte
valid+payload 20.000 bingkai (baru batch 2.000 bingkai × 10,
salin pulih di luar waktu ukur); chunked 1.024 chunk 1 KiB
total 1 MiB decode 20×.

| Area | Fase 16 median | Fase 17 median | Rasio median | Lawan lama tercepat |
|---|---:|---:|---:|---:|
| **Rute 32 lookup** (lama 2.000×2, baru 20.000×2 dinormalisasi) | 82.545 | 650 | **126,9×** | 121,0× |
| **Sesi 16 lookup** (lama 2.000×2, baru 20.000×2 dinormalisasi) | 55.175 | 1.386 | **39,8×** | 37,7× |
| **Bingkai WS 20.000×** | 55.092 | 3.758 | **14,7×** | 13,2× |
| **Kepala 2.000×** | 316.805 | 44.308 | **7,2×** | 7,0× |
| **SHA1 accept 5.000×** | 216.398 | 36.231 | **6,0×** | 5,9× |
| Chunked 20× | 164.461 | 8.740 | 18,8× median | **0,96× di bawah 5×** |

Vonis jujur: gerbang fokus **lulus di atas 5×** pada rute,
sesi, bingkai WebSocket, kepala HTTP, dan SHA1 accept, termasuk
lawan repetisi lama tercepat. Chunked **tidak diklaim 5×**:
median lama mode lambat memberi 18,8×, tetapi repetisi lama
tercepat 8.382 µs melawan median baru 8.740 µs adalah paritas
0,96×, jadi keunggulan chunked tidak terbukti stabil di
sandbox ini. Representasi chunked juga beda: lama teks masuk
teks keluar, baru mem masuk mem keluar.

Skala baru tanpa pembanding lama (median, bukan rasio):
rute 4.096 lookup terakhir+miss 20.000×2 = 7.147 µs
(0,179 µs/lookup); sesi 4.096 lookup terakhir+miss 20.000×2 =
12.159 µs (0,304 µs/lookup); izin batas laju 250 kunci
20.000× = 8.639 µs (0,432 µs/izin).

Cek keluaran identik lama vs baru di semua repetisi: SHA1
575000, kepala 298000, rute 60000 lawan 600000 (10× hitungan),
sesi 2000 lawan 20000 (10× hitungan, id sesi acak per proses
tetapi beban hit/miss sama), bingkai 2380000, chunked 20977000.
Rentang mentah semua repetisi ada di `fase17-mentah.txt`.

## Kebenaran dan regresi (sandbox x86_64)

- `uji/tes_fase17_situs_jaringan.vu` **FASE17_LULUS** rc 0,
  47 cek: SHA1 sama lama panjang 0–130 dan 100.000, accept dan
  respons sama lama, kunci rusak ditolak, base64 sama lama;
  kepala ambil/hitung/metode/jalur/query/CL sama lama, ganda
  nonkritis pertama menang, chunked TE, baris status, 12
  bentuk rusak ditolak sama framing lama, lebih 100 kepala
  ditolak, mutasi potong dan ganti byte setara framing lama;
  chunked sama lama termasuk 70.000 byte hash penuh, rusak
  ditolak sama lama, dst kurang dinolkan, tumpang ditolak;
  rute cocok sama situs termasuk param sebelum persis dan
  persis sebelum param, param sama lama, 4.096 rute; batch WS
  payload 0–1.000 byte dan UTF-8 multibyte sama, indeks
  opcode, tanpa mask/RSV/opcode/FIN/panjang tidak
  minimal/UTF-8 rusak/tutup rusak/terpotong/maks payload/
  indeks kurang ditolak; sesi tambah/sah/kedaluwarsa/hapus,
  4.096 sesi, ember token habis dan isi ulang, kunci pisah,
  jam mundur, tabel penuh fail-closed.
- Regresi: `tes_fase16_cherry_dunia` FASE16_LULUS rc 0,
  `tes_cherry_multiplayer_fase7` ok rc 0.
- CLI: `br-x86_64 bangun` di direktori tanpa `berries.vue`
  rc 1 dengan saran jalankan langsung; `br-x86_64 jalankan
  halo.vu` langsung mencetak halo rc 0.

## Reproduksi persis

```text
cd ~/workspace/vue-lang-fase17
taskset -c 2 ./bin/br-x86_64 jalankan uji/tes_fase17_situs_jaringan.vu
taskset -c 2 ./bin/br-x86_64 jalankan benchmark/fase17/bench_baru.vu
taskset -c 2 ./bin/br-x86_64 jalankan benchmark/fase17/bench_lama.vu
taskset -c 2 ./bin/br-x86_64 jalankan uji/tes_fase16_cherry_dunia.vu
```

## Sisa celah jujur

- Chunked belum terbukti lebih cepat stabil; mode cepat lama
  paritas. API baru juga mem-ke-mem, pemanggil yang memegang
  teks harus menyalin masuk dulu sehingga keuntungan bisa
  hilang di jalur teks.
- Indeks kepala meminjam teks request dan hanya memeriksa
  panjang request sama saat ambil; request lain sama panjang
  bisa memberi nilai salah, pemanggil wajib menjaga pasangan
  indeks dan request. Nama kepala wajib token; nama bukan
  token ditolak walau `http_ambil_header` lama kadang cocok
  dengan awalan baris request.
- Rute pola tetap linear terhadap jumlah rute pola; gateway
  yang semua rutenya pola tidak mendapat keuntungan hash.
  Jalur lookup dibatasi 65.536 byte.
- Batch WS hanya bingkai utuh satu penyangga, tidak ada
  reassembly fragmentasi atau sisa terpotong antar baca;
  payload dibuka di tempat sehingga penyangga asli berubah
  dan bingkai rusak di tengah membuat penyangga tidak bisa
  dipakai lagi, koneksi wajib ditutup.
- Tabel klien tidak persisten, tidak ada eviksi selain
  kedaluwarsa sesi malas; tabel penuh menolak entri baru.
  Kunci di atas 48 byte atau bukan tercetak ditolak.
- SHA1 hanya untuk jabat tangan WebSocket, bukan klaim
  keamanan umum; pesan di atas 16 MiB ditolak.
- TLS tidak disentuh fase ini: batas tercatat tetap CRL/OCSP
  tidak di-fetch jaringan, belum AES-256-GCM-SHA384 dan belum
  penawaran grup P-384, jadi tidak ada klaim TLS aman baru.
- WebGPU/WebGL2 hidup di browser HP belum teruji. macOS asli
  belum teruji dari pekerja ini; belum push.
- Audit balik Termux ARM64 asli 2027-01-01: awalnya 8 cek
  gagal karena alias `bit::dan`/`bit::atau` di compiler ARM64
  3.3.0 terpasang salah jadi logika boolean konteks nilai
  (mis. `bit::dan(255,15)` balik 1, `http_hex_nilai(13)` balik
  11), merusak jalur lama SHA1/chunked/mask WebSocket; jalur
  cepat `cepat17.vu` yang memakai `bit::and`/`bit::or` benar.
  Perbaikan stdlib setara kedua arch: `bit::dan`→`bit::and`
  dan `bit::atau`→`bit::or` di `stdlib/jaringan/websocket.vu`,
  `stdlib/web/http.vu`, `stdlib/kripto_tier1.vu`,
  `stdlib/sistem/adler32.vu` (semantik sama persis, jalur
  cepat tidak berubah, angka benchmark tidak berubah; cek
  keluaran bench lama/baru identik sesudah perbaikan).
  Sesudahnya Termux ARM64 asli `FASE17_LULUS` 47 cek
  `cek_gagal 0` rc 0 (2,920 detik), sandbox x86_64
  `FASE17_LULUS` rc 0 dan paritas `FASE16_LULUS` rc 0.
  Compiler ARM64 sendiri belum diperbaiki: program pemakai
  yang menulis `bit::dan`/`bit::atau` langsung masih salah di
  biner 3.3.0 terpasang, uji regresi
  `uji/compiler/tes_bit_dan_atau_lokal_banyak.vu` masih gagal
  di HP (balik 1); perbaikan compiler wajib masuk rilis
  berikutnya sebelum alias Indo itu aman dipakai lagi.

## Catatan penutup fase 17 (2027-01-01 WIB)

- Push isi main `e5bbd875c03e5e258f2f52b08ed1f520a17663e8e3115409d61a0aa2fcb583e1` (16 berkas, token classic).
- GitHub Actions `macos-fase17` run 53063206444 hijau (success) di macos-latest native ARM64; x86_64 Rosetta hanya bukti jalan. Subset macho hanya arus, jaringan/situs asli macOS belum ada.
- Termux ARM64 asli via MCP: FASE17_LULUS 47 cek rc0 (2,920 dtk sesudah perbaikan alias bit), bangun tanpa berries.vue rc1, halo langsung rc0, RAM avail 1.547.172 kB.
- Unduhan segar codeload main: br versi 3.3.0 rc0, FASE17_LULUS, bangun tanpa berries.vue rc1, halo rc0.
- Zip uji kecil: Fase17-Uji-Kecil.zip di goal files.
- Celah compiler ARM64 terpasang 3.3.0: alias bit::dan/bit::atau salah jadi boolean di konteks nilai; stdlib fase17 sudah dialihkan ke bit::and/or, tetapi program pemakai alias Indo itu masih salah sampai compiler diperbaiki di rilis berikutnya.
