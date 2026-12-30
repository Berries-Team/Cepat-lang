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
