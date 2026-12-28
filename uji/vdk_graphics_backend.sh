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
sed '/^\/\/ \[TEST_INCLUDE_GFX\]$/,$d' "$ROOT/uji/vdk/vdk_graphics_backend.vu" > "$OUT"
cat "$ROOT/arsitek-vu/ui-kit/inti/aplikasi/graphics_backend.vu" >> "$OUT"
sed -n '/^\/\/ \[TEST_INCLUDE_GFX\]$/,$p' "$ROOT/uji/vdk/vdk_graphics_backend.vu" | tail -n +2 >> "$OUT"
"$COMP"
chmod +x "$ROOT/sementara/v5_keluaran.elf"
"$ROOT/sementara/v5_keluaran.elf"
