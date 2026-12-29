#!/bin/sh
# Pemasang native ARM64 satu klik untuk Vue-Lang Berry 49-Event + Perify v4 + br-cli
set -eu

ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

for _d in sementara bin; do
    if [ -L "$_d" ]; then
        echo "x gagal direktori tidak boleh symlink: $_d" >&2
        exit 1
    fi
done
mkdir -p sementara bin
chmod 700 sementara || exit 1
for _tetap in sementara/v5_masukan.vu sementara/v5_keluaran.elf sementara/berry_out.vu; do
    if [ -L "$_tetap" ]; then
        echo "x gagal berkas sementara tidak boleh symlink: $_tetap" >&2
        exit 1
    fi
done

if [ ! -x "bin/vue-elf64-arm64" ]; then
    echo "x gagal bin/vue-elf64-arm64 tidak ditemukan" >&2
    exit 1
fi

chmod 700 bin/br bin/br-pipeline.sh bin/br-perify-guard.sh tools/berries_pkg/br_pkg.sh

bangun_satu() {
    _src="$1"
    _dst="$2"
    if [ -L "$_src" ] || [ -L "$_dst" ]; then
        echo "x gagal sumber/tujuan tidak boleh symlink: $_src $_dst" >&2
        exit 1
    fi
    # Perify wajib sebelum kompilasi bila biner Perify sudah tersedia
    # (bootstrap perify-v3.vu sendiri adalah pengecualian yang dicatat).
    if [ -x bin/perify-v3-arm64 ] && [ "$_src" != "arsitek-vu/perify-v3.vu" ]; then
        ./bin/perify-v3-arm64 "$_src" >/dev/null || { echo "x gagal ditolak Perify: $_src" >&2; exit 1; }
    fi
    _src_sha="$(sha256sum "$_src" | awk '{print $1}')"
    cp -f "$_src" sementara/v5_masukan.vu
    if [ "$(sha256sum sementara/v5_masukan.vu | awk '{print $1}')" != "$_src_sha" ]; then
        echo "x gagal isi sumber berubah setelah Perify: $_src" >&2
        exit 1
    fi
    rm -f sementara/v5_keluaran.elf
    ./bin/vue-elf64-arm64
    if [ ! -f sementara/v5_keluaran.elf ] || [ -L sementara/v5_keluaran.elf ]; then
        echo "x gagal keluaran kompilasi tidak valid: $_src" >&2
        exit 1
    fi
    mv -f sementara/v5_keluaran.elf "$_dst"
    chmod 700 "$_dst"
    echo "OK $_dst"
}

bangun_satu "arsitek-vu/perify-v3.vu" "bin/perify-v3-arm64"
bangun_satu "arsitek-vu/br-cli.vu" "bin/br-cli-arm64"
bangun_satu "arsitek-vu/berry-desugar.vu" "bin/berry-desugar-arm64"

echo "=== Uji singkat ARM64 ==="
./bin/perify-v3-arm64 --bebas
./bin/perify-v3-arm64 arsitek-vu/br-cli.vu
./bin/perify-v3-arm64 arsitek-vu/berry-desugar.vu
./bin/br-cli-arm64 versi
./bin/berry-desugar-arm64 contoh/beranda_berry.vu
./bin/perify-v3-arm64 sementara/berry_out.vu >/dev/null || { echo "x gagal berry_out ditolak Perify" >&2; exit 1; }
_berry_sha="$(sha256sum sementara/berry_out.vu | awk '{print $1}')"
cp -f sementara/berry_out.vu sementara/v5_masukan.vu
if [ "$(sha256sum sementara/v5_masukan.vu | awk '{print $1}')" != "$_berry_sha" ]; then
    echo "x gagal isi berry_out berubah setelah Perify" >&2
    exit 1
fi
rm -f sementara/v5_keluaran.elf
./bin/vue-elf64-arm64
if [ ! -f sementara/v5_keluaran.elf ] || [ -L sementara/v5_keluaran.elf ]; then
    echo "x gagal keluaran kompilasi berry_out tidak valid" >&2
    exit 1
fi
chmod 700 sementara/v5_keluaran.elf
./sementara/v5_keluaran.elf
echo "=== SEMUA SELESAI ==="
