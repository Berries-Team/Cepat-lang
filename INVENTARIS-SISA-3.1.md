# Inventaris Sisa Non-Vue 3.1 FULL VUE — hasil integrasi

Paket inti Vue-Lang 3.1 berisi **0 berkas sumber** berekstensi
`.sh`, `.py`, `.c`, `.cpp`, `.h`, `.js`, `.ts`, `.html`, `.css`,
`.hex`, dan `.pyc`, dan 0 wrapper bahasa lain di jalur resmi.
Semua alat resmi adalah sumber `.vu` + biner native per arsitektur
di `bin/`. Audit Perify (`bin/perify-audit-<arch> penuh --saran`)
menolak berkas mentah berekstensi tersebut dengan daftar izin
kosong, dan Perify v4 menolak target sumber bahasa lain.

## Di luar paket inti (sengaja)

| Berkas | Alasan |
| --- | --- |
| Ekstensi VSCode (JavaScript) | Host VSCode mewajibkan JS/TS; hidup sebagai paket terpisah. Server LSP-nya `.vu` native (`br lsp`). |
| Emulator ARM64 host `armrun.py` (Unicorn) | Alat host pengembangan x86_64 untuk cross-compile/uji ARM64; tidak ikut terpasang. Jalur resmi memakai `VUE_ARMRUN`/`VUE_ARM_PYTHON` bila host menyediakannya, selain itu fail-closed/lewati tercatat. |
| Pembanding benchmark C | Digenerate runtime oleh `benchmark/ukur.vu` ke `sementara/`, bukan sumber paket. |

## Bukan kode alat

Biner ELF di `bin/` dan `hasil/`, aset `.svg`/`.png`/`.otf`,
shader GPU `.frag`/`.vert` (bahasa shader perangkat keras),
`AndroidManifest.xml`, konfigurasi `.conf`/`.json`/`.vue`,
data `.csv`/`.pem`/`.expected`/`.vfx`, dan blueprint `.b` adalah
biner/aset/data/konfigurasi, bukan sumber alat bahasa lain.

Folder dan manifest `seed` lama dihapus; bootstrap hanya sumber
`.vu` dan biner native compiler Vue per arsitektur dengan
self-host fixed-point.
