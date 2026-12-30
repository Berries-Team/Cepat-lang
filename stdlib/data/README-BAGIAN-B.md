# stdlib/data — Vue-Lang 3.0 Bagian B

Modul baru (impor lewat `masukan "..."` relatif, resolver Berries):

- `json_penuh.vu` — JSON ketat DOM arena: objek/larik/teks/angka/bool/null,
  escape termasuk surrogate pair, kedalaman maks 128, tulis ulang kanonis.
  Angka sebagai bulat terpotong (`j3_angka`) dan milli (`j3_angka_milli`).
- `toml_subset.vu` + `peta_konfig.vu` — subset TOML jujur: seksi, kunci
  bertitik, teks dasar/literal, angka desimal/heks/oktal/biner, bool,
  larik skalar satu baris. Inline table, tanggal, float, teks multilinea
  dan kunci ganda ditolak.
- `yaml_subset.vu` — subset YAML jujur: peta indentasi 2 spasi maks tiga
  tingkat, daftar skalar, skalar polos/berkutip, angka, bool, null.
  Tab, jangkar, alias, tag, blok literal, flow dan kunci ganda ditolak.
- `regex.vu` — regex byte: literal, titik, kelas, jangkar, grup tangkap,
  alternasi, `* + ? {m,n}`, `\d\w\s` dan negasinya. Anggaran langkah
  anti-ReDoS (kode -2). Tanpa backreference/lookaround/lazy.
- `kompresi.vu` — gzip/DEFLATE asli: sandi LZ77 + Huffman tetap, buka
  blok tersimpan/tetap/dinamis, periksa CRC32 dan ISIZE. Batas 16 MiB.
- `sqlite_dasar.vu` — format berkas SQLite asli halaman 4096, btree
  interior dan overflow; nilai teks/angka/null. SQL dasar: CREATE TABLE,
  INSERT INTO ... VALUES, SELECT ... FROM ... WHERE satu perbandingan.
  Tanpa indeks/view/trigger/WAL/transaksi bersama.
- `unicode.vu` — UTF-8 ketat (tolak overlong/surrogate/>U+10FFFF),
  hitung/potong per titik kode, besar/kecil ASCII+Latin, lebar perkiraan.
- `tanggal.vu` — tanggal sipil Gregorian, epoch UTC, ISO 8601 tanggal.
  Tanpa zona waktu dan detik kabisat.

Semua handle dimiliki pemakai dan wajib dibebaskan (0 GC). Modul yang
memakai penyangga dinamis mengimpor `../sistem/penyangga_dinamis.vu`.
