#!/bin/sh
# Regresi Perify memori jalur B 2.1.6: fixture negatif wajib ditolak dan
# fixture positif wajib lolos, di Perify native maupun audit Python.
# Test lama yang dulu ditolak false-positive juga wajib hijau per-file.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 1
ARCH="$(uname -m)"
case "$ARCH" in
    aarch64|arm64) PERIFY="$ROOT/bin/perify-v3-arm64" ;;
    *) PERIFY="$ROOT/bin/perify-v3-x86_64" ;;
esac
if [ ! -x "$PERIFY" ] || [ -L "$PERIFY" ]; then
    echo "FAIL:VDK-PERIFY-MEMORI biner Perify native tidak tersedia"
    exit 1
fi
if ! command -v python3 >/dev/null 2>&1; then
    echo "FAIL:VDK-PERIFY-MEMORI python3 tidak tersedia untuk audit paritas"
    exit 1
fi
gagal=0
cek() {
    _berkas="$1"
    _harap="$2"
    "$PERIFY" "$_berkas" >/dev/null 2>&1
    _rc_native=$?
    python3 "$ROOT/bin/br-perify-v2.py" "$_berkas" >/dev/null 2>&1
    _rc_python=$?
    if [ "$_harap" = "tolak" ]; then
        if [ "$_rc_native" -ne 0 ] && [ "$_rc_python" -ne 0 ]; then
            echo "OK:VDK-PERIFY-MEMORI tolak $_berkas"
        else
            echo "FAIL:VDK-PERIFY-MEMORI $_berkas wajib ditolak native=$_rc_native python=$_rc_python"
            gagal=1
        fi
    else
        if [ "$_rc_native" -eq 0 ] && [ "$_rc_python" -eq 0 ]; then
            echo "OK:VDK-PERIFY-MEMORI lolos $_berkas"
        else
            echo "FAIL:VDK-PERIFY-MEMORI $_berkas wajib lolos native=$_rc_native python=$_rc_python"
            gagal=1
        fi
    fi
}
for _f in uji/fixtures/perify/negatif_*.vu; do
    cek "$_f" tolak
done
for _f in uji/fixtures/perify/positif_*.vu; do
    cek "$_f" lolos
done
# Sebelas test lama yang dulu ditolak Perify native per-file, ditambah
# dua berkas uji lain dengan pola yang sama. Audit Python per-file untuk
# berkas lama masih memuat aturan literal argumen tulis di luar jalur ini,
# jadi untuk berkas lama yang diwajibkan hijau adalah Perify native.
for _f in uji/tes_sistem_mem.vu uji/tes_vue8_aman.vu \
    uji/tes_vue27_0_0_0_36_sistem.vu uji/tes_vue27_0_0_0_37_sistem.vu \
    uji/tes_vue27_0_0_0_38_sistem.vu uji/tes_vue27_0_0_0_39_sistem.vu \
    uji/tes_vue27_0_0_0_40_sistem.vu uji/tes_vue27_0_0_0_41_sistem.vu \
    uji/tes_vue27_0_0_0_42_sistem.vu uji/tes_vue27_0_0_0_43_sistem.vu \
    uji/tes_vue27_0_0_0_45_berry_ios.vu \
    uji/batch1/tes_batch1_keamanan_memori.vu \
    uji/fixtures/vdk_core_runtime_body.vu; do
    "$PERIFY" "$_f" >/dev/null 2>&1
    _rc=$?
    if [ "$_rc" -eq 0 ]; then
        echo "OK:VDK-PERIFY-MEMORI native hijau $_f"
    else
        echo "FAIL:VDK-PERIFY-MEMORI native menolak $_f rc=$_rc"
        gagal=1
    fi
done
exit "$gagal"
