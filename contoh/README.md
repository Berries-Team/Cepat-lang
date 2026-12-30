# contoh

## Terverifikasi jalan (Bagian D, x86_64, Vue-Lang 3.1)

Dikompilasi dengan `bin/vue-elf64-x86_64` dan dijalankan; output teramati:

| Berkas | Output |
| --- | --- |
| `dasar/helo.vu` | `helo` |
| `dasar/fungsi.vu` | `Selamat datang di Vue!` / `halo, dunia!` |
| `dasar/percabangan.vu` | `jalur benar` |
| `dasar/percabangan-tanpa-else.vu` | `lanjut` |
| `dasar/nilai-fungsi.vu` | `dari fungsi` |
| `dasar/mandiri.vu` | `Memulai sistem Arsitek...` / `Selamat datang di Vue!` |
| `dasar/gadai-ubah.vu` | `gadai ubah sudah dikenali` |
| `dasar/gadai-baca-ganda.vu` | `bisa dibaca dua kali` (2×) |
| `dasar/input.vu` (stdin `halo`/`dunia`) | `Kata: halo` / `dunia`, stderr `input diterima` |
| `dasar/tanpa-arus.vu`, `dasar/uji-hitung.vu` | tanpa output, keluar 0 |
| `halo-3.1/` (proyek Berries) | `halo dari Vue-Lang 3.1 (contoh)` / `jumlah 1..5 = 15` |

Catatan jujur: `proyek/main.vu` **gagal** dikompilasi bila disalin apa
adanya ke jalur compiler mentah karena `masukan "apkgokil/anjai.vu"`
dihitung dari akar proyek, bukan folder berkasnya — jangan klaim contoh
itu jalan tanpa jalur proyek yang benar. Contoh lain di bawah belum
dijalankan ulang oleh Bagian D dan tidak diklaim terverifikasi di sini.

Kumpulan contoh program Vue Lang untuk pembelajaran dan pengujian.

Hak cipta kode dan aset dilindungi (C) 2026 Viana Studio — lihat [`COPYRIGHT.md`] di root repositori.

## Subfolder

- [`halo-3.1/`](halo-3.1/README.md) — contoh proyek 3.1 terverifikasi
- [`Dashboard/`](Dashboard/README.md)
- [`bench/`](bench/README.md)
- [`berry_demo/`](berry_demo/README.md)
- [`berry_ui_studio/`](berry_ui_studio/README.md)
- [`berry_vue_demo/`](berry_vue_demo/README.md)
- [`dasar/`](dasar/README.md)
- [`demo_gula_berry/`](demo_gula_berry/README.md)
- [`klien_halo/`](klien_halo/README.md)
- [`mantap/`](mantap/README.md)
- [`preview_berry_shop/`](preview_berry_shop/README.md)
- [`proyek/`](proyek/README.md)
- [`server_halo/`](server_halo/README.md)
- [`template_bot_webhook/`](template_bot_webhook/README.md)
- [`uji_aead/`](uji_aead/README.md)
- [`uji_bit/`](uji_bit/README.md)
- [`uji_chacha20/`](uji_chacha20/README.md)
- [`uji_jabat_tangan_tls13/`](uji_jabat_tangan_tls13/README.md)
- [`uji_jaringan_ekstra/`](uji_jaringan_ekstra/README.md)
- [`uji_jaringan_lanjut/`](uji_jaringan_lanjut/README.md)
- [`uji_jaringan_lengkap/`](uji_jaringan_lengkap/README.md)
- [`uji_mem/`](uji_mem/README.md)
- [`uji_poly1305/`](uji_poly1305/README.md)
- [`uji_selesai_tls13/`](uji_selesai_tls13/README.md)
- [`uji_sesi_tls13/`](uji_sesi_tls13/README.md)
- [`uji_sys/`](uji_sys/README.md)
- [`uji_tls13_kunci/`](uji_tls13_kunci/README.md)
- [`uji_tls_hkdf/`](uji_tls_hkdf/README.md)
- [`uji_udp_dns/`](uji_udp_dns/README.md)
- [`uji_vue17_empat_pilar/`](uji_vue17_empat_pilar/README.md)
- [`uji_vue18_empat_pilar/`](uji_vue18_empat_pilar/README.md)
- [`uji_vue19_empat_pilar/`](uji_vue19_empat_pilar/README.md)
- [`uji_vue20_empat_pilar/`](uji_vue20_empat_pilar/README.md)
- [`uji_vue21_empat_pilar/`](uji_vue21_empat_pilar/README.md)
- [`uji_vue22_empat_pilar/`](uji_vue22_empat_pilar/README.md)
- [`uji_vue23_empat_pilar/`](uji_vue23_empat_pilar/README.md)
- [`uji_vue27_0_0_0_36_sistem/`](uji_vue27_0_0_0_36_sistem/README.md)
- [`uji_vue27_0_0_0_37_sistem/`](uji_vue27_0_0_0_37_sistem/README.md)
- [`uji_vue27_0_0_0_38_sistem/`](uji_vue27_0_0_0_38_sistem/README.md)
- [`uji_vue27_0_0_0_39_sistem/`](uji_vue27_0_0_0_39_sistem/README.md)
- [`uji_vue27_0_0_0_40_sistem/`](uji_vue27_0_0_0_40_sistem/README.md)
- [`uji_vue27_0_0_0_41_sistem/`](uji_vue27_0_0_0_41_sistem/README.md)
- [`uji_vue27_0_0_0_42_sistem/`](uji_vue27_0_0_0_42_sistem/README.md)
- [`uji_vue27_0_0_0_43_sistem/`](uji_vue27_0_0_0_43_sistem/README.md)
- [`uji_vue27_0_0_0_44_ui/`](uji_vue27_0_0_0_44_ui/README.md)
- [`uji_vue27_0_0_0_45_berry_ios/`](uji_vue27_0_0_0_45_berry_ios/README.md)
- [`uji_vue27_0_0_0_46_berry_vdk/`](uji_vue27_0_0_0_46_berry_vdk/README.md)
- [`uji_x25519/`](uji_x25519/README.md)
- [`ws_chat/`](ws_chat/README.md)
- [`ws_halo/`](ws_halo/README.md)
