# Loop uji fase 10: sandbox x86_64 <-> Termux ARM64 via MCP

Loop otomatis untuk Cherry fase 10 di `~/workspace/vue-lang-fase10`.
Sandbox membuktikan dulu, Zip kecil dikirim ke Termux HP Gagahs lewat
MCP, runner yang sama jalan di ARM64 asli, log hasil diunduh balik.
Fail-closed di tiap langkah: gagal = berhenti, tidak lanjut, tidak
patch, tidak push.

## Status koneksi MCP (dicek 2026-12-31 13.30 WIB)

Tersambung dan hidup, tanpa token lewat chat (token di Secure Vault,
klien `custom.termux_mcp/bin/client.py`):

- `client.py list-tools` -> 18 tool terbaca.
- Tool `shell`: `aarch64`, `br` di
  `/data/data/com.termux/files/usr/bin/br`,
  `Berries 3.3.0 · Vue-Lang 3.3.0 · arm64`, cwd awal
  `~/mcp-termux-vue`. `unzip`, `curl`, `sha256sum`, `python3` ada.
- **Blocker persis (bukan pemutus loop):** tool internal `status` dan
  `br_versi` gagal `timeout: exec bash: Permission denied`,
  `kode_keluar=126`. Sebabnya server MCP tidak menyuntik `PATH`
  Termux untuk tool internal itu, sedangkan `client.py` menyuntik
  `PATH`/`HOME` hanya untuk `shell`/`sesi_mulai`. Jadi loop memakai
  `shell` untuk `br versi` dan tidak memakai `status`/`br_versi`
  sebagai gerbang (keduanya tetap di-probe dan dicatat di `cek`).
  Perbaikan sejati ada di server MCP (`~/mcp-termux-vue` di HP):
  suntik `PATH=/data/data/com.termux/files/usr/bin:/system/bin`
  sebelum `timeout ... bash`, lalu bangun ulang server.
- Catatan: `CONNECTOR.md` konektor masih menulis "BELUM terhubung"
  padahal `ENDPOINT` sudah terisi dan koneksi terbukti hidup di atas;
  dokumen itu perlu diperbarui terpisah.

## Perintah

Dari mana saja di sandbox:

```sh
python3 ~/workspace/vue-lang-fase10/uji/mcp-fase10/loop_mcp.py cek
python3 ~/workspace/vue-lang-fase10/uji/mcp-fase10/loop_mcp.py uji-lokal
python3 ~/workspace/vue-lang-fase10/uji/mcp-fase10/loop_mcp.py buat-zip
python3 ~/workspace/vue-lang-fase10/uji/mcp-fase10/loop_mcp.py unggah
python3 ~/workspace/vue-lang-fase10/uji/mcp-fase10/loop_mcp.py uji-termux
python3 ~/workspace/vue-lang-fase10/uji/mcp-fase10/loop_mcp.py semua
```

- `cek` — `list-tools`, probe `status`/`br_versi` (dicatat, bukan
  gerbang), lalu `shell`: `uname -m`, `command -v br unzip curl
  sha256sum`, `br versi`.
- `uji-lokal` — salin isi Zip ke folder sementara, jalankan
  `jalankan-uji.vu` dengan `bin/br-x86_64` (port 18095). Ini gerbang
  sandbox: Zip tidak boleh diunggah sebelum ini lulus.
- `buat-zip` — `~/workspace/your_files/Cherry-Fase10-Uji-Termux-Kecil.zip`
  (deterministik: urutan + tanggal tetap) + SHA-256 + daftar isi.
  Isi: `jalankan-uji.vu`, `BACA-DULU.md`,
  `contoh/game_lengkap_cherry` (termasuk `hasil-web`),
  `uji/tes_cherry_fluida_fase10.vu`,
  `benchmark/cherry-fase10/bench_fluida.vu`, dan hanya ketergantungan
  stdlib contoh itu (`cherry/fluida`, `cherry/multiplayer`,
  `situs/*`, `web/{http,cookie_cors,json}`, `jaringan/websocket`,
  `sistem/penyangga_dinamis`). Jalur relatif dipertahankan persis
  supaya `masukan "..."` tetap sah.
- `unggah` — `transfer.py unggah` ke home Termux
  (`~/Cherry-Fase10-Uji-Termux-Kecil.zip`, potongan 256 KiB + resume +
  SHA-256), lalu `sha256sum` di HP wajib cocok dengan lokal.
- `uji-termux` — `unzip -o` ke `~/uji-fase10` (folder tetap ada,
  `storage` tidak disentuh), `br jalankan uji/mcp-fase10/jalankan-uji.vu` dengan log ke
  `hasil-uji-fase10.log`, log diunduh balik ke
  `uji/mcp-fase10/hasil-uji-fase10-termux.log` lewat
  `transfer.py unduh`.
- `semua` — kelimanya berurutan, berhenti di kegagalan pertama.

Manual setara di HP: lihat `BACA-DULU.md` di dalam Zip.

## Isi runner (`jalankan-uji.vu`, sama di dua arsitektur)

1. `br versi`
2. Fluida: `br jalankan uji/tes_cherry_fluida_fase10.vu` ->
   `FLU10_LULUS`, `cek_jumlah 1678083858` (deterministik lintas arch)
3. Web: `periksa-web.vu` -> `PERIKSA_WEB_LULUS`
4. Benchmark: `bench_fluida.vu` -> `fluida_grid_us_per_langkah_20rb`,
   `pasangan_tetangga 250418`, taksiran naif skala kuadrat
5. Bangun: `br bangun` di `contoh/game_lengkap_cherry`
   (`berries.vue` + Perify)
6. Server/web: server di `127.0.0.1:18094`, `GET /api/sehat` hidup,
   `GET /` 200, `GET /utama.wasm` 200 `application/wasm`,
   magic `0061736d`, lalu server dimatikan

Akhir wajib `UJI_FASE10_LULUS`, kode keluar 0.

## Gerbang patch berikutnya (gacor, cepat, stabil)

Patch fase berikutnya hanya boleh dimulai bila **semua** ini benar:

- `semua` lulus penuh, termasuk ARM64 asli (bukan hanya x86_64 /
  emulasi), dan log Termux terunduh serta dibaca.
- Fluida deterministik: `cek_jumlah` ARM64 = x86_64 = `1678083858`,
  `pasangan_tetangga` benchmark = `250418`.
- Cepat: benchmark fluida ARM64 dicatat dari log; ulangi
  `uji-termux` sampai 3 log, ambil median
  `fluida_grid_us_per_langkah_20rb`. Regresi >10% dari median ARM64
  sebelumnya (atau kalah dari taksiran naif) = tahan patch, optimasi
  dulu. Angka x86_64 bukan pengganti angka HP.
- Stabil: 2x `uji-termux` berturut lulus tanpa crash/hang/server
  nyangkut, `br bangun` Perify lulus dua-duanya.
- Web/server lulus di HP; rasa GPU/FPS browser HP tetap klaim
  terpisah sampai benar-benar dibuka di browser HP.

## Gerbang push GitHub

Push hanya sesudah gerbang patch di atas lulus **dan** Gagahs
menyetujui. `loop_mcp.py` sengaja tidak punya perintah patch/push
sama sekali; push dilakukan terpisah sesudah log ARM64 dibaca.
Satu langkah gagal di mana pun = tidak ada patch, tidak ada push,
perbaiki dari log lalu ulang loop dari `cek`.
