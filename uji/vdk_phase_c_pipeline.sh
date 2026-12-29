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
sed '/^\/\/ \[TEST_INCLUDE_PC\]$/,$d' "$ROOT/uji/vdk/vdk_phase_c_pipeline.vu" > "$OUT"
cat "$ROOT/arsitek-vu/native/grafis/inti/vgraphics.vu" >> "$OUT"
cat "$ROOT/arsitek-vu/native/grafis/perangkat_lunak/cpu_backend.vu" >> "$OUT"
cat "$ROOT/arsitek-vu/native/grafis/inti/render_queue.vu" >> "$OUT"
cat "$ROOT/arsitek-vu/native/grafis/gles/egl_dyn_bind.vu" >> "$OUT"
sed -n '/^\/\/ \[TEST_INCLUDE_PC\]$/,$p' "$ROOT/uji/vdk/vdk_phase_c_pipeline.vu" | tail -n +2 >> "$OUT"
"$COMP"
chmod +x "$ROOT/sementara/v5_keluaran.elf"
"$ROOT/sementara/v5_keluaran.elf"
