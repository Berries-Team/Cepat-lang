#!/data/data/com.termux/files/usr/bin/sh
# Bangun ulang kompilator dan Perify ARM64 dari source yang sudah dipatch.
set -eu

ROOT="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
cd "$ROOT"

ARCH="$(uname -m)"
case "$ARCH" in
    aarch64|arm64) ;;
    *) echo "[eror] skrip ini harus dijalankan pada Termux ARM64, arsitektur: $ARCH" >&2; exit 1 ;;
esac

if [ ! -x bin/vue-elf64-arm64 ]; then
    echo "[eror] kompilator ARM64 awal tidak ditemukan atau tidak bisa dijalankan" >&2
    exit 1
fi
mkdir -p sementara hasil

COMPILER_BARU="bin/.vue-elf64-arm64.audit-baru"
PERIFY_BARU="bin/.perify-arm64.audit-baru"
LOG="hasil/audit-arm64-bangun.log"
rm -f "$COMPILER_BARU" "$PERIFY_BARU"

# Tahap 1: kompilasi source backend ARM64 dengan kompilator ARM64 lama.
cp arsitek-vu/elf-arm64.vu sementara/v5_masukan.vu
rm -f sementara/v5_keluaran.elf
if ! bin/vue-elf64-arm64 >"$LOG" 2>&1; then
    cat "$LOG" >&2
    echo "[eror] kompilasi ulang backend ARM64 gagal" >&2
    exit 1
fi
if [ ! -s sementara/v5_keluaran.elf ]; then
    echo "[eror] hasil kompilator ARM64 kosong" >&2
    exit 1
fi
cp sementara/v5_keluaran.elf "$COMPILER_BARU"
chmod 755 "$COMPILER_BARU"

# Tahap 2: kompilasi Perify memakai kompilator ARM64 hasil patch.
cp arsitek-vu/perify-sec.vu sementara/v5_masukan.vu
rm -f sementara/v5_keluaran.elf
if ! "$COMPILER_BARU" >"$LOG" 2>&1; then
    cat "$LOG" >&2
    rm -f "$COMPILER_BARU"
    echo "[eror] kompilasi ulang Perify ARM64 gagal" >&2
    exit 1
fi
if [ ! -s sementara/v5_keluaran.elf ]; then
    rm -f "$COMPILER_BARU"
    echo "[eror] hasil Perify ARM64 kosong" >&2
    exit 1
fi
cp sementara/v5_keluaran.elf "$PERIFY_BARU"
chmod 755 "$PERIFY_BARU"

# Validasi arsitektur sebelum mengganti binary yang sedang dipakai.
READ_ELF=""
if command -v readelf >/dev/null 2>&1; then
    READ_ELF="readelf"
elif command -v llvm-readelf >/dev/null 2>&1; then
    READ_ELF="llvm-readelf"
fi
if [ -n "$READ_ELF" ]; then
    "$READ_ELF" -h "$COMPILER_BARU" | grep -q 'AArch64' || {
        rm -f "$COMPILER_BARU" "$PERIFY_BARU"
        echo "[eror] hasil kompilator bukan ELF AArch64" >&2
        exit 1
    }
    "$READ_ELF" -h "$PERIFY_BARU" | grep -q 'AArch64' || {
        rm -f "$COMPILER_BARU" "$PERIFY_BARU"
        echo "[eror] hasil Perify bukan ELF AArch64" >&2
        exit 1
    }
fi

# Simpan binary lama, lalu ganti secara atomik.
cp -f bin/vue-elf64-arm64 hasil/vue-elf64-arm64.sebelum-audit
if [ -f bin/perify-arm64 ]; then
    cp -f bin/perify-arm64 hasil/perify-arm64.sebelum-audit
fi
mv -f "$COMPILER_BARU" bin/vue-elf64-arm64
mv -f "$PERIFY_BARU" bin/perify-arm64
chmod 755 bin/vue-elf64-arm64 bin/perify-arm64

echo "[mantap] kompilator ARM64 dan Perify ARM64 sudah dibangun ulang"
echo "[info] cadangan binary lama ada di hasil/"
