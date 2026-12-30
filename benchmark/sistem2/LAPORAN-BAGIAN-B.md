# Bagian B Cherry fase0 — audit celah + optimasi mentah (sistem2)

Kerja hanya di `vue-lang-cherry-fase0-sistem2` (salinan fase0). Implementasi
native `.vu` saja; pembanding eksternal (python3/zlib/hashlib/gzip/sqlite3
host) hanya alat ukur di luar paket, bukan sumber/paket. Tepat 1
`install.sh` (yang lama, tidak diubah). Tidak push, tidak package.
Perify: semua jalan lewat `./bin/br-x86_64 jalankan` (fail-closed).

Host ukur: x86_64 AMD EPYC, CPU bersama/throttle — angka sesudah median
3x gerbang; item besar (gzip_buka, sqlite_simpan) varians tinggi karena
keadaan heap runtime + throttle, lihat batas.

## Gerbang: `benchmark/sistem2/gerbang_b.vu` (native .vu, checksum tiap jalur)

| jalur | sebelum | sesudah (median) | rasio |
|---|---:|---:|---:|
| crc32 256k x10 | 412,7 ms | 6,5 ms | 63x |
| fnv1a 256k x10 | 16,1 ms | 7,1 ms | 2,3x |
| murmur 256k x10 | 187,4 ms | 10,2 ms | 18x |
| base64 256k x10 | 106,0 ms | 12,6 ms | 8,4x |
| ws_mask 256k x10 | 72,6 ms | 0,74 ms | 99x |
| sha256 64k x20 | 325,8 ms | 54,8 ms | 5,9x |
| sha256 64b x200 | 3,0 ms | 1,14 ms | 2,6x |
| chacha blok x20000 | 205,7 ms | 44,8 ms | 4,6x |
| pd3 byte+jadi_teks 256k | 71,0 ms | 11,6 ms | 6,1x |
| unicode sah 256k x10 | 20,7 ms | 7,1 ms | 2,9x |
| json urai 2000 kunci x20 | 1064,7 ms | 13,0 ms | 82x |
| json ambil akhir x500 | 11123 ms | 21,8 ms | 510x |
| http framing+header64 x2000 | 151,8 ms | 90,8 ms | 1,7x |
| http urldecode 80k x20 | 99,5 ms | 59,1 ms | 1,7x |
| regex buat+cocok x200 | 63,6 ms | 23,0 ms | 2,8x |
| regex cari 64k x20 | 28,6 ms | 7,0 ms | 4,1x |
| regex kelas 1k x200 | 6,2 ms* | 11,8 ms | *sebelum salah: anggaran habis, cek=-109; sesudah cek=200 benar |
| gzip sandi 147k x10 | 229,9 ms | 49,9 ms | 4,6x |
| gzip buka x10 | 485,3 ms | 103 ms (61–152) | 4,7x |
| sqlite sisip 3000 | 100,2 ms | 10,9 ms | 9,2x |
| sqlite pindai 3000 | 449,5 ms | 7,1 ms | 63x |
| sqlite simpan 3000 x5 | 9111 ms | 311 ms (sendirian ~42 ms) | 29x |

Jalur tambahan diukur terpisah sebelum/sesudah:
sha512 64k x20 350,7→33,6 ms (10,4x, checksum sama), sha384
356,4→33,8 ms, aead_xor 64k x10 54,0→23,5 ms.

Pembanding host (C-backed, hanya alat ukur, bukan target bahasa):
crc32 ~0 ms, sha256 64k x20 ~1 ms, base64 ~5 ms, json urai x20 ~6 ms,
gzip sandi x10 ~58 ms (hasil 501 B vs Vue 1624 B: Huffman dinamis belum
di penyandi), gzip buka ~1 ms, regex cari ~0 ms, sqlite sisip ~13 ms.
Vue masih jauh di kripto/hash mentah dan jadi_teks; menang/nyaris di
gzip sandi dan sqlite sisip/pindai subset ini.

## Celah ditemukan + diperbaiki

1. `json_penuh/toml_subset/yaml_subset` impor `stdlib/data/...` tidak
   resolve relatif — modul gagal diimpor langsung (graf ditolak Perify).
   Diperbaiki ke relatif sefolder.
2. Murmur3 lama salah algoritma (per-byte, bukan blok 4 byte) — nilai
   hash berubah, sekarang MurmurHash3 x86_32 asli (vektor uji lolos).
3. `crc32_cepat` tidak cepat: bitwise 8 putaran/byte — slice-by-4 tabel.
4. Regex anggaran langkah sekali pakai seumur handle (pencarian kedua
   ikut gagal -2) — reset per `rx3_cari`, batas tersimpan terpisah.
5. JSON O(n²): tambah_anak jalan ke ekor, ambil = anak(i)+alokasi kunci
   per anak, tulis = anak(i); arena simpul 80x ukuran masukan.
6. SQLite O(n²): baris_ke pindai dari awal per sel (simpan/pindai);
   `sql3_tabel_alamat` tanpa batas indeks (baca mem liar).
7. Kompresi decode Huffman scan linear 288 simbol per bit; hasil
   `kz3_huffman_buat` diabaikan pemanggil (tabel rusak lolos).
8. `pd3_tambah_byte` cek berlapis per byte; `pd3_tambah_angka` alokasi
   penyangga per panggilan.

## Optimasi mentah per file

- `sistem/penyangga_dinamis.vu`: fast-path tambah_byte/u64le, salin u64,
  tambah_angka tanpa alokasi, jadi_teks unroll8, helper salin/atur_panjang.
- `sistem/crc32_cepat.vu`: slice-by-4 + `crc32_hitung_teks`.
- `sistem/murmur3_32.vu`: blok u32 asli. `fnv1a_64.vu`: unroll4 (isi
  tetap FNV-1a 32-bit, nama file lama). `base64_murni.vu`: tabel+pack
  u32. `heks_murni.vu`: inline+pack u32. `pencari_bita.vu`: SWAR u64.
- `kripto/hkdf_sha256.vu`: rotate inline, ch/maj hemat, blok langsung
  tanpa salin, K pasangan u64, nolkan u64. `chacha20.vu`: rotl inline,
  salin state u64. `sha512.vu`: kompres kata 64-bit native (layout
  state/K hi-lo lama dipertahankan), `sha384.vu` blok langsung.
  `aead_chacha_poly.vu`: xor stream u64, nolkan u64.
- `data/kompresi.vu`: Huffman kanonis counts+simbol terurut, bit-reader
  lokal, salin match bulk, CRC tabel dari buffer, tolak kandidat LZ
  cepat, cek hasil huffman_buat + over-subscribed ditolak.
- `data/regex.vu`: anggaran reset, prefilter literal pertama + jangkar,
  kelas early-break, VM tanpa panjang ulang, nol handle u64.
- `data/json_penuh.vu`: ekor anak O(1), ambil sekali jalan banding
  mentah (fallback escape), tulis rantai saudara + mentah tanpa escape,
  arena tumbuh dari 512 simpul, buka_escape jalur tanpa escape.
- `data/sqlite_dasar.vu`: cache posisi baris sekuensial, header baris
  u64le, cache jumlah kolom, scratch kepala/isi/record per tabel,
  record tanpa teks perantara, batas indeks tabel.
- `data/unicode.vu`: ASCII inline di sah/hitung.
- `web/http.vu`: framing satu lintasan per baris header, dispatch nama
  by panjang, scan spasi gabung, urldecode run-copy hybrid.
- `jaringan/ws_mask_xor.vu`: pola mask u64.

Baru: `benchmark/sistem2/gerbang_b.vu`, `benchmark/sistem2/uji_sistem2.vu`
(regresi + vektor), laporan ini. Fixture uji di `sementara/` (bukan paket).

## Verifikasi

- `uji_sistem2.vu`: UJI_SISTEM2_OK (crc/murmur/sha256/base64/pd3/gzip
  putaran+dinamis luar/regex anggaran ulang/json tulis+kunci escape/
  http negatif framing/ws mask/sqlite simpan-buka-SQL).
- Uji lama Bagian B: b1 48/48, b2 26/26, b3 27/27 BAGIAN_B_OK;
  DB hasil dibuka sqlite3 host (302 baris), gzip hasil dibuka gzip host.
- Gerbang 3x selesai, checksum sama kecuali murmur (algoritma diperbaiki)
  dan regex cari/kelas (sebelum anggaran habis, sesudah benar).

## Batas jujur

- Hanya teruji host x86_64 ini; ARM64/Termux asli belum — salin/xor u64
  tak sejajar dan SWAR perlu uji perangkat asli sebelum klaim hijau.
- `pd3_jadi_teks` mendominasi gzip_buka (~58 dari ~68 ms sendirian) dan
  sqlite_simpan: tidak ada intrinsic teks-dari-mem (`teks::` hanya
  panjang/byte_di/potong/dari_byte) — perlu jalur compiler (Bagian A),
  bukan diakali di stdlib. Keadaan heap runtime membuat simpan di dalam
  gerbang ~311 ms vs ~42 ms sendirian.
- Penyandi gzip masih Huffman tetap (1624 B vs 501 B pembanding);
  regex masih backtracking rekursif (anggaran anti-ReDoS tetap);
  http framing/ambil masih scan byte teks; sha256/chacha masih ~10x
  pembanding C (tanpa SHA-NI/SIMD dari .vu).
- FNV file bernama 64 tetapi isi 32-bit (dipertahankan kompatibilitas).
