# Sidik distribusi anti-basi

`bin/sidik-distribusi.txt` mengikat biner toolchain yang
benar-benar dijalankan kode ke satu commit paket yang sama.
Formatnya kunci=nilai ketat versi 1: kunci dobel, asing,
hilang, rusak, versi selain 1, dan rilis tidak cocok ditolak
fail-closed.

## Klaim jujur

Klaimnya **kesinkronan/anti-basi saja, bukan keaslian**.
Manifest dan biner berada di payload yang sama, jadi siapa
pun yang bisa mengganti biner juga bisa mengganti manifest.
Gerbang ini menangkap biner tertinggal dari commit lain,
salinan setengah jadi, korupsi byte, dan campuran
arsitektur/versi — kasus nyata yang pernah terjadi saat
biner ARM64 tertinggal di PR. Tanda tangan kriptografis
ditunda sebagai keputusan produk Gagahs; provenance
workflow (run, artefak, SHA256SUMS) tetap lapisan audit di
GitHub.

## Cakupan manifest

Hanya biner yang benar-benar dijalankan jalur distribusi,
kedua arsitektur:

- `br` (salinan pendamping ARM64 tanpa label yang ikut
  terdistribusi dan disebut README; installer memakai
  `br-<arsitektur>`, tetapi salinan ini tidak dibiarkan di
  luar gerbang), `br-arm64`, `br-cli-arm64`, `br-x86_64`,
  `br-cli-x86_64`
- `vue-elf64-arm64`, `vue-elf64-x86_64` (compiler)
- `perify-v4-arm64`, `perify-v4-x86_64` (Perify)
- `perify-audit-x86_64` (audit; biner ARM64-nya tidak ada,
  jalur audit ARM64 tetap gagal tertutup "belum tersedia"
  dan manifest tidak memuat baris biner yang tidak ada)
- `uji-jalankan-arm64`, `uji-jalankan-x86_64` (runner uji)
- `sumber-elf-arm64`, `sumber-elf-x86_64`, `sumber-perify`
  (sidik sumber kunci sebagai catatan pengikat, bukan bukti
  biner hasil kompilasi sumber itu)

Di luar manifest, dicatat eksplisit: `br-cache-<arch>` dan
`br-diagnostik-<arch>` tidak dijalankan Berries lewat nama
itu (modulnya terkompilasi ke dalam `br`), dan biner alat
dispatch CLI (`br-format-`, `br-lsp-`, `pasang-`, dan
sebagainya) tidak ada di `bin/` sehingga jalurnya sudah
gagal "alat native tidak tersedia". `pasang.vu` adalah
sumber jalur pasang alternatif yang binernya tidak
terdistribusi di `bin/`; gerbang installer resminya adalah
`install.sh`.

## Titik gerbang

- `install.sh`: sebelum cadangan dan salin, memeriksa
  manifest ketat dan sidik biner arsitektur mesin ini.
  Penolakan tidak menyentuh instalasi lama.
- Berries: sebelum memakai compiler, Perify, audit, atau
  runner — di awal `br bangun`, `br jalankan <berkas>.vu`,
  kompilasi cache, guard akar toolchain, audit, dan uji.
  Perintah `br versi` tidak digerbang.
- Pembaca manifest ketat memakai ulang sidik compiler dan
  Perify yang sudah dihitung sekali per proses untuk kunci
  cache, jadi tidak ada hash kedua di jalur bangun.
- Penolakan terjadi sebelum alat dijalankan dan sebelum
  artefak ditulis atau dihapus. Pesan menyebut biner,
  sidik harapan/aktual ringkas 12 heksa, dan perbaikan:
  ambil paket utuh dari satu commit yang sama ke folder
  baru lalu pasang dari sana; jangan menimpa `bin/` satu
  per satu.

Perify yang dibangun ulang karena sumbernya berubah wajib
tetap sinkron manifest; sumber Perify yang berubah
menuntut baris manifest baru dari workflow, bukan biner
diam-diam di luar gerbang. Format
`bin/perify-v4-<arch>.source.sha256` diperbaiki menjadi
hash sumber saja agar cocok dengan pembacanya; payload
segar tidak lagi membangun ulang Perify pada pemakaian
pertama.

## Workflow

Langkah toolchain workflow menghasilkan baris manifest
arsitekturnya dari biner hasil bangun run itu, dan job
`pemeriksa-sidik` gagal bila manifest commit tidak cocok
dengan biner `bin/` commit yang sama atau dengan baris
hasil bangun. Provenance commit/run/artefak dicatat di
pesan commit biner dan badan PR, bukan di manifest, karena
run berubah tiap jalan sedangkan isi biner tidak.
