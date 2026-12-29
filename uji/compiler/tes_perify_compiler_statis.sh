#!/bin/sh
# Regresi statis Perify/compiler (K-01/K-02/K-08, T-05/T-06/T-07/T-08).
# Tidak menjalankan biner arsip; hanya memeriksa pola sumber + sintaks shell.
set -u
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT" || exit 1
GAGAL=0
cek_ada() { grep -q "$2" "$1" || { echo "FAIL: $3"; GAGAL=1; }; }
cek_tidak() { grep -q "$2" "$1" && { echo "FAIL: $3"; GAGAL=1; }; }

# K-02: tidak ada bypass nama file / sanitizer komentar
cek_tidak arsitek-vu/perify-v3.vu 'self_scan' "bypass nama perify-v3.vu masih ada"
cek_ada arsitek-vu/perify-v3.vu 'sanitizer_nyata' "sanitizer harus definisi nyata"
cek_ada arsitek-vu/perify-v3.vu 'normalisasi_perintah' "normalisasi escape perintah"
cek_ada arsitek-vu/perify-sec.vu 'SYS-03' "jalankan multi-baris fail-closed"
# K-01: guard wajib, hash terikat, perify tiap uji, arch fail-closed
cek_ada bin/br-pipeline.sh 'Perify guard tidak tersedia' "pipeline fail-open guard"
cek_ada bin/br-pipeline.sh '_perify_satu' "hash Perify tidak terikat"
cek_ada bin/br-pipeline.sh 'Perify guard penuh di awal pipeline' "uji tanpa Perify"
cek_ada bin/br-perify-guard.sh 'arsitektur tidak dikenal' "guard arch fallback"
cek_ada arsitek-vu/br-cli.vu "perintah_p :=" "br-cli Perify tanpa target"
# K-08: escaping + allowlist
cek_ada arsitek-vu/transpiler.vu 'escape_cpp_teks' "transpiler string mentah"
cek_ada arsitek-vu/transpiler.vu 'TRANSPILE:galat' "transpiler fail-closed"
cek_ada arsitek-vu/berry-desugar.vu 'handler_sah' "handler desugar mentah"
cek_ada arsitek-vu/berry-desugar.vu 'masukan_sah' "masukan desugar mentah"
# T-05/T-06: encoding + batas
cek_ada arsitek-vu/elf-arm64.vu 'cek_jarak_bcond' "branch ARM64 membungkus"
cek_ada arsitek-vu/elf-arm64.vu 'slot > 4095' "slot ARM64 membungkus"
cek_ada arsitek-vu/elf-arm64.vu 'd >= 24' "stack kontrol ARM64 senyap"
cek_ada arsitek-vu/elf-arm64.vu 'kedalaman kurung' "rekursi parser ARM64"
cek_ada arsitek-vu/elf-x86_64.vu 'kedalaman kurung' "rekursi parser x86"
# T-07/T-08: heap/file
cek_ada arsitek-vu/elf-x86_64.vu '1048610' "MAP_FIXED masih dipakai (harus NOREPLACE)"
cek_ada arsitek-vu/elf-x86_64.vu 'emit_cek_mmap_rax' "mmap x86 tidak dicek"
cek_ada arsitek-vu/elf-arm64.vu 'emit_baca_fd_ke_heap' "baca file ARM64 sekali/terpotong"
for f in bin/br-pipeline.sh bin/br-perify-guard.sh tools/berries_pkg/br_pkg.sh; do
    sh -n "$f" || { echo "FAIL: sintaks $f"; GAGAL=1; }
done
if [ "$GAGAL" -eq 0 ]; then echo "OK: perify-compiler statis"; fi
exit "$GAGAL"
