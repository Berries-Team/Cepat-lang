# stdlib/situs — backend native Vue-Lang

Permukaan API dituju `masukan <situs>` + `situs::rute_ambil/rute_kirim/
json/teks/html/sesi_buat/csrf_buat/csrf_cek/dengar/terima/kirim_json`.
Fase 1: keep-alive sekuensial `situs_terima_lanjut`,
`situs_minta_tetap`, `situs_kirim_json_tetap/html_tetap/
json_cookie_tetap` (maks 1000 request per koneksi di contoh,
pipelining tidak didukung).
Batas fase 0: compiler 3.2.3 belum mendaftarkan ruang nama `situs::`
(VUE015 nama tidak dikenal), jadi fungsi yang sama tersedia sebagai
`situs_*` lewat `masukan "../../stdlib/situs/situs.vu"` setelah
`masukan <arus> <teks> <mem> <bit> <jaringan> <kripto>`.

Native saja (soket `jaringan`, framing HTTP ketat dari `stdlib/web`),
rahasia backend hanya di memori proses native, sesi acak
`kripto::acak_byte`, CSRF `sha256(sesi:rahasia)` + `banding_aman`.
Modul ini tidak untuk target WASM/web.
Contoh: `contoh/situs_biasa/`.
