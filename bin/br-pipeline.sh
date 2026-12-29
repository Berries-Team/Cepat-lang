#!/bin/sh
# Alur tunggal Berries (Vue! VDK 2.1) — dikendalikan oleh berries.vue (Perify selalu aktif otomatis)
# Urutan 1 bar live: perify -> kompilasi -> bangun -> menguji -> kunci SHA-256
set -e
umask 077

_valid_id() {
    case "${1:-}" in
        ""|-*|*[!a-zA-Z0-9_-]*) return 1 ;;
    esac
    return 0
}

_valid_arsip() {
    case "${1:-}" in
        ""|-*|*..*|*/*|*[!a-zA-Z0-9._-]*) return 1 ;;
    esac
    return 0
}

_valid_sha256() {
    case "${1:-}" in
        *[!0-9a-f]*) return 1 ;;
    esac
    [ "${#1}" -eq 64 ]
}

_valid_rel_hasil() {
    _p="${1:-}"
    case "$_p" in
        ""|/*|../*|*/../*|*/..|..|*//*|*[!a-zA-Z0-9_./-]*) return 1 ;;
        hasil|hasil/*) return 0 ;;
        *) return 1 ;;
    esac
}

_cek_zip_aman() {
    _zf="$1"
    if command -v python3 >/dev/null 2>&1; then
        python3 - "$_zf" <<'ZIPPY'
import sys, zipfile
zf_path = sys.argv[1]
MAX_ENTRIES = 10000
MAX_BYTES = 268435456
try:
    with zipfile.ZipFile(zf_path, "r") as zf:
        infos = zf.infolist()
        if len(infos) > MAX_ENTRIES:
            sys.exit(1)
        total = 0
        for info in infos:
            nm = info.filename or ""
            if nm.startswith("/") or nm.startswith("\\") or "\x00" in nm or "\r" in nm or "\n" in nm:
                sys.exit(1)
            parts = nm.replace("\\", "/").split("/")
            if ".." in parts:
                sys.exit(1)
            mode = (info.external_attr >> 16) & 0o170000
            if mode == 0o120000:
                sys.exit(1)
            total += max(0, int(info.file_size or 0))
            if total > MAX_BYTES:
                sys.exit(1)
except Exception:
    sys.exit(1)
ZIPPY
        return $?
    fi
    return 1
}

# --- Penjaga direktori/berkas tetap (T-04) + Perify per berkas ---
_cek_dir_aman() {
    if [ -L "$1" ]; then
        echo "[eror] direktori tidak boleh symlink: $1" >&2
        return 1
    fi
    mkdir -p "$1" || return 1
    if [ -L "$1" ] || [ ! -d "$1" ]; then
        echo "[eror] direktori tidak valid: $1" >&2
        return 1
    fi
    if [ "${2:-}" = "700" ]; then
        chmod 700 "$1" 2>/dev/null || return 1
    fi
    return 0
}

_cek_tidak_symlink() {
    if [ -L "$1" ]; then
        echo "[eror] berkas tidak boleh symlink: $1" >&2
        return 1
    fi
    return 0
}

_sha256_berkas() {
    sha256sum "$1" 2>/dev/null | awk '{print $1}'
}

# Perify native wajib lolos untuk berkas .vu yang akan dikompilasi, dan
# hash berkas terikat sebelum/sesudah pemindaian (anti tukar isi).
_perify_satu() {
    _pf="$1"
    _cek_tidak_symlink "$_pf" || return 1
    [ -f "$_pf" ] || { echo "[eror] berkas Perify tidak ditemukan: $_pf" >&2; return 1; }
    case "$(uname -m)" in
        aarch64|arm64) _pbin="$ROOT/bin/perify-v3-arm64" ;;
        *) _pbin="$ROOT/bin/perify-v3-x86_64" ;;
    esac
    if [ -n "${BR_PERIFY_BIN:-}" ]; then
        _pbin="$BR_PERIFY_BIN"
    fi
    if [ ! -x "$_pbin" ] || [ -L "$_pbin" ]; then
        echo "[eror] Perify native tidak tersedia, pembangunan dihentikan (fail-closed): $_pbin" >&2
        return 1
    fi
    if [ -n "${BR_PERIFY_SHA256:-}" ] && [ "$(_sha256_berkas "$_pbin")" != "$BR_PERIFY_SHA256" ]; then
        echo "[eror] sidik jari Perify native tidak cocok dengan BR_PERIFY_SHA256" >&2
        return 1
    fi
    _h_sebelum="$(_sha256_berkas "$_pf")"
    "$_pbin" "$_pf" >/dev/null 2>&1 || { echo "[eror] ditolak Perify: $_pf" >&2; return 1; }
    _h_sesudah="$(_sha256_berkas "$_pf")"
    if [ -z "$_h_sebelum" ] || [ "$_h_sebelum" != "$_h_sesudah" ]; then
        echo "[eror] isi berkas berubah saat pemindaian Perify: $_pf" >&2
        return 1
    fi
    printf '%s' "$_h_sesudah"
    return 0
}

# Pindai Perify semua .vu/.VU dalam direktori blueprint/cache; symlink ditolak.
_perify_dir_blueprint() {
    _pd="$1"
    _cek_tidak_symlink "$_pd" || return 1
    if [ -n "$(find "$_pd" -type l -print 2>/dev/null | head -n 1)" ]; then
        echo "[eror] blueprint memuat symlink (ditolak): $_pd" >&2
        return 1
    fi
    case "$(uname -m)" in
        aarch64|arm64) _pbin="$ROOT/bin/perify-v3-arm64" ;;
        *) _pbin="$ROOT/bin/perify-v3-x86_64" ;;
    esac
    if [ -n "${BR_PERIFY_BIN:-}" ]; then
        _pbin="$BR_PERIFY_BIN"
    fi
    if [ ! -x "$_pbin" ] || [ -L "$_pbin" ]; then
        echo "[eror] Perify native tidak tersedia untuk blueprint (fail-closed)" >&2
        return 1
    fi
    find "$_pd" -type f -iname '*.vu' -exec sh -c 'for _f do "$0" "$_f" >/dev/null 2>&1 || exit 1; done' "$_pbin" {} + || {
        echo "[eror] blueprint ditolak Perify: $_pd" >&2
        return 1
    }
    return 0
}

_sidik_sertifikat() {
    python3 - "$1" <<'PY'
import hashlib, re, sys
raw = open(sys.argv[1], "r", encoding="ascii").read().strip()
if not re.fullmatch(r"[0-9a-fA-F]+", raw) or len(raw) % 2:
    sys.exit(1)
print(hashlib.sha256(bytes.fromhex(raw)).hexdigest())
PY
}

# Kunci signing: reguler, bukan symlink, izin kunci 0600, sidik jari tampil
# dan wajib cocok bila VDK_CERT_SHA256_PIN dipasang.
_cek_kunci_signing() {
    for _kf in sementara/vdk_rsa_key.hex sementara/vdk_cert_der.hex sementara/vdk_spki_der.hex; do
        if [ ! -f "$_kf" ] || [ -L "$_kf" ]; then
            echo "[eror] berkas kunci signing tidak valid atau symlink: $_kf" >&2
            return 1
        fi
    done
    _mode="$(stat -c %a sementara/vdk_rsa_key.hex 2>/dev/null || stat -f %Lp sementara/vdk_rsa_key.hex 2>/dev/null || echo "")"
    case "$_mode" in
        600|400) ;;
        *) echo "[eror] izin sementara/vdk_rsa_key.hex wajib 0600 (sekarang: ${_mode:-tidak diketahui})" >&2; return 1 ;;
    esac
    _sidik="$(_sidik_sertifikat sementara/vdk_cert_der.hex)" || {
        echo "[eror] hex sertifikat signing tidak valid" >&2
        return 1
    }
    echo "[info] sidik jari SHA-256 sertifikat signer: $_sidik" >&2
    if [ -n "${VDK_CERT_SHA256_PIN:-}" ] && [ "$_sidik" != "$VDK_CERT_SHA256_PIN" ]; then
        echo "[eror] sidik jari sertifikat tidak cocok dengan VDK_CERT_SHA256_PIN (signing dibatalkan)" >&2
        return 1
    fi
    return 0
}

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

SELF_DIR="$ROOT/bin"
[ -f "$SELF_DIR/br-ui.sh" ] && . "$SELF_DIR/br-ui.sh"

ARCH="$(uname -m)"
case "$ARCH" in
    aarch64|arm64) VUE_ELF="$SELF_DIR/vue-elf64-arm64"; PERIFY_BIN="$SELF_DIR/perify-v3-arm64" ;;
    x86_64|amd64) VUE_ELF="$SELF_DIR/vue-elf64-x86_64"; PERIFY_BIN="$SELF_DIR/perify-v3-x86_64" ;;
    *) printf 'x gagal\n\n[eror]\n\n\n1. arsitektur\n     -> arsitektur tidak dikenal: %s (fail-closed)\n' "$ARCH" >&2; exit 1 ;;
esac

BR_BEBAS=0
if [ "${1:-}" = "--bebas" ]; then
    BR_BEBAS=1
fi
_cek_dir_aman sementara 700 || exit 1
for _tetap in sementara/.perify_saran_terakhir sementara/.bangun_selesai sementara/.br_jalankan_target sementara/v5_masukan.vu sementara/v5_keluaran.elf sementara/.pipe_out sementara/.pipe_err sementara/.pipe_to sementara/.pipe_te; do
    _cek_tidak_symlink "$_tetap" || exit 1
done
rm -f sementara/.perify_saran_terakhir sementara/.bangun_selesai sementara/.br_jalankan_target
T0="$(date +%s 2>/dev/null || echo 0)"

_eror_keluar() {
    _loc="$1"
    _msg="$(printf '%s' "$2" | sed -E 's#https?://[^[:space:]]+#[registry Berries]#g; s#[A-Za-z0-9.-]+:[0-9]{2,5}#[registry Berries]#g')"
    command -v br_live_clear >/dev/null 2>&1 && br_live_clear
    printf '%sx gagal%s\n\n%s[eror]%s\n\n\n1. %s%s%s\n     \033[38;5;255m-> %s\033[0m\n' \
        "${C_CRIT:-}" "${C_RST:-}" "${C_CRIT:-}" "${C_RST:-}" "${C_CRIT:-}" "$_loc" "${C_RST:-}" "$_msg" >&2
    exit 1
}

# 0. Wajib baca & validasi berries.vue (kecuali mode internal)
if [ "$BR_BEBAS" -eq 0 ] && [ ! -f "berries.vue" ]; then
    _eror_keluar "berries.vue" "berkas berries.vue wajib ada untuk menentukan arah pembangunan"
fi

# Default aman sebelum membaca berries.vue
_SEC=""
BV_JENIS=""
BV_MODE=""
BV_SUMBER=""
BV_ARCH="ganda"
BV_GRAFIS="auto"
BV_HASIL="hasil"
BV_JALANKAN=""
BV_HAS_REMOTE_DEP=0
BV_BLUEPRINTS=""
BV_BERSIHKAN="tidak"
if [ -f "berries.vue" ]; then
# Parser POSIX sederhana berbasis seksi (#identitas, #modepembangunan, #ketergantungan, #pembangunan)

while IFS= read -r _line || [ -n "$_line" ]; do
    # Hapus komentar //
    _clean="${_line%%//*}"
    # Pangkas spasi awal/akhir
    _clean="$(printf '%s' "$_clean" | sed 's/^[[:space:]]*//;s/[[:space:]]*$//')"
    [ -z "$_clean" ] && continue
    case "$_clean" in
        \#*) _SEC="$_clean"; continue ;;
    esac
    _key="$(printf '%s' "$_clean" | awk '{print $1}')"
    _val="$(printf '%s' "$_clean" | sed 's/^[^[:space:]]*[[:space:]]*//;s/^"//;s/"$//;s/^[[:space:]]*//;s/[[:space:]]*$//')"
    case "$_SEC" in
        "#identitas")
            case "$_key" in
                jenis)  BV_JENIS="$_val" ;;
                status) BV_MODE="$_val" ;;
            esac
            ;;
        "#ketergantungan")
            case "$_line" in
                *http://*) BV_HAS_REMOTE_DEP=2 ;;
                *https://*) [ "$BV_HAS_REMOTE_DEP" -lt 1 ] && BV_HAS_REMOTE_DEP=1 ;;
            esac
            case "$_key" in
                blueprint)
                    [ -n "$_val" ] && BV_BLUEPRINTS="$BV_BLUEPRINTS $_val"
                    ;;
                bersihkan)
                    BV_BERSIHKAN="$_val"
                    ;;
            esac
            ;;
        "#pembangunan")
            case "$_key" in
                sumber)     BV_SUMBER="$_val" ;;
                arsitektur) BV_ARCH="$_val" ;;
                grafis)     BV_GRAFIS="$_val" ;;
                hasil)      BV_HASIL="$_val" ;;
                jalankan)   BV_JALANKAN="$_val" ;;
            esac
            ;;
    esac
done < "berries.vue"
fi

# Default aman mode pembangunan: offline
[ -z "$BV_MODE" ] && BV_MODE="offline"
case "$BV_MODE" in
    offline|online) ;;
    *) _eror_keluar "berries.vue" "status di #identitas tidak dikenal: $BV_MODE (pilih: offline atau online)" ;;
esac
case "$BV_BERSIHKAN" in
    iya|tidak) ;;
    *) _eror_keluar "berries.vue" "bersihkan di #ketergantungan tidak dikenal: $BV_BERSIHKAN (pilih: iya atau tidak)" ;;
esac

# Validasi ketat mode offline terhadap ketergantungan jaringan
if [ "$BV_MODE" = "offline" ] && [ "$BV_HAS_REMOTE_DEP" -gt 0 ]; then
    _eror_keluar "berries.vue" "mode offline melarang ketergantungan jarak jauh (http/https) di #ketergantungan"
fi
if [ "$BV_MODE" = "online" ] && [ "$BV_HAS_REMOTE_DEP" -eq 2 ]; then
    _eror_keluar "berries.vue" "blueprint jarak jauh wajib memakai https:// (bukan http://)"
fi
for _bp in $BV_BLUEPRINTS; do
    if ! _valid_id "$_bp"; then
        _eror_keluar "berries.vue" "nama blueprint tidak valid: $_bp"
    fi
    if [ "$BV_MODE" = "offline" ] && [ ! -d "blueprint/$_bp" ]; then
        _eror_keluar "berries.vue" "blueprint lokal tidak ditemukan: blueprint/$_bp (mode offline)"
    fi
done

# Validasi jenis pembangunan wajib jelas
case "$BV_JENIS" in
    biner|server|pustaka|apk) ;;
    "")
        if [ "$BR_BEBAS" -eq 1 ]; then
            BV_JENIS="biner"
        else
            _eror_keluar "berries.vue" "jenis di #identitas wajib diisi (biner, server, pustaka, atau apk)"
        fi
        ;;
    *)  _eror_keluar "berries.vue" "jenis tidak dikenal: $BV_JENIS (pilih: biner, server, pustaka, atau apk)" ;;
esac

case "$BV_ARCH" in
    x86_64|arm64|ganda) ;;
    *) _eror_keluar "berries.vue" "arsitektur tidak dikenal: $BV_ARCH (pilih: x86_64, arm64, atau ganda)" ;;
esac

if [ -n "$BV_HASIL" ] && ! _valid_rel_hasil "$BV_HASIL"; then
    _eror_keluar "berries.vue" "jalur hasil harus relatif di dalam hasil/: $BV_HASIL"
fi
if [ -n "$BV_JALANKAN" ]; then
    if ! _valid_rel_hasil "$BV_JALANKAN" || [ -L "$BV_JALANKAN" ]; then
        _eror_keluar "berries.vue" "target jalankan tidak aman (harus di dalam hasil/ tanpa symlink): $BV_JALANKAN"
    fi
    printf '%s\n' "$BV_JALANKAN" > sementara/.br_jalankan_target
fi

TARGET_APK=0
[ "$BV_JENIS" = "apk" ] && TARGET_APK=1

if [ "$TARGET_APK" -eq 1 ]; then
    if [ ! -f "arsitek-vu/vue-apk-pack.vu" ] || [ ! -x "$VUE_ELF" ]; then
        _eror_keluar "berries.vue" "jenis apk membutuhkan VDK (arsitek-vu/vue-apk-pack.vu dan kompilator ELF)"
    fi
fi


for _bp in $BV_BLUEPRINTS; do
    if [ -d "blueprint/$_bp" ]; then
        _perify_dir_blueprint "blueprint/$_bp" || exit 1
    fi
done

# 0b. Resolusi blueprint jarak jauh saat status "online" (host & port tidak pernah dicetak)
_ambil_url_senyap() {
    _u="$1"
    _out="$2"
    _maks="${3:-67108864}"
    case "$_u" in
        https://*) ;;
        *) return 1 ;;
    esac
    _cek_tidak_symlink "$_out" || return 1
    command -v curl >/dev/null 2>&1 || return 127
    _dl_dir="$(dirname "$_out")"
    _cek_dir_aman "$_dl_dir" 700 || return 1
    _dl_tmp="$(mktemp "$_dl_dir/.unduh.XXXXXX")" || return 1
    if curl -fsSL --proto '=https' --proto-redir '=https' --max-redirs 3 --max-time 30 --max-filesize "$_maks" "$_u" -o "$_dl_tmp" >/dev/null 2>&1; then
        mv "$_dl_tmp" "$_out" || { rm -f "$_dl_tmp"; return 1; }
        return 0
    fi
    rm -f "$_dl_tmp"
    return 1
}

if [ "$BV_MODE" = "online" ] && [ -n "$BV_BLUEPRINTS" ]; then
    _REG_URL=""
    if [ -e "sementara/.berries_reg" ]; then
        _cek_tidak_symlink "sementara/.berries_reg" || _eror_keluar "registry Berries" "konfigurasi registry tidak boleh symlink"
        chmod 600 sementara/.berries_reg 2>/dev/null || _eror_keluar "registry Berries" "gagal mengunci izin konfigurasi registry"
        _REG_URL="$(head -n 1 sementara/.berries_reg | tr -d ' \t\r\n' | sed 's#/$##')"
    fi
    case "$_REG_URL" in
        https://*) ;;
        "") _eror_keluar "berries.vue" "konfigurasi privat registry Berries belum tersedia untuk blueprint jarak jauh" ;;
        *) _eror_keluar "registry Berries" "registry Berries untuk blueprint wajib memakai https://" ;;
    esac
    _cek_dir_aman sementara/bp_cache 700 || exit 1
    for _bp in $BV_BLUEPRINTS; do
        if [ -d "blueprint/$_bp" ]; then
            continue
        fi
        # Katalog selalu diambil ulang (HTTPS, maks 1 MiB) agar cache dapat
        # diverifikasi setiap build dan replay katalog lama terdeteksi
        # lewat kolom opsional: nama sha256 arsip kedaluwarsa_epoch versi.
        _KAT="sementara/bp_cache/.katalog.list"
        command -v br_live_update >/dev/null 2>&1 && br_live_update "perify" 1 2 "registry Berries"
        if ! _ambil_url_senyap "$_REG_URL/katalog.list" "$_KAT" 1048576; then
            rm -f "$_KAT"
            _eror_keluar "registry Berries" "eror koneksi registry Berries saat membaca katalog"
        fi
        _LINE="$(awk -v b="$_bp" '$1==b {print; exit}' "$_KAT" 2>/dev/null || true)"
        rm -f "$_KAT"
        if [ -z "$_LINE" ]; then
            _eror_keluar "registry Berries" "blueprint $_bp tidak ditemukan di katalog"
        fi
        _EXP_SHA="$(printf '%s' "$_LINE" | awk '{print $2}')"
        _ARSIP="$(printf '%s' "$_LINE" | awk '{print $3}')"
        _KAT_EXP="$(printf '%s' "$_LINE" | awk '{print $4}')"
        _KAT_VER="$(printf '%s' "$_LINE" | awk '{print $5}')"
        if ! _valid_sha256 "$_EXP_SHA" || ! _valid_arsip "$_ARSIP"; then
            _eror_keluar "registry Berries" "entri katalog tidak valid untuk $_bp"
        fi
        if [ -n "$_KAT_EXP" ]; then
            case "$_KAT_EXP" in
                *[!0-9]*) _eror_keluar "registry Berries" "kedaluwarsa katalog tidak valid untuk $_bp" ;;
            esac
            if [ "$_KAT_EXP" -le "$(date +%s)" ]; then
                _eror_keluar "registry Berries" "katalog blueprint kedaluwarsa, kemungkinan replay (ditolak)"
            fi
        fi
        if [ -n "$_KAT_VER" ]; then
            case "$_KAT_VER" in
                *[!0-9]*) _eror_keluar "registry Berries" "versi katalog tidak valid untuk $_bp" ;;
            esac
            _ver_file="sementara/bp_cache/.${_bp}.versi"
            _cek_tidak_symlink "$_ver_file" || exit 1
            _ver_lama=0
            [ -f "$_ver_file" ] && _ver_lama="$(cat "$_ver_file" 2>/dev/null || echo 0)"
            case "$_ver_lama" in ''|*[!0-9]*) _ver_lama=0 ;; esac
            if [ "$_KAT_VER" -lt "$_ver_lama" ]; then
                _eror_keluar "registry Berries" "versi katalog blueprint menurun, kemungkinan replay (ditolak)"
            fi
            printf '%s\n' "$_KAT_VER" > "$_ver_file" || exit 1
            chmod 600 "$_ver_file" 2>/dev/null || true
        fi
        # Cache hanya dipakai bila penanda hash cocok dengan katalog segar
        # dan seluruh isinya lolos Perify; selain itu unduh ulang.
        _cache="sementara/bp_cache/$_bp"
        if [ -d "$_cache" ] && [ ! -L "$_cache" ] && [ -f "$_cache/.bp_sha256" ] && [ ! -L "$_cache/.bp_sha256" ]; then
            _cache_sha="$(cat "$_cache/.bp_sha256" 2>/dev/null || true)"
            if [ "$_cache_sha" = "$_EXP_SHA" ]; then
                _perify_dir_blueprint "$_cache" || exit 1
                continue
            fi
        fi
        if [ -L "$_cache" ]; then
            _eror_keluar "registry Berries" "cache blueprint adalah symlink (ditolak)"
        fi
        _ZIP_TMP="sementara/bp_cache/$_ARSIP"
        command -v br_live_update >/dev/null 2>&1 && br_live_update "perify" 2 2 "blueprint:$_bp"
        if ! _ambil_url_senyap "$_REG_URL/paket/$_ARSIP" "$_ZIP_TMP" 67108864; then
            rm -f "$_ZIP_TMP"
            _eror_keluar "registry Berries" "eror koneksi registry Berries saat mengambil blueprint $_bp"
        fi
        _ACT_SHA="$(_sha256_berkas "$_ZIP_TMP")"
        if [ -z "$_ACT_SHA" ] || [ "$_ACT_SHA" != "$_EXP_SHA" ]; then
            rm -f "$_ZIP_TMP"
            _eror_keluar "registry Berries" "sidik SHA-256 blueprint $_bp tidak cocok, unduhan dibatalkan"
        fi
        if ! _cek_zip_aman "$_ZIP_TMP"; then
            rm -f "$_ZIP_TMP"
            _eror_keluar "registry Berries" "arsip blueprint $_bp memuat entri tidak aman (ditolak)"
        fi
        command -v unzip >/dev/null 2>&1 || { rm -f "$_ZIP_TMP"; _eror_keluar "registry Berries" "perkakas unzip belum tersedia untuk membuka blueprint $_bp"; }
        _stage_bp="$(mktemp -d "sementara/bp_cache/.stage.XXXXXX")" || { rm -f "$_ZIP_TMP"; exit 1; }
        chmod 700 "$_stage_bp" || { rm -rf "$_stage_bp" "$_ZIP_TMP"; exit 1; }
        if ! unzip -q -o "$_ZIP_TMP" -d "$_stage_bp" >/dev/null 2>&1; then
            rm -rf "$_stage_bp" "$_ZIP_TMP"
            _eror_keluar "registry Berries" "gagal membuka arsip blueprint $_bp"
        fi
        rm -f "$_ZIP_TMP"
        _cek_tidak_symlink "$_stage_bp/.bp_sha256" || { rm -rf "$_stage_bp"; exit 1; }
        printf '%s\n' "$_EXP_SHA" > "$_stage_bp/.bp_sha256" || { rm -rf "$_stage_bp"; exit 1; }
        chmod 600 "$_stage_bp/.bp_sha256" 2>/dev/null || true
        if ! _perify_dir_blueprint "$_stage_bp"; then
            rm -rf "$_stage_bp"
            exit 1
        fi
        rm -rf "$_cache"
        mv "$_stage_bp" "$_cache" || { rm -rf "$_stage_bp"; _eror_keluar "registry Berries" "gagal memasang cache blueprint $_bp"; }
    done
fi

# 1. Perify selalu aktif lebih dulu (jika eror, langsung berhenti tanpa mengompilasi/membangun)
SCORE=100
FIXED=0
if [ ! -x "$SELF_DIR/br-perify-guard.sh" ] || [ -L "$SELF_DIR/br-perify-guard.sh" ]; then
    _eror_keluar "bin/br-perify-guard.sh" "Perify guard tidak tersedia, pembangunan dihentikan (fail-closed)"
fi
if [ -x "$SELF_DIR/br-perify-guard.sh" ]; then
    _PG_FLAG=""
    [ "$BR_BEBAS" -eq 1 ] && _PG_FLAG="--bebas"
    sh "$SELF_DIR/br-perify-guard.sh" penuh --diam --saran $_PG_FLAG || exit 1
    if [ -s sementara/.perify_meta ]; then
        SCORE="$(awk '{print $1}' sementara/.perify_meta)"
        FIXED="$(awk '{print $2}' sementara/.perify_meta)"
        rm -f sementara/.perify_meta
    fi
fi

# 2. Kompilasi & Bangun sesuai jenis dari berries.vue
if [ "$TARGET_APK" -eq 1 ]; then
    command -v br_live_update >/dev/null 2>&1 && br_live_update "kompilasi" 1 4 "libvue_arm64.so"
    _cek_dir_aman hasil || exit 1
    if [ ! -f "hasil/libvue_arm64.so" ] || [ -L "hasil/libvue_arm64.so" ]; then
        _eror_keluar "hasil/libvue_arm64.so" "pustaka native ARM64 belum tersedia atau symlink"
    fi
    _OUT="sementara/.pipe_out"
    _ERR="sementara/.pipe_err"
    for _step in "2:AndroidManifest.xml:arsitek-vu/vue-axml-dyn.vu" "3:vueapp-unsigned.apk:arsitek-vu/vue-apk-pack.vu"; do
        _i="${_step%%:*}"
        _rest="${_step#*:}"
        _nm="${_rest%%:*}"
        _vu="${_rest#*:}"
        command -v br_live_update >/dev/null 2>&1 && br_live_update "kompilasi" "$_i" 4 "$_nm"
        _vu_sha="$(_perify_satu "$_vu")" || exit 1
        _cek_tidak_symlink sementara/v5_masukan.vu || exit 1
        _cek_tidak_symlink sementara/v5_keluaran.elf || exit 1
        cp -f "$_vu" sementara/v5_masukan.vu || exit 1
        [ "$(_sha256_berkas sementara/v5_masukan.vu)" = "$_vu_sha" ] || _eror_keluar "$_vu" "isi masukan kompilasi berubah setelah Perify"
        rm -f sementara/v5_keluaran.elf
        "$VUE_ELF" >"$_OUT" 2>"$_ERR" || { command -v br_cetak_eror_inti >/dev/null 2>&1 && br_cetak_eror_inti "Kompilasi" "$_vu" 1 "$_OUT" "$_ERR"; rm -f "$_OUT" "$_ERR"; exit 1; }
        [ -f sementara/v5_keluaran.elf ] && [ ! -L sementara/v5_keluaran.elf ] || _eror_keluar "$_vu" "keluaran kompilasi tidak valid"
        chmod 700 sementara/v5_keluaran.elf
        command -v br_live_update >/dev/null 2>&1 && br_live_update "bangun" "$_i" 4 "$_nm"
        ./sementara/v5_keluaran.elf >"$_OUT" 2>"$_ERR" || { command -v br_cetak_eror_inti >/dev/null 2>&1 && br_cetak_eror_inti "Bangun" "$_vu" $? "$_OUT" "$_ERR"; rm -f "$_OUT" "$_ERR"; exit 1; }
    done
    _ada_kunci=0
    for _kf in sementara/vdk_rsa_key.hex sementara/vdk_cert_der.hex sementara/vdk_spki_der.hex; do
        [ -e "$_kf" ] || [ -L "$_kf" ] && _ada_kunci=$(( _ada_kunci + 1 ))
    done
    if [ "$_ada_kunci" -ne 0 ] && [ "$_ada_kunci" -ne 3 ]; then
        _eror_keluar "sementara/vdk_rsa_key.hex" "set kunci signing tidak lengkap (fail-closed, tidak diam-diam unsigned)"
    fi
    if [ "$_ada_kunci" -eq 3 ]; then
        _cek_kunci_signing || exit 1
        command -v br_live_update >/dev/null 2>&1 && br_live_update "kompilasi" 4 4 "vueapp-signed-dyn.apk"
        _sign_sha="$(_perify_satu "arsitek-vu/vue-apk-sign-dyn.vu")" || exit 1
        _cek_tidak_symlink sementara/v5_masukan.vu || exit 1
        _cek_tidak_symlink sementara/v5_keluaran.elf || exit 1
        _cek_tidak_symlink hasil/vueapp-signed-dyn.apk || exit 1
        cp -f "arsitek-vu/vue-apk-sign-dyn.vu" sementara/v5_masukan.vu || exit 1
        [ "$(_sha256_berkas sementara/v5_masukan.vu)" = "$_sign_sha" ] || _eror_keluar "arsitek-vu/vue-apk-sign-dyn.vu" "isi penandatangan berubah setelah Perify"
        rm -f sementara/v5_keluaran.elf hasil/vueapp-signed-dyn.apk
        "$VUE_ELF" >"$_OUT" 2>"$_ERR" || exit 1
        [ -f sementara/v5_keluaran.elf ] && [ ! -L sementara/v5_keluaran.elf ] || exit 1
        chmod 700 sementara/v5_keluaran.elf
        command -v br_live_update >/dev/null 2>&1 && br_live_update "bangun" 4 4 "vueapp-signed-dyn.apk"
        ./sementara/v5_keluaran.elf >"$_OUT" 2>"$_ERR" || exit 1
        grep -q "VUE_DYN_SIGN_OK" "$_OUT" || _eror_keluar "vueapp-signed-dyn.apk" "penandatangan tidak mengonfirmasi self-verify RSA"
        [ -s hasil/vueapp-signed-dyn.apk ] && [ ! -L hasil/vueapp-signed-dyn.apk ] || _eror_keluar "vueapp-signed-dyn.apk" "APK bertanda tangan tidak dihasilkan"
    else
        command -v br_live_update >/dev/null 2>&1 && br_live_update "bangun" 4 4 "vueapp-unsigned.apk"
    fi
    rm -f "$_OUT" "$_ERR"
elif [ "$BR_BEBAS" -eq 1 ] && [ ! -f "berries.vue" ]; then
    command -v br_live_update >/dev/null 2>&1 && br_live_update "bangun" 1 1 "mode-bebas"
elif [ "$BV_JENIS" = "biner" ] || [ "$BV_JENIS" = "server" ]; then
    if [ -z "$BV_SUMBER" ] || [ ! -f "$BV_SUMBER" ]; then
        _eror_keluar "berries.vue" "sumber tidak ditemukan: ${BV_SUMBER:-kosong}"
    fi
    command -v br_live_update >/dev/null 2>&1 && br_live_update "kompilasi" 1 2 "$BV_SUMBER"
    _sumber_sha="$(_perify_satu "$BV_SUMBER")" || exit 1
    _cek_tidak_symlink sementara/v5_masukan.vu || exit 1
    _cek_tidak_symlink sementara/v5_keluaran.elf || exit 1
    cp -f "$BV_SUMBER" sementara/v5_masukan.vu || exit 1
    [ "$(_sha256_berkas sementara/v5_masukan.vu)" = "$_sumber_sha" ] || _eror_keluar "$BV_SUMBER" "isi sumber berubah setelah Perify"
    rm -f sementara/v5_keluaran.elf
    "$VUE_ELF" >/dev/null 2>&1 || _eror_keluar "$BV_SUMBER" "kompilasi ELF gagal"
    [ -f sementara/v5_keluaran.elf ] && [ ! -L sementara/v5_keluaran.elf ] || _eror_keluar "$BV_SUMBER" "keluaran kompilasi tidak valid"
    _cek_dir_aman "$BV_HASIL" || exit 1
    _BIN_OUT="${BV_JALANKAN:-$BV_HASIL/app}"
    _cek_tidak_symlink "$_BIN_OUT" || exit 1
    mv -f sementara/v5_keluaran.elf "$_BIN_OUT"
    chmod 700 "$_BIN_OUT"
    printf '%s\n' "$_BIN_OUT" > sementara/.br_jalankan_target
    command -v br_live_update >/dev/null 2>&1 && br_live_update "bangun" 2 2 "$_BIN_OUT"
fi

# 3. Menguji (VDK + uji inti dalam 1 bar tunggal)
if [ ! -x "$PERIFY_BIN" ]; then
    _eror_keluar "bin/perify-v3" "biner Perify wajib ada sebelum uji apa pun dijalankan (fail-closed)"
fi
VDK_SUITES="$(ls uji/vdk_*.sh 2>/dev/null | sort)"
INTI_VU="$(ls uji/*.vu 2>/dev/null | sort)"
TOT_UJI=0
for _x in $VDK_SUITES $INTI_VU; do TOT_UJI=$((TOT_UJI + 1)); done
CUR_UJI=0
KASUS_VDK=0
INTI_OK=0
_TO="sementara/.pipe_to"
_TE="sementara/.pipe_te"

for _sc in $VDK_SUITES; do
    CUR_UJI=$((CUR_UJI + 1))
    command -v br_live_update >/dev/null 2>&1 && br_live_update "menguji" "$CUR_UJI" "$TOT_UJI" "$_sc"
    : > "$_TO"; : > "$_TE"
    _rc=0
    sh "$_sc" >"$_TO" 2>"$_TE" || _rc=$?
    _fc="$(grep -c '^FAIL:' "$_TO" 2>/dev/null || true)"
    _oc="$(grep -c '^OK:' "$_TO" 2>/dev/null || true)"
    if [ "$_rc" -ne 0 ] || [ "$_fc" -ne 0 ]; then
        command -v br_live_clear >/dev/null 2>&1 && br_live_clear
        _fl="$(grep '^FAIL:' "$_TO" | head -n 1)"
        [ -z "$_fl" ] && _fl="exit $_rc"
        _eror_keluar "$_sc" "$_fl"
    fi
    KASUS_VDK=$((KASUS_VDK + _oc))
done

for _vu in $INTI_VU; do
    CUR_UJI=$((CUR_UJI + 1))
    command -v br_live_update >/dev/null 2>&1 && br_live_update "menguji" "$CUR_UJI" "$TOT_UJI" "$_vu"
    case "$_vu" in
        *tes_modul_json.vu)
            [ -L sementara/t.json ] && rm -f sementara/t.json
            printf '{"nama":"Budi","umur":21,"skor":-15,"kota":"Pemalang"}' > sementara/t.json
            ;;
    esac
    # Perify guard penuh di awal pipeline sudah memindai seluruh proyek
    # termasuk berkas uji ini; hash salinan diikat di bawah.
    _cek_tidak_symlink sementara/v5_masukan.vu || exit 1
    _cek_tidak_symlink sementara/v5_keluaran.elf || exit 1
    _uji_sha="$(_sha256_berkas "$_vu")"
    cp -f "$_vu" sementara/v5_masukan.vu || exit 1
    [ "$(_sha256_berkas sementara/v5_masukan.vu)" = "$_uji_sha" ] || _eror_keluar "$_vu" "isi berkas uji berubah saat disalin"
    rm -f sementara/v5_keluaran.elf
    : > "$_TO"; : > "$_TE"
    _rc=0
    "$VUE_ELF" >"$_TO" 2>"$_TE" || _rc=$?
    if [ "$_rc" -ne 0 ] || [ ! -f sementara/v5_keluaran.elf ]; then
        rm -f "$_TO" "$_TE"
        _eror_keluar "$_vu" "kompilasi gagal (exit $_rc)"
    fi
    chmod 700 sementara/v5_keluaran.elf
    ./sementara/v5_keluaran.elf >"$_TO" 2>"$_TE" || _rc=$?
    if [ "$_rc" -ne 0 ]; then
        rm -f "$_TO" "$_TE"
        _eror_keluar "$_vu" "eksekusi gagal (exit $_rc)"
    fi
    INTI_OK=$((INTI_OK + 1))
done
rm -f "$_TO" "$_TE"

command -v br_live_clear >/dev/null 2>&1 && br_live_clear
T1="$(date +%s 2>/dev/null || echo 0)"
DT=$((T1 - T0))

# Bersihkan cache sementara blueprint bila bersihkan "iya" (sumber asli di blueprint/ tetap aman)
if [ "$BV_BERSIHKAN" = "iya" ] && [ -d "sementara/bp_cache" ] && [ ! -L "sementara/bp_cache" ]; then
    rm -rf sementara/bp_cache
fi

# Kunci otomatis SHA-256 selesai
_cek_tidak_symlink sementara/.bangun_selesai || exit 1
date +%s > sementara/.bangun_selesai 2>/dev/null || : > sementara/.bangun_selesai

_RINGKAS="hasil bangun · ${TOT_UJI} berkas (${KASUS_VDK} kasus VDK + ${INTI_OK} inti) · ${BV_MODE} · skor ${SCORE}/100 · ${DT}d"
[ "$FIXED" -gt 0 ] 2>/dev/null && _RINGKAS="hasil bangun · ${TOT_UJI} berkas · ${FIXED} dirapikan · ${BV_MODE} · skor ${SCORE}/100 · ${DT}d"
if command -v br_ok_baris >/dev/null 2>&1; then
    br_ok_baris "$_RINGKAS"
else
    echo "[ok] $_RINGKAS"
fi

if [ -s sementara/.perify_saran_terakhir ]; then
    cat sementara/.perify_saran_terakhir
fi
rm -f sementara/.perify_saran_terakhir
exit 0
