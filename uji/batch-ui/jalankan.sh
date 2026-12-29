#!/bin/sh
set -eu
ROOT="$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)"
cd "$ROOT"
# Perify selalu lebih dulu dan fail-closed
sh "$ROOT/bin/br-perify-guard.sh" penuh --diam --saran
TEST_DIR="$ROOT/sementara/batch-ui"
rm -rf "$TEST_DIR"
mkdir -p "$TEST_DIR/sementara"
cleanup() {
    rm -f "$TEST_DIR/sementara/v5_masukan.vu" "$TEST_DIR/sementara/v5_keluaran.elf"
    rmdir "$TEST_DIR/sementara" "$TEST_DIR" 2>/dev/null || true
}
trap cleanup EXIT
{
    printf 'masukan <arus>\nmasukan <mem>\nmasukan <teks>\nmasukan <berkas>\nmasukan <bit>\n'
    for source in \
        "$ROOT/stdlib/apk/siklus_hidup.vu" \
        "$ROOT/stdlib/apk/izin_runtime.vu" \
        "$ROOT/stdlib/berry/kanvas_gambar.vu" \
        "$ROOT/arsitek-vu/ui-kit/inti/aplikasi/runtime_core.vu" \
        "$ROOT/stdlib/ui/hit_kotak.vu" \
        "$ROOT/arsitek-vu/ui-kit/inti/aplikasi/component.vu" \
        "$ROOT/arsitek-vu/ui-kit/inti/aplikasi/update.vu" \
        "$ROOT/arsitek-vu/ui-kit/inti/aplikasi/state.vu" \
        "$ROOT/arsitek-vu/ui-kit/inti/aplikasi/renderer.vu" \
        "$ROOT/arsitek-vu/ui-kit/inti/aplikasi/events.vu" \
        "$ROOT/arsitek-vu/ui-kit/inti/aplikasi/input.vu" \
        "$ROOT/arsitek-vu/ui-kit/inti/aplikasi/layout.vu" \
        "$ROOT/arsitek-vu/ui-kit/inti/aplikasi/native_render.vu" \
        "$ROOT/arsitek-vu/ui-kit/inti/aplikasi/android_services.vu" \
        "$ROOT/arsitek-vu/ui-kit/inti/aplikasi/android_surface.vu" \
        "$ROOT/arsitek-vu/ui-kit/inti/aplikasi/widget_system.vu" \
        "$ROOT/arsitek-vu/ui-kit/inti/aplikasi/app_navigation.vu" \
        "$ROOT/arsitek-vu/native/grafis/inti/vgraphics.vu" \
        "$ROOT/arsitek-vu/native/grafis/perangkat_lunak/cpu_backend.vu" \
        "$ROOT/arsitek-vu/native/grafis/inti/render_queue.vu" \
        "$ROOT/stdlib/ui/tata_grid.vu" \
        "$ROOT/stdlib/ui/daftar_gulir.vu" \
        "$ROOT/stdlib/ui/indikator_progres.vu" \
        "$ROOT/stdlib/ui/slider_nilai.vu" \
        "$ROOT/stdlib/ui/stepper_angka.vu" \
        "$ROOT/stdlib/ui/paginasi.vu" \
        "$ROOT/stdlib/apk/izin.vu" \
        "$ROOT/uji/batch-ui/tes_batch_ui_keamanan.vu"
    do
        sed '/^[[:space:]]*masukan[[:space:]]/d' "$source"
        printf '\n'
    done
} > "$TEST_DIR/sementara/v5_masukan.vu"
case "$(uname -m)" in
    x86_64|amd64) COMPILER="$ROOT/bin/vue-elf64-x86_64" ;;
    aarch64|arm64) COMPILER="$ROOT/bin/vue-elf64-arm64" ;;
    *) echo "unsupported architecture: $(uname -m)" >&2; exit 1 ;;
esac
(
    cd "$TEST_DIR"
    "$COMPILER"
    chmod +x sementara/v5_keluaran.elf
    ./sementara/v5_keluaran.elf
)
