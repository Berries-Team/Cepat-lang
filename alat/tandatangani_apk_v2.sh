#!/bin/sh
set -e
umask 077

_cek_tidak_symlink() {
    if [ -L "$1" ]; then
        echo "[eror] berkas tidak boleh symlink: $1" >&2
        return 1
    fi
    return 0
}

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

TARGET_ARG="${1:-gles-vk}"
case "$TARGET_ARG" in
    gles-vk|vk|unified)
        IN_APK="hasil/vueapp-gles-vk-staging-unsigned.apk"
        OUT_APK="hasil/vueapp-gles-vk-staging-signed.apk"
        ;;
    gles|gl)
        IN_APK="hasil/vueapp-gles-staging-unsigned.apk"
        OUT_APK="hasil/vueapp-gles-staging-signed.apk"
        ;;
    probe-v2|probe)
        IN_APK="hasil/vueapp-probe-v2-unsigned.apk"
        OUT_APK="hasil/vueapp-probe-v2-signed.apk"
        ;;
    *)
        echo "[eror] target tidak dikenal: $TARGET_ARG (pakai: gles-vk, gles, atau probe-v2)" >&2
        exit 1
        ;;
esac

if [ ! -f "$IN_APK" ] || [ -L "$IN_APK" ]; then
    echo "[eror] berkas APK staging tidak ditemukan atau symlink: $IN_APK" >&2
    exit 1
fi
_cek_tidak_symlink hasil || exit 1
[ -d hasil ] || { echo "[eror] direktori hasil/ tidak ditemukan" >&2; exit 1; }

ARCH="$(uname -m)"
case "$ARCH" in
    aarch64|arm64) VUE_ELF="$ROOT/bin/vue-elf64-arm64" ;;
    *) VUE_ELF="$ROOT/bin/vue-elf64-x86_64" ;;
esac

_cek_tidak_symlink "$ROOT/sementara" || exit 1
mkdir -p "$ROOT/sementara"
_cek_tidak_symlink "$ROOT/sementara" || exit 1
chmod 700 "$ROOT/sementara" || exit 1

_ada_kunci=0
for _kf in sementara/vdk_rsa_key.hex sementara/vdk_cert_der.hex sementara/vdk_spki_der.hex; do
    if [ -e "$_kf" ] || [ -L "$_kf" ]; then
        _ada_kunci=$(( _ada_kunci + 1 ))
    fi
done
if [ "$_ada_kunci" -ne 0 ] && [ "$_ada_kunci" -ne 3 ]; then
    echo "[eror] set kunci signing di sementara/ tidak lengkap (fail-closed)" >&2
    exit 1
fi

# Opsi 1: penandatangan native Vue! memakai kunci RSA di sementara/
if [ "$_ada_kunci" -eq 3 ]; then
    for _kf in sementara/vdk_rsa_key.hex sementara/vdk_cert_der.hex sementara/vdk_spki_der.hex; do
        if [ ! -s "$_kf" ] || [ -L "$_kf" ]; then
            echo "[eror] berkas kunci signing kosong atau symlink: $_kf" >&2
            exit 1
        fi
    done
    _mode="$(stat -c %a sementara/vdk_rsa_key.hex 2>/dev/null || stat -f %Lp sementara/vdk_rsa_key.hex 2>/dev/null || echo "")"
    case "$_mode" in
        600|400) ;;
        *) echo "[eror] izin sementara/vdk_rsa_key.hex wajib 0600 (sekarang: ${_mode:-tidak diketahui})" >&2; exit 1 ;;
    esac
    _sidik="$(python3 - sementara/vdk_cert_der.hex <<'PY'
import hashlib, re, sys
raw = open(sys.argv[1], "r", encoding="ascii").read().strip()
if not re.fullmatch(r"[0-9a-fA-F]+", raw) or len(raw) % 2:
    sys.exit(1)
print(hashlib.sha256(bytes.fromhex(raw)).hexdigest())
PY
)" || { echo "[eror] hex sertifikat signing tidak valid" >&2; exit 1; }
    echo "[info] sidik jari SHA-256 sertifikat signer: $_sidik"
    if [ -n "${VDK_CERT_SHA256_PIN:-}" ]; then
        if [ "$_sidik" != "$VDK_CERT_SHA256_PIN" ]; then
            echo "[eror] sidik jari sertifikat tidak cocok dengan VDK_CERT_SHA256_PIN (signing dibatalkan)" >&2
            exit 1
        fi
    elif [ -t 0 ]; then
        printf 'Tandatangani dengan sertifikat di atas? [y/N] '
        read -r _jawab || _jawab=""
        case "$_jawab" in
            y|Y|ya|YA) ;;
            *) echo "[eror] signing dibatalkan pengguna" >&2; exit 1 ;;
        esac
    elif [ "${VDK_SIGN_YA:-0}" != "1" ]; then
        echo "[eror] mode non-interaktif wajib VDK_CERT_SHA256_PIN=<sidik jari> atau VDK_SIGN_YA=1" >&2
        exit 1
    fi
    # Perify wajib untuk penandatangan sebelum dikompilasi, hash terikat.
    case "$ARCH" in
        aarch64|arm64) _pbin="$ROOT/bin/perify-v3-arm64" ;;
        *) _pbin="$ROOT/bin/perify-v3-x86_64" ;;
    esac
    [ -n "${BR_PERIFY_BIN:-}" ] && _pbin="$BR_PERIFY_BIN"
    if [ ! -x "$_pbin" ] || [ -L "$_pbin" ]; then
        echo "[eror] Perify native tidak tersedia, signing dihentikan (fail-closed)" >&2
        exit 1
    fi
    if [ -n "${BR_PERIFY_SHA256:-}" ] && [ "$(sha256sum "$_pbin" | awk '{print $1}')" != "$BR_PERIFY_SHA256" ]; then
        echo "[eror] sidik jari Perify native tidak cocok dengan BR_PERIFY_SHA256" >&2
        exit 1
    fi
    _sign_sha="$(sha256sum arsitek-vu/vue-apk-sign-dyn.vu | awk '{print $1}')"
    "$_pbin" arsitek-vu/vue-apk-sign-dyn.vu >/dev/null 2>&1 || { echo "[eror] penandatangan ditolak Perify" >&2; exit 1; }
    [ "$(sha256sum arsitek-vu/vue-apk-sign-dyn.vu | awk '{print $1}')" = "$_sign_sha" ] || { echo "[eror] isi penandatangan berubah saat Perify" >&2; exit 1; }
    for _tetap in hasil/vueapp-unsigned.apk hasil/vueapp-signed-dyn.apk "$OUT_APK" sementara/v5_masukan.vu sementara/v5_keluaran.elf; do
        _cek_tidak_symlink "$_tetap" || exit 1
    done
    echo "[vdk] Menandatangani $IN_APK dengan penandatangan native Vue! (vue-apk-sign-dyn.vu)"
    BAK_DIR="$(mktemp -d "$ROOT/sementara/signbak.XXXXXX")"
    cleanup() {
        if [ -f "$BAK_DIR/vueapp-unsigned.apk" ] && [ ! -L "hasil/vueapp-unsigned.apk" ]; then
            cp -f "$BAK_DIR/vueapp-unsigned.apk" "hasil/vueapp-unsigned.apk"
        fi
        if [ -f "$BAK_DIR/vueapp-signed-dyn.apk" ] && [ ! -L "hasil/vueapp-signed-dyn.apk" ]; then
            cp -f "$BAK_DIR/vueapp-signed-dyn.apk" "hasil/vueapp-signed-dyn.apk"
        fi
        rm -rf "$BAK_DIR"
    }
    trap cleanup EXIT INT TERM

    [ -f "hasil/vueapp-unsigned.apk" ] && cp -f "hasil/vueapp-unsigned.apk" "$BAK_DIR/vueapp-unsigned.apk"
    [ -f "hasil/vueapp-signed-dyn.apk" ] && cp -f "hasil/vueapp-signed-dyn.apk" "$BAK_DIR/vueapp-signed-dyn.apk"

    cp -f "$IN_APK" "hasil/vueapp-unsigned.apk"
    cp -f "arsitek-vu/vue-apk-sign-dyn.vu" "sementara/v5_masukan.vu"
    [ "$(sha256sum sementara/v5_masukan.vu | awk '{print $1}')" = "$_sign_sha" ] || { echo "[eror] isi penandatangan berubah setelah Perify" >&2; exit 1; }
    rm -f "sementara/v5_keluaran.elf" "hasil/vueapp-signed-dyn.apk"
    "$VUE_ELF" >/dev/null
    [ -f "sementara/v5_keluaran.elf" ] && [ ! -L "sementara/v5_keluaran.elf" ] || { echo "[eror] keluaran kompilasi penandatangan tidak valid" >&2; exit 1; }
    chmod 700 "sementara/v5_keluaran.elf"
    ./sementara/v5_keluaran.elf > "$BAK_DIR/sign.log" 2>&1 || { cat "$BAK_DIR/sign.log" >&2; echo "[eror] penandatangan gagal" >&2; exit 1; }
    grep -q "VUE_DYN_SIGN_OK" "$BAK_DIR/sign.log" || { cat "$BAK_DIR/sign.log" >&2; echo "[eror] penandatangan tidak mengonfirmasi self-verify RSA" >&2; exit 1; }
    [ -s "hasil/vueapp-signed-dyn.apk" ] && [ ! -L "hasil/vueapp-signed-dyn.apk" ] || { echo "[eror] APK bertanda tangan tidak dihasilkan" >&2; exit 1; }
    if command -v apksigner >/dev/null 2>&1; then
        apksigner verify --print-certs "hasil/vueapp-signed-dyn.apk" >/dev/null || { echo "[eror] apksigner verify gagal" >&2; exit 1; }
        echo "[info] apksigner verify lolos"
    else
        echo "[info] apksigner tidak tersedia; self-verify RSA internal sudah wajib lolos"
    fi
    cp -f "hasil/vueapp-signed-dyn.apk" "$OUT_APK"

    echo "[mantap] APK staging bertanda tangan siap: $OUT_APK"
    echo "[info] berkas hasil/vueapp-unsigned.apk dan hasil/vueapp-signed-dyn.apk tetap utuh."
    exit 0
fi

# Opsi 2: panduan jika kunci RSA belum tersedia
echo "[info] kunci sementara/vdk_rsa_key.hex, vdk_cert_der.hex, atau vdk_spki_der.hex belum ada."
echo "[info] kamu bisa membuat kunci baru (jangan menimpa kunci lama yang sudah dipakai):"
echo "  python3 alat/buat_kunci_apk.py"
echo "  sh alat/tandatangani_apk_v2.sh $TARGET_ARG"
echo "[info] atau pakai apksigner jika sudah terpasang:"
echo "  apksigner sign --ks keystore.jks --out $OUT_APK $IN_APK"
exit 2
