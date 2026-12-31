# Cherry Fase 8 — GPU Tidak Terkunci CPU + Compiler ARM64 Teks Lengkap

Tanggal: 31 Desember 2026. Status: terintegrasi di `main`, **bukan paket
rilis** (versi tetap 3.3.0). Target tiap fase: 5 hal baru menarik, lebih
cepat, lebih HD, lebih keren, lebih mantap — dibuktikan benchmark A/B
sesi sama dan uji perangkat, bukan klaim.

## 5 hal baru

1. **GPU tidak lagi terkunci CPU** — akar screenshot HP (renderer CPU,
   WebGPU/WebGL2 konteks kosong) adalah balapan async: `cherry_mulai()`
   memulai loop frame sebelum probe WebGPU selesai, frame pertama
   memanggil `getContext('2d')`, sesudah itu `getContext('webgpu')` dan
   `getContext('webgl2')` selalu `null`. Bukan HP-nya yang tidak punya
   GPU. Perbaikan di generator host
   `cherry-fase0/b-wasm-situs/wasm-situs.vu`: penjaga renderer selama
   probe, operasi 2D ke kanvas Cherry ditahan/ditolak berlabel.
2. **Probe GPU berjenjang + kanvas segar** — WebGL2 diprobe nyata di
   kanvas sekali pakai (termasuk nama GPU), WebGPU diuji di kanvas
   sekali pakai, `requestAdapter` dicoba high-performance → bawaan →
   low-power, konteks WebGL2 3 varian atribut. Bila kanvas utama
   terkunci mode lama / device hilang / konteks hilang, elemen kanvas
   diganti segar dan listener didaftarkan ulang.
3. **Diagnostik GPU jujur di layar** — `window.__diagnostikGpu`, tampil
   di status/lapisan/`#uji`/console: konteks aman false (WebGPU butuh
   https/localhost), adapter kosong lewat jalur mana, kanvas terkunci
   2D lalu pulih. Screenshot HP berikutnya langsung menunjukkan sebab
   bila GPU tetap tidak hidup.
4. **HD naik kelas** — tier lemah skala awal 0,6→0,8, min 0,4→0,5,
   maks 0,75→1, plafon DPR 1→1,5; deteksi kemampuan tidak lagi
   menghukum pointer kasar/layar kecil; masa tenggang 3,5 detik;
   resolusi dinamis naik lebih cepat, turun lebih sabar; tier naik
   setelah 5 cek ringan. Profil sama: 1080×608 → 2376×1337
   (piksel 4,84×).
5. **Compiler ARM64 teks lengkap** — pola sejenis perbaikan 3.3.1/3.3.3
   yang masih segfault/salah diperbaiki semua di
   `arsitek-vu/elf-arm64.vu`: konkatenasi di argumen
   `teks::panjang/byte_di/potong`, field teks bentuk (`k.nama + "!"`),
   kurung teks `(a+b)`, logika sebagai argumen (`bukan (a=="x")`), dan
   `c += b` teks. Regresi: `uji/compiler/tes_teks_ekspresi_fase8.vu`.

## Biner lengkap ARM64 + x86_64

Biner dibangun ulang dari sumber dengan compiler Vue sendiri, self-host
fixed-point kedua arsitektur (ARM64 stage2 = stage3 identik; x86_64
rebuild identik). Jalur push GitHub agen hanya teks UTF-8, jadi biner
tidak ikut commit `main`; SHA-256-nya dicatat di repo dan binernya
masuk Zip uji fase 8:

| berkas | ukuran | SHA-256 |
|---|---:|---|
| `bin/vue-elf64-arm64` | 532.094 B | `883975e6759eaa6ac43a23c8ec33d0febd93a7b510b40e1fe9a12d648161e215` |
| `bin/vue-elf64-x86_64` | 322.771 B | `6213ef16fc7128f65c885d28a357335e54891cc45dc51d07eeb04075e7267616` |

SHA yang sama juga di `bin/vue-elf64-arm64.source.sha256` dan
`bin/vue-elf64-x86_64.source.sha256`. Sumber berubah fase 8:
`arsitek-vu/elf-arm64.vu`
(SHA-256 `02e7ecbb04324a178481cdbfd051094f34eed1748bc9d3e8260dc4f96499ccc2`)
dan `cherry-fase0/b-wasm-situs/wasm-situs.vu`
(SHA-256 `50436a90e6d10557db5571d593329ad78b6bd1321bb5e85ac55a9bc172f87163`).

## Bukti uji

- Generate ulang `game_tier_cherry` (wasm 6.547 B, html 89.015 B) dan
  Lab Anggur Web (wasm 7.626 B, html 88.998 B): Perify bersih,
  `periksa-web` PERIKSA_WEB_LULUS keduanya, server native `GET /` 200,
  `GET /utama.wasm` 200 `application/wasm`, host lolos cek sintaks.
- Harness kanvas palsu bersemantik kunci-konteks: probe tidak mengunci
  kanvas utama, adapter kosong jatuh ke bawaan, kanvas terkunci 2D
  pulih ke WebGL2, terkunci WebGL2 pulih ke WebGPU.
- ARM64: 68 probe pola teks yang belasan gagal/segfault kini hijau
  (oracle x86_64); regresi 3.3.1 `45,0`, 3.3.3 `0`, fase 8
  `anggur!, anggur, 0` sama kedua arsitektur; seluruh
  `uji/compiler/*.vu` sama ARM64 vs x86_64 kecuali 2 perbedaan lama.
- Benchmark A/B sesi sama vs fase 7: batch 100 ribu 0,03014 ms
  (paritas, rasio 1,000), JSON/gambar paritas (kode identik).
  Fase 8 menang di GPU tidak terkunci CPU dan HD, bukan kecepatan
  batch/JSON/gambar. Detail: `benchmark/Cherry-Fase8-Benchmark-Laporan.md`
  dan `benchmark/Cherry-Fase8-Benchmark.csv` (37 baris uji).

## Batas jujur

- **Belum teruji HP/Termux ARM64 asli** — bukti GPU dari harness
  device palsu, ARM64 dari emulasi Unicorn. GPU hidup di HP adalah
  bukti berikutnya yang dicari.
- Chrome headless host uji menolak start tanpa policy WebGL, jadi
  backend tampil browser belum terverifikasi di host itu.
- `br bangun` akar belum hijau karena temuan lama di luar fase 8:
  `contoh/game_tier_cherry/hasil-web/index.html` mentah ditolak Perify
  paket resmi (sama di sumber asli), dan `perify-audit` segfault
  bergantung panjang jalur.
- PNG decode masih kalah PIL; gerbang 5× gambar/JSON keseluruhan
  belum lulus dan tidak diklaim.
