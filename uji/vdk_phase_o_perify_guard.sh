#!/bin/sh
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ARCH="$(uname -m)"
mkdir -p "$ROOT/sementara"
case "$ARCH" in
    aarch64|arm64) COMP="$ROOT/bin/vue-elf64-arm64" ;;
    *) COMP="$ROOT/bin/vue-elf64-x86_64" ;;
esac
OUT="$ROOT/sementara/v5_masukan.vu"
sed '/^\/\/ \[TEST_INCLUDE_PO\]$/,$d' "$ROOT/uji/vdk/vdk_phase_o_perify_guard.vu" > "$OUT"
cat "$ROOT/arsitek-vu/native/grafis/inti/vdk_perify_guard.vu" >> "$OUT"
sed -n '/^\/\/ \[TEST_INCLUDE_PO\]$/,$p' "$ROOT/uji/vdk/vdk_phase_o_perify_guard.vu" | tail -n +2 >> "$OUT"
"$COMP"
chmod +x "$ROOT/sementara/v5_keluaran.elf"
"$ROOT/sementara/v5_keluaran.elf"
