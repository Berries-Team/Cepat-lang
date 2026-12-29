#!/bin/sh
# Regresi escape literal teks dan aliasing concat untuk arsitektur host.
set -eu

ROOT="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
cd "$ROOT"

case "$(uname -m)" in
    x86_64|amd64) ARCH="x86_64" ;;
    aarch64|arm64) ARCH="arm64" ;;
    *) echo "arsitektur tidak didukung" >&2; exit 1 ;;
esac

mkdir -p sementara
cp uji/tes_escape_alias_teks.vu sementara/v5_masukan.vu
rm -f sementara/v5_keluaran.elf sementara/tes_escape_alias_out.bin
"bin/vue-elf64-$ARCH" >/dev/null
chmod 700 sementara/v5_keluaran.elf
./sementara/v5_keluaran.elf > sementara/tes_escape_alias_out.bin
printf 'awal\ntengah\takhir\nA\nB\tC\rD\\E"F\000G\nTES_ESCAPE_ALIAS_TEKS:ok\n' > sementara/tes_escape_alias_expected.bin
cmp sementara/tes_escape_alias_expected.bin sementara/tes_escape_alias_out.bin

# Escape tidak dikenal wajib ditolak compiler dan Perify.
printf 'masukan <arus>\nfu() hasil angka {\n    a := "buruk\\q"\n    arus::baris(a)\n    balik 0\n}\n' > sementara/tes_escape_buruk.vu
cp sementara/tes_escape_buruk.vu sementara/v5_masukan.vu
rm -f sementara/v5_keluaran.elf
if "bin/vue-elf64-$ARCH" >/dev/null 2>&1; then
    echo "escape tidak dikenal diterima compiler" >&2
    exit 1
fi
if [ -e sementara/v5_keluaran.elf ]; then
    echo "keluaran tetap dibuat untuk escape tidak dikenal" >&2
    exit 1
fi
if "bin/perify-v3-$ARCH" sementara/tes_escape_buruk.vu >/dev/null 2>&1; then
    echo "escape tidak dikenal diterima Perify" >&2
    exit 1
fi
"bin/perify-v3-$ARCH" uji/tes_escape_alias_teks.vu >/dev/null

rm -f sementara/tes_escape_alias_out.bin sementara/tes_escape_alias_expected.bin sementara/tes_escape_buruk.vu sementara/tes_escape_alias.txt
echo "TES_ESCAPE_ALIAS_TEKS_SH:ok"
