# contoh/macos-halo

Proyek Vue-Lang target macOS fase 13. `backend "macho"` di
`berries.vue` membuat Berries membangun Mach-O 64 bit untuk
Apple Silicon ARM64 dan Intel x86_64 sekaligus
(`arsitektur "ganda"`), dengan Perify yang sama persis seperti
target ELF: `br bangun` wajib di direktori proyek ber-`berries.vue`
dan ditolak tanpa berkas itu, sumber yang ditolak Perify tetap
ditolak di jalur macOS, dan cache tidak mencampur artefak
antar-sasaran (`macho-arm64`, `macho-x86_64`, `elf64-<host>`).

```sh
cd contoh/macos-halo
br bangun   # hasil/app-arm64 + hasil/app-x86_64 (Mach-O)
```

Biner Mach-O tidak dijalankan di host Linux/Termux; `br jalankan`
memberi info, bukan mencoba mengeksekusinya. Di Mac, jalankan
biner sesuai arsitektur:

```sh
./hasil/app-arm64    # Apple Silicon
./hasil/app-x86_64   # Intel
```

Keluaran yang diharapkan:

```text
halo dari Vue-Lang 3.1 (contoh)
jumlah 1..5 = 15
```

Batas jujur fase 13: backend macho memakai subset compiler
`arsitek-vu/macho-alat.vu` (fungsi, variabel angka/teks,
perulangan, percabangan, rekursi, `arus::baris`/`arus::cetak`,
satu halaman `__TEXT`). Konstruksi di luar subset ditolak
fail-closed dengan alasan jelas, bukan diam-diam jadi ELF.
Runtime macOS penuh (berkas, jaringan, TLS, thread Darwin) dan
`br` yang jalan di Mac belum ada; itu pekerjaan fase berikutnya.
