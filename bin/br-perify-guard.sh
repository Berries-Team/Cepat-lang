#!/bin/sh
# Lapisan internal Perify ketat (Vue! VDK 2.1): fail-closed, tanpa lolos diam-diam.
set -e

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

SELF_DIR="$ROOT/bin"
[ -f "$SELF_DIR/br-ui.sh" ] && . "$SELF_DIR/br-ui.sh"

_is_num() {
    case "${1:-}" in
        ''|*[!0-9]*) return 1 ;;
    esac
    return 0
}

T0="$(date +%s 2>/dev/null || echo 0)"
MODE="penuh"
SARAN=""
QUIET=0
PV3_FLAG=""
for _a in "$@"; do
    case "$_a" in
        artefak|penuh) MODE="$_a" ;;
        --saran) SARAN="--saran" ;;
        --diam) QUIET=1 ;;
        --bebas) PV3_FLAG="--bebas" ;;
    esac
done

# Direktori sementara tidak boleh symlink (semua jalur Perify menulis ke sana)
if [ -L "$ROOT/sementara" ]; then
    printf 'x gagal\n\n[eror]\n\n\n1. sementara\n     -> direktori sementara tidak boleh symlink\n' >&2
    exit 1
fi
mkdir -p "$ROOT/sementara" || exit 1
chmod 700 "$ROOT/sementara" 2>/dev/null || exit 1
for _tetap in "$ROOT/sementara/v5_masukan.vu" "$ROOT/sementara/v5_keluaran.elf" "$ROOT/sementara/.perify_v3_build" "$ROOT/sementara/.perify_v3_err" "$ROOT/sementara/.perify_meta" "$ROOT/sementara/.perify_saran_terakhir"; do
    if [ -L "$_tetap" ]; then
        printf 'x gagal\n\n[eror]\n\n\n1. %s\n     -> berkas sementara tidak boleh symlink\n' "$_tetap" >&2
        exit 1
    fi
done

# 1. Validasi ketat seluruh skrip shell (termasuk root & tools/), nama
# berkas ditangani aman termasuk spasi/newline lewat find -exec.
SK_TOT="$(find . -maxdepth 3 \( -path './sementara' -o -path './.git' -o -path './.backup_arm64' \) -prune -o -type f -iname '*.sh' -print0 2>/dev/null | tr -cd '\0' | wc -c | tr -d ' ')"
SK_BAD=0; SK_ERRS=""
command -v br_live_update >/dev/null 2>&1 && br_live_update "perify" "$SK_TOT" "$SK_TOT" "skrip-shell"
if ! find . -maxdepth 3 \( -path './sementara' -o -path './.git' -o -path './.backup_arm64' \) -prune -o -type f -iname '*.sh' -exec sh -c 'for _f do sh -n "$_f" 2>/dev/null || { printf "sintaks shell tidak valid: %s\n" "$_f" >&2; exit 1; }; done' sh {} + 2>"$ROOT/sementara/.perify_v3_err"; then
    SK_BAD=1
    SK_ERRS="1. skrip shell\n     -> $(head -n 1 "$ROOT/sementara/.perify_v3_err" 2>/dev/null)\n\n"
fi
rm -f "$ROOT/sementara/.perify_v3_err"

# 2. Perify v4 native murni Vue (fail-closed: wajib ada & wajib lolos)
_ARCH="$(uname -m)"
case "$_ARCH" in
    aarch64|arm64) _PV3="$SELF_DIR/perify-v3-arm64"; _VELF="$SELF_DIR/vue-elf64-arm64" ;;
    x86_64|amd64) _PV3="$SELF_DIR/perify-v3-x86_64"; _VELF="$SELF_DIR/vue-elf64-x86_64" ;;
    *) printf 'x gagal\n\n[eror]\n\n\n1. arsitektur\n     -> arsitektur tidak dikenal: %s (fail-closed)\n' "$_ARCH" >&2; exit 1 ;;
esac
if [ -L "$_PV3" ] || [ -L "$_VELF" ]; then
    printf 'x gagal\n\n[eror]\n\n\n1. %s\n     -> biner Perify/kompilator tidak boleh symlink\n' "$_PV3" >&2
    exit 1
fi
if [ -n "${BR_PERIFY_SHA256:-}" ] && [ -x "$_PV3" ]; then
    if [ "$(sha256sum "$_PV3" | awk '{print $1}')" != "$BR_PERIFY_SHA256" ]; then
        printf 'x gagal\n\n[eror]\n\n\n1. %s\n     -> sidik jari Perify native tidak cocok dengan BR_PERIFY_SHA256\n' "$_PV3" >&2
        exit 1
    fi
fi
# Rebuild Perify native ditentukan oleh hash sumber (manifest per arsitektur),
# bukan mtime paket/ekstraksi. Manifest mencatat hash perify-v3.vu yang
# benar-benar dipakai membangun biner yang terpasang; bila sumber berubah,
# rebuild wajib dan fail-closed. Perify tetap selalu dijalankan sesudahnya.
_PV3_MANIFEST="${_PV3}.source.sha256"
_pv3_sha=""
_pv3_manifest_sha=""
if [ -f "$ROOT/arsitek-vu/perify-v3.vu" ] && [ ! -L "$ROOT/arsitek-vu/perify-v3.vu" ]; then
    _pv3_sha="$(sha256sum "$ROOT/arsitek-vu/perify-v3.vu" | awk '{print $1}')"
fi
if [ -f "$_PV3_MANIFEST" ] && [ ! -L "$_PV3_MANIFEST" ]; then
    _pv3_manifest_sha="$(head -n 1 "$_PV3_MANIFEST" 2>/dev/null | tr -d ' \t\r\n')"
fi
if { [ ! -x "$_PV3" ] || [ -z "$_pv3_sha" ] || [ "$_pv3_sha" != "$_pv3_manifest_sha" ]; } && [ -x "$_VELF" ] && [ -f "$ROOT/arsitek-vu/perify-v3.vu" ]; then
    cp -f "$ROOT/arsitek-vu/perify-v3.vu" "$ROOT/sementara/v5_masukan.vu"
    if [ "$(sha256sum "$ROOT/sementara/v5_masukan.vu" | awk '{print $1}')" != "$_pv3_sha" ]; then
        printf 'x gagal\n\n[eror]\n\n\n1. arsitek-vu/perify-v3.vu\n     -> isi sumber Perify berubah saat disalin\n' >&2
        exit 1
    fi
    rm -f "$ROOT/sementara/v5_keluaran.elf"
    _BUILD_LOG="$ROOT/sementara/.perify_v3_build"
    if ! "$_VELF" >"$_BUILD_LOG" 2>&1 || [ ! -f "$ROOT/sementara/v5_keluaran.elf" ]; then
        command -v br_live_clear >/dev/null 2>&1 && br_live_clear
        printf 'x gagal\n\n[eror]\n\n\n1. arsitek-vu/perify-v3.vu\n     -> gagal membangun Perify native (pemeriksaan ketat dihentikan)\n' >&2
        cat "$_BUILD_LOG" >&2 2>/dev/null || true
        rm -f "$_BUILD_LOG"
        exit 1
    fi
    rm -f "$_BUILD_LOG"
    if [ ! -f "$ROOT/sementara/v5_keluaran.elf" ] || [ -L "$ROOT/sementara/v5_keluaran.elf" ]; then
        printf 'x gagal\n\n[eror]\n\n\n1. arsitek-vu/perify-v3.vu\n     -> keluaran bangun Perify tidak valid\n' >&2
        exit 1
    fi
    mv -f "$ROOT/sementara/v5_keluaran.elf" "$_PV3"
    chmod 700 "$_PV3" 2>/dev/null || true
    # Catat hash sumber yang baru saja dibangun; kegagalan menulis manifest
    # adalah fail-closed agar biner dan sumber tidak diam-diam tidak sinkron.
    if [ -L "$_PV3_MANIFEST" ] || ! printf '%s\n' "$_pv3_sha" > "$_PV3_MANIFEST"; then
        printf 'x gagal\n\n[eror]\n\n\n1. %s\n     -> gagal mencatat manifest hash Perify native\n' "$_PV3_MANIFEST" >&2
        exit 1
    fi
    chmod 600 "$_PV3_MANIFEST" 2>/dev/null || true
fi

if [ ! -x "$_PV3" ]; then
    command -v br_live_clear >/dev/null 2>&1 && br_live_clear
    printf 'x gagal\n\n[eror]\n\n\n1. %s\n     -> biner Perify native tidak tersedia (mode ketat menolak bypass)\n' "$_PV3" >&2
    exit 1
fi

_PV3_LOG="$ROOT/sementara/.perify_v3_err"
PV3_ERR=0
PV3_CHECKED=0
command -v br_live_update >/dev/null 2>&1 && br_live_update "perify" "$SK_TOT" "$SK_TOT" "perify-v4-paritas"
if ! "$_PV3" $PV3_FLAG >"$_PV3_LOG" 2>&1; then
    command -v br_live_clear >/dev/null 2>&1 && br_live_clear
    cat "$_PV3_LOG" >&2 2>/dev/null || true
    rm -f "$_PV3_LOG"
    exit 1
fi
PV3_CHECKED=$((PV3_CHECKED + 1))

# Pindai nyata modul inti .vu + sumber dari berries.vue lewat Perify native
_PV3_TARGETS="arsitek-vu/br-cli.vu arsitek-vu/berry-desugar.vu arsitek-vu/vue-axml-dyn.vu arsitek-vu/vue-apk-pack.vu arsitek-vu/vue-apk-sign-dyn.vu"
if [ -f "berries.vue" ]; then
    _BV_SRC="$(awk '/^[[:space:]]*sumber[[:space:]]+/ {sub(/^[[:space:]]*sumber[[:space:]]+/, ""); gsub(/^"|"[[:space:]]*$/, ""); print; exit}' berries.vue 2>/dev/null || true)"
    case "$_BV_SRC" in
        *.vu) [ -f "$_BV_SRC" ] && _PV3_TARGETS="$_PV3_TARGETS $_BV_SRC" ;;
    esac
fi
# Ikuti impor berkas masukan "....vu" dari target (1 tingkat, fail-closed bila hilang)
_PV3_EXTRA=""
for _t in $_PV3_TARGETS; do
    [ -f "$_t" ] || continue
    _imps="$(grep -E '^[[:space:]]*masukan[[:space:]]+"' "$_t" 2>/dev/null | sed -E 's/.*masukan[[:space:]]+"([^"]+)".*/\1/' || true)"
    for _imp in $_imps; do
        case "$_imp" in
            /*) printf 'x gagal\n\n[eror]\n\n\n1. %s\n     -> impor absolut ditolak Perify: %s\n' "$_t" "$_imp" >&2; exit 1 ;;
        esac
        _imp_dir="$(dirname "$_t")"
        _imp_path="$_imp_dir/$_imp"
        if [ ! -f "$_imp_path" ]; then
            printf 'x gagal\n\n[eror]\n\n\n1. %s\n     -> berkas impor tidak ditemukan (fail-closed): %s\n' "$_t" "$_imp" >&2
            exit 1
        fi
        _PV3_EXTRA="$_PV3_EXTRA $_imp_path"
    done
done
_PV3_TARGETS="$_PV3_TARGETS $_PV3_EXTRA"
_PT_TOT=0; for _t in $_PV3_TARGETS; do [ -f "$_t" ] && _PT_TOT=$((_PT_TOT + 1)); done
_PT_CUR=0
for _t in $_PV3_TARGETS; do
    if [ ! -f "$_t" ]; then
        PV3_ERR=$((PV3_ERR + 1))
        SK_ERRS="${SK_ERRS}$((SK_BAD + PV3_ERR)). ${_t}\n     -> target Perify hilang (fail-closed)\n\n"
        continue
    fi
    _PT_CUR=$((_PT_CUR + 1))
    command -v br_live_update >/dev/null 2>&1 && br_live_update "perify" "$_PT_CUR" "$_PT_TOT" "$_t"
    if ! "$_PV3" "$_t" >"$_PV3_LOG" 2>&1; then
        PV3_ERR=$((PV3_ERR + 1))
        SK_ERRS="${SK_ERRS}$((SK_BAD + PV3_ERR)). ${_t}\n     -> gagal verifikasi Perify native\n$(sed 's/^/     /' "$_PV3_LOG")\n\n"
    fi
    PV3_CHECKED=$((PV3_CHECKED + 1))
done
rm -f "$_PV3_LOG"
for _bp_root in blueprint sementara/bp_cache; do
    [ -d "$_bp_root" ] || continue
    if [ -L "$_bp_root" ] || [ -n "$(find "$_bp_root" -type l -print 2>/dev/null | head -n 1)" ]; then
        PV3_ERR=$((PV3_ERR + 1))
        SK_ERRS="${SK_ERRS}$((SK_BAD + PV3_ERR)). ${_bp_root}\n     -> blueprint/cache memuat symlink (ditolak Perify)\n\n"
        continue
    fi
    if ! find "$_bp_root" -type f -iname '*.vu' -exec sh -c 'for _f do "$0" "$_f" >/dev/null 2>&1 || exit 1; done' "$_PV3" {} +; then
        PV3_ERR=$((PV3_ERR + 1))
        SK_ERRS="${SK_ERRS}$((SK_BAD + PV3_ERR)). ${_bp_root}\n     -> blueprint/cache ditolak Perify native\n\n"
    fi
    PV3_CHECKED=$((PV3_CHECKED + 1))
done

# 3. Audit ketat Python (br-perify-v2.py): fail-closed bila output rusak
VU_CNT=0; SO_CNT=0; APK_CNT=0; ERR_CNT=0; ADV_CNT=0; SCORE=100; FIXED=0; PY_BODY=""
if command -v python3 >/dev/null 2>&1 && [ -f "$SELF_DIR/br-perify-v2.py" ]; then
    command -v br_live_update >/dev/null 2>&1 && br_live_update "perify" "$SK_TOT" "$SK_TOT" "audit-ketat"
    _FC=""
    [ "$BR_IS_TTY" -eq 1 ] && [ -z "${NO_COLOR:-}" ] && _FC="BR_FORCE_COLOR=1"
    _COLS="$(br_term_cols 2>/dev/null || echo 50)"
    _PY_RC=0
    _PY_OUT="$(env $_FC COLUMNS="$_COLS" BR_THEME="${BR_THEME:-ungu}" python3 "$SELF_DIR/br-perify-v2.py" "$MODE" $SARAN 2>&1)" || _PY_RC=$?
    if [ "$_PY_RC" -ne 0 ] && [ "$_PY_RC" -ne 1 ]; then
        command -v br_live_clear >/dev/null 2>&1 && br_live_clear
        printf "%s\n" "$_PY_OUT" >&2
        exit "$_PY_RC"
    fi
    _HDR="$(printf '%s\n' "$_PY_OUT" | head -n 1)"
    VU_CNT="$(printf '%s' "$_HDR" | awk '{print $2}')"
    SO_CNT="$(printf '%s' "$_HDR" | awk '{print $3}')"
    APK_CNT="$(printf '%s' "$_HDR" | awk '{print $4}')"
    ERR_CNT="$(printf '%s' "$_HDR" | awk '{print $5}')"
    ADV_CNT="$(printf '%s' "$_HDR" | awk '{print $6}')"
    SCORE="$(printf '%s' "$_HDR" | awk '{print $7}')"
    FIXED="$(printf '%s' "$_HDR" | awk '{print $8}')"
    if ! _is_num "$ERR_CNT" || ! _is_num "$SCORE" || ! _is_num "$FIXED"; then
        command -v br_live_clear >/dev/null 2>&1 && br_live_clear
        printf 'x gagal\n\n[eror]\n\n\n1. bin/br-perify-v2.py\n     -> keluaran audit Perify tidak valid (mode ketat menolak skor palsu)\n' >&2
        printf '%s\n' "$_PY_OUT" >&2
        exit 1
    fi
    _is_num "$VU_CNT" || VU_CNT=0
    _is_num "$SO_CNT" || SO_CNT=0
    _is_num "$APK_CNT" || APK_CNT=0
    _is_num "$ADV_CNT" || ADV_CNT=0
    PY_BODY="$(printf '%s\n' "$_PY_OUT" | tail -n +2)"
else
    command -v br_live_clear >/dev/null 2>&1 && br_live_clear
    printf 'x gagal\n\n[eror]\n\n\n1. python3 / bin/br-perify-v2.py\n     -> audit lengkap tidak tersedia (mode ketat menolak skor 100 palsu)\n' >&2
    exit 1
fi

TOTAL_ERR=$((SK_BAD + PV3_ERR + ERR_CNT))

if [ "$QUIET" -eq 1 ]; then
    if [ "$TOTAL_ERR" -eq 0 ]; then
        printf '%s %s\n' "$SCORE" "$FIXED" > sementara/.perify_meta
        if [ -n "$SARAN" ] && [ -n "$PY_BODY" ]; then
            printf '%s\n' "$PY_BODY" > sementara/.perify_saran_terakhir
        fi
        exit 0
    fi
    command -v br_live_clear >/dev/null 2>&1 && br_live_clear
    [ -n "$SK_ERRS" ] && printf 'x gagal\n\n[eror]\n\n\n%b' "$SK_ERRS" >&2
    [ -n "$PY_BODY" ] && printf '%s\n' "$PY_BODY" >&2
    exit 1
fi

command -v br_live_clear >/dev/null 2>&1 && br_live_clear
T1="$(date +%s 2>/dev/null || echo 0)"
DT=$((T1 - T0))

if [ "$MODE" = "artefak" ]; then
    if [ "$TOTAL_ERR" -eq 0 ]; then
        exit 0
    fi
    [ -n "$SK_ERRS" ] && printf 'x gagal\n\n[eror]\n\n\n%b' "$SK_ERRS" >&2
    [ -n "$PY_BODY" ] && printf '%s\n' "$PY_BODY" >&2
    exit 1
fi

if [ "$TOTAL_ERR" -eq 0 ]; then
    _MSG="perify ketat · ${VU_CNT} vu · ${SO_CNT} so · ${APK_CNT} apk · ${SK_TOT} sh · ${PV3_CHECKED} native · skor ${SCORE}/100 · ${DT}d"
    if command -v br_ok_baris >/dev/null 2>&1; then
        br_ok_baris "$_MSG"
    else
        echo "[ok] $_MSG"
    fi
    if [ -n "$SARAN" ] && [ -n "$PY_BODY" ]; then
        printf '%s\n' "$PY_BODY"
    fi
    exit 0
else
    [ -n "$SK_ERRS" ] && printf 'x gagal\n\n[eror]\n\n\n%b' "$SK_ERRS" >&2
    [ -n "$PY_BODY" ] && printf '%s\n' "$PY_BODY" >&2
    exit 1
fi
