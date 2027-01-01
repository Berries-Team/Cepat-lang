# desimal

Desimal f32 native Vue-Lang, full `.vu`.

- Literal: `1.5`, `0.25`, `.5`, `-1.5`, paling banyak 15 digit berarti.
- Tipe: `desimal` untuk parameter dan hasil fungsi.
- Operator: `+ - * /` antar desimal, perbandingan `< <= > >= == !=`.
- Intrinsik compiler: `desimal::dari_angka`, `ke_angka`, `tambah`,
  `kurang`, `kali`, `bagi`, `akar`, `abs`, `min`, `maks`, `banding`,
  `dari_rasio`, `bit`, `ke_bit`, `neg`.
- Nilai disimpan sebagai pola bit f32 32-bit dalam slot angka.
  `desimal::ke_bit` dan `desimal::bit` membuka pola itu.
- `desimal::banding(a, b)` membalik -1, 0, 1, atau 2 untuk NaN.
- Campuran desimal dan angka bulat ditolak compiler; ubah dengan
  `desimal::dari_angka` atau tulis literal desimal.
- `arus::baris` menolak desimal agar pola bit tidak tercetak
  menyesatkan. Pakai `desimal_cetak` atau `desimal_cetak_digit`
  dari `desimal.vu`, atau `desimal::ke_angka` untuk trunc bulat.
- `desimal_ke_teks(x, digit)` menglem `digit` ke 0..9, mencetak `NaN`
  dan `inf`/`-inf`, menghilangkan tanda pada hasil nol terbulatkan,
  dan memakai notasi eksponen untuk nilai 1000000000000000 ke atas.
- `desimal_pangkat(x, n)` pangkat bulat: `x^0 = 1`, pangkat negatif
  membalik basis, `0` pangkat negatif menghasilkan `inf`, dan luapan
  mengikuti f32 (`inf` atau `0`).
- Batas: literal belum notasi eksponen dan belum f64.
