# Uji Fase 10 di Termux — baca dulu

Paket kecil ini menguji Cherry fase 10 di HP asli (ARM64): contoh
`game_lengkap_cherry`, fluida native, dan benchmark fluida. Isinya
sumber `.vu` + hasil web yang sudah dibangkitkan; compiler tidak ikut,
jadi `br` yang sudah terpasang di Termux yang dipakai.

## Cara jalan (di Termux, dari home)

```sh
cd ~
unzip -o Cherry-Fase10-Uji-Termux-Kecil.zip -d uji-fase10
cd uji-fase10
br jalankan uji/mcp-fase10/jalankan-uji.vu 2>&1 | tee hasil-uji-fase10.log
```

Folder `uji-fase10` dan Zip-nya tetap ada sesudah uji; `storage`
tidak disentuh. Server uji hanya dengar di `127.0.0.1:18094` selama
beberapa detik lalu dimatikan skrip.

## Yang diuji, berurutan

1. `br versi`
2. `br jalankan uji/tes_cherry_fluida_fase10.vu` — wajib `FLU10_LULUS`
   dan `cek_jumlah 1678083858` (sama persis dengan x86_64).
3. `br jalankan contoh/game_lengkap_cherry/periksa-web.vu ...` —
   wajib `PERIKSA_WEB_LULUS` (magic wasm, host fluida/frame graph,
   WebSocket biner, keyboard).
4. `br jalankan benchmark/cherry-fase10/bench_fluida.vu` — catat
   `fluida_grid_us_per_langkah_20rb`, `pasangan_tetangga` (250418),
   dan taksiran naifnya.
5. `br bangun` di `contoh/game_lengkap_cherry` (`berries.vue` +
   Perify wajib lulus).
6. Server game: `GET /api/sehat` = `{"status":"hidup",...}`,
   `GET /` 200, `GET /utama.wasm` 200 `application/wasm` dengan
   magic `0061736d`.

Akhir wajib `UJI_FASE10_LULUS`. Kalau `UJI_FASE10_GAGAL`, kirim
`hasil-uji-fase10.log` apa adanya — jangan patch/push dulu.

Untuk main gamenya sesudah uji lulus:

```sh
cd ~/uji-fase10/contoh/game_lengkap_cherry
br jalankan server.vu 18094 300 hasil-web
# buka http://127.0.0.1:18094/ di browser HP
```
