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
sed '/^\/\/ \[TEST_INCLUDE_VULKAN\]$/,$d' "$ROOT/uji/vdk/vdk_vulkan_api.vu" > "$OUT"
cat "$ROOT/stdlib/vulkan.vu" >> "$OUT"
sed -n '/^\/\/ \[TEST_INCLUDE_VULKAN\]$/,$p' "$ROOT/uji/vdk/vdk_vulkan_api.vu" | tail -n +2 >> "$OUT"
"$COMP"
chmod +x "$ROOT/sementara/v5_keluaran.elf"
"$ROOT/sementara/v5_keluaran.elf"
