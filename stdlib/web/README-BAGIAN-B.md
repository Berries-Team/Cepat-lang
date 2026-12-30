# Web full Vue — Vue-Lang 3.0 Bagian B

`vue_web.vu`: pemakai menulis komponen Vue, tanpa menulis HTML/CSS/JS.

- Komponen: judul, paragraf, wadah, seksi, utama, kartu, lencana,
  tautan, gambar, daftar, tabel. Teks daun selalu di-escape; tidak ada
  API HTML mentah. Isi wadah/kartu adalah hasil komponen lain.
- Gaya: `web3_gaya_daftar` dengan properti Vue (warna, latar, bantalan,
  radius, rata, lebar-maks, dst) dan nilai tervalidasi; CSS dihasilkan.
- Routing: pola `/pengguna/:id` dan `/berkas/*` (`web3_rute_cocok`,
  `web3_rute_param`).
- Formulir: `web3_formulir` + token CSRF, masukan/area teks/pilihan,
  parse body urlencoded, validasi wajib/email/angka di server.
- SSR: `web3_halaman` menghasilkan dokumen lengkap dengan CSP ketat;
  runtime reaktif disajikan dari `/_vue3/runtime.js` (script-src 'self').
- Reaktivitas: `web3_keadaan_angka` + `web3_tombol_aksi`
  (tambah/kurang/alih/atur) dijalankan runtime yang dihasilkan pustaka.

Contoh jalan: `contoh/web_vue/server.vu` (rute `/`, `/pengguna/:id`,
`/formulir` GET/POST, `/_vue3/runtime.js`).
