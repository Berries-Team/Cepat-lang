# Benchmark fase 12 — bahasa inti + fondasi Mach-O macOS

Sesi sama 2027-01-01, sandbox x86_64 (host bersama, CPU dipin
taskset -c 2 untuk kompilasi/fib) lawan pohon pra-fase 12
(`vue-lang-cepat`, head `a5503721…`). Urutan selang-seling
dibalik tiap repetisi, median yang dipakai. Angka tanpa
pembanding tidak diklaim.

## Area fokus: waktu kompilasi program besar

Program bangkitan: N fungsi kecil, tiap fungsi alokasi larik,
akses larik (cek batas), bagi dan modulo. Compiler pohon
masing-masing membaca `sementara/v5_masukan.vu` yang sama.

| Input | Pra-fase 12 median | Fase 12 median | Rasio |
|---|---:|---:|---:|
| 400 fungsi, 7 repetisi | 1,262 dtk | 0,083 dtk | 15,17x |
| 600 fungsi, 5 repetisi | 2,002 dtk | 0,134 dtk | 14,98x |

Rasio min lawan min 600 fungsi 8,32x, tetap di atas gerbang
5x. ELF hasil 600 fungsi: 434.432 byte pra-fase 12 lawan
262.212 byte fase 12 (trap bersama rel32, bukan blok trap
disisipkan di tiap akses). Di 800 fungsi compiler pra-fase 12
segfault (RSS teramati sampai sekitar 2 GiB) sedangkan fase 12
selesai 0,19–0,52 dtk; angka 800 fungsi tidak dipakai sebagai
rasio karena pembandingnya crash. Self-host compiler x86_64
fase 12 fixed-point: hasil kompilasi `arsitek-vu/elf-x86_64.vu`
SHA-256 sama persis `bin/vue-elf64-x86_64`
(`752dc094…`), 0,246 dtk.

Penyebab: kompaksi prolog dan geser posisi call/relokasi kini
di tempat, bukan menyalin seluruh buffer kode/daftar posisi
pada setiap fungsi (kuadratik + arena teks bump tidak
membebaskan salinan lama). Cek batas, pesan galat, dan Perify
tidak dilonggarkan: trap indeks/bagi nol/ukuran larik tetap
`GALAT: …!` exit 1, teruji.

## Matriks (baru)

`stdlib/matriks.vu`: kernel i32 vektor i32x4 (SSE x86_64,
NEON ARM64) urutan i-k-j + jalur umum larik angka, argumen
tidak sah dan alias C=A/C=B ditolak fail-closed.
`uji/tes_matriks_fase12.vu` hijau sandbox dan Termux ARM64
asli (keluaran 0). Bench n=128, terbaik putaran internal,
cek hasil sama 25162499 di kedua jalur dan kedua mesin:

| Mesin | Vektor | Angka umum | Rasio |
|---|---:|---:|---:|
| Sandbox x86_64 | 4,003 ms | 13,069 ms | 3,26x |
| Termux ARM64 asli | 3,556 ms | 9,237 ms | 2,60x |

Rasio matriks di bawah 5x, dicatat apa adanya; gerbang fokus
fase ini lulus lewat waktu kompilasi di atas, bukan matriks.

## Paritas area lain

fib35 (`benchmark/fib.vu`, hasil 9227465 kedua compiler):
median 148,3 ms pra-fase 12 lawan 159,2 ms fase 12, rasio
0,931x pada host bersama yang berisik — paritas dalam derau,
bukan klaim lebih cepat. Regresi sandbox hijau:
`tes_codegen_cepat`, `tes_modul_koleksi`, allocator cache
sesuai `.expected` lewat compiler langsung (Perify memang
menolak tes double-free itu). Termux ARM64 asli via MCP:
tes matriks 0, penulis Mach-O `MACHO:ok`, fib 9227465,
tes codegen ekor keluaran sama sandbox.

## macOS (fondasi, angka dasar pertama tercatat)

`arsitek-vu/macho.vu` full .vu menulis Mach-O 64-bit
MH_EXECUTE LC_MAIN Apple Silicon ARM64 dan Intel x86_64
dengan tanda tangan ad-hoc (SuperBlob + CodeDirectory
0x20400 + Requirements + CMS kosong, SHA-256 per halaman)
tanpa codesign eksternal. Empat biner uji di `uji/macos/`
(halo + fib20 tiap arsitektur). Hash keempatnya identik
dihasilkan dari sandbox x86_64 dan Termux ARM64 asli.
Validasi lokal: header/load command diperiksa, hash halaman
tanda tangan cocok, kode ARM64 diemulasi subset (halo dan
fib 6765), kode x86_64 didisassembly. Bukti Mac asli: GitHub
Actions `macos-latest` run 53015071558 hijau
(`.github/workflows/macos-fase12.yml`), runner
macos-26-arm64 macOS 26.7.3. `codesign --verify` keempat
biner: valid on disk, satisfies its Designated Requirement,
Signature=adhoc. Native ARM64: halo mencetak
`Halo dari Vue-Lang di macOS!`, fib mencetak 6765. Angka
dasar pertama: fib20 native 200x 640,9 ms total, 3,204 ms/run
termasuk startup proses. Biner Intel x86_64 jalan lewat
Rosetta (halo + 6765), itu hanya bukti jalan, bukan benchmark
native Intel. Belum ada klaim 5x macOS. Catatan workflow:
repo ini git SHA-256 sehingga actions/checkout gagal fetch
di runner SHA-1; workflow mengunduh biner uji dari raw main.
Runtime macOS penuh (mmap, berkas, jaringan, thread Darwin)
belum ada, pekerjaan fase berikutnya.

Celah paritas ditemukan fase ini: membaca `teks::panjang` di
tengah rantai konkatenasi yang sama memberi panjang berbeda
di x86_64 dan ARM64; penulis Mach-O menghitung disp di
pernyataan terpisah. Perilaku compilernya sendiri belum
diselaraskan.
