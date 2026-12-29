#!/bin/sh
# Berries Smart Package Manager & Auto-Fetch Engine (Hardened)
# Copyright (C) 2026 Viana Studio (GPL-3.0-only, UU No. 28/2014 ID & Title 17 U.S.C. US)

set -eu
umask 077

BR_PKG_DIR="${BR_PKG_DIR:-$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)}"
# shellcheck source=br_ui.sh
. "$BR_PKG_DIR/br_ui.sh"

BERRIES_HOME="${BERRIES_HOME:-$HOME/.berries}"
# Default aman: HTTPS wajib. HTTP/file hanya lewat opt-in eksplisit pengembangan
# (BERRIES_ALLOW_HTTP=1 / BERRIES_ALLOW_FILE=1); integritas tetap Ed25519+SHA-256.
BERRIES_REPO_URL="${BERRIES_REPO_URL:-https://viana.xmpdns.com:6045/paket}"
BERRIES_REGISTRY="$BERRIES_HOME/terpasang.list"
BERRIES_PKG_ROOT="$BERRIES_HOME/paket"
# Pubkey ter-provisioning: kunci terbundel adalah default dan di-pin sidik
# jari DER-nya. Override BERRIES_PUBKEY wajib disertai BERRIES_PUBKEY_SHA256.
BERRIES_BUNDLED_PUBKEY="$BR_PKG_DIR/viana-ed25519-pub.pem"
BERRIES_BUNDLED_PUBKEY_SHA256="1cd5e6d71a5498edff97b72f214493865e1ee0d757f09e4649457b1cfb4fdb4e"
if [ -z "${BERRIES_PUBKEY:-}" ]; then
    if [ -f "$BERRIES_BUNDLED_PUBKEY" ]; then
        BERRIES_PUBKEY="$BERRIES_BUNDLED_PUBKEY"
    else
        BERRIES_PUBKEY="$BERRIES_HOME/keys/viana-ed25519-pub.pem"
    fi
fi

br_pkg_ensure_home() {
    for _d in "$BERRIES_HOME" "$BERRIES_PKG_ROOT" "$BERRIES_HOME/keys" "$BERRIES_HOME/cache"; do
        if [ -L "$_d" ]; then
            br_ui_fail "berries" "direktori tidak boleh symlink: $_d"
            return 1
        fi
    done
    mkdir -p "$BERRIES_PKG_ROOT" "$BERRIES_HOME/keys" "$BERRIES_HOME/cache" || return 1
    chmod 700 "$BERRIES_HOME" "$BERRIES_PKG_ROOT" "$BERRIES_HOME/keys" "$BERRIES_HOME/cache" 2>/dev/null || return 1
    if [ -L "$BERRIES_REGISTRY" ]; then
        br_ui_fail "berries" "registry tidak boleh symlink: $BERRIES_REGISTRY"
        return 1
    fi
    [ -f "$BERRIES_REGISTRY" ] || : > "$BERRIES_REGISTRY"
    chmod 600 "$BERRIES_REGISTRY" 2>/dev/null || true
}

br_pkg_canon() {
    if command -v readlink >/dev/null 2>&1; then
        readlink -f "$1" 2>/dev/null || printf '%s' "$1"
    else
        printf '%s' "$1"
    fi
}

br_pkg_pubkey_fingerprint() {
    openssl pkey -pubin -in "$1" -outform DER 2>/dev/null | sha256sum | awk '{print $1}'
}

br_pkg_check_pubkey() {
    _pk="$1"
    if [ ! -f "$_pk" ] || [ -L "$_pk" ]; then
        br_ui_fail "verifikasi" "public key tidak ditemukan atau symlink: $_pk"
        return 1
    fi
    _fp="$(br_pkg_pubkey_fingerprint "$_pk")"
    case "$_fp" in
        *[!0-9a-f]*|"") br_ui_fail "verifikasi" "public key tidak valid: $_pk"; return 1 ;;
    esac
    [ "${#_fp}" -eq 64 ] || { br_ui_fail "verifikasi" "public key tidak valid: $_pk"; return 1; }
    if [ "$(br_pkg_canon "$_pk")" = "$(br_pkg_canon "$BERRIES_BUNDLED_PUBKEY")" ]; then
        if [ "$_fp" != "$BERRIES_BUNDLED_PUBKEY_SHA256" ]; then
            br_ui_fail "verifikasi" "sidik jari pubkey terbundel tidak cocok dengan pin (ditolak)"
            return 1
        fi
        return 0
    fi
    if [ -z "${BERRIES_PUBKEY_SHA256:-}" ]; then
        br_ui_fail "verifikasi" "pubkey override wajib di-pin lewat BERRIES_PUBKEY_SHA256 (ditolak)"
        return 1
    fi
    if [ "$_fp" != "$BERRIES_PUBKEY_SHA256" ]; then
        br_ui_fail "verifikasi" "sidik jari pubkey tidak cocok dengan BERRIES_PUBKEY_SHA256 (ditolak)"
        return 1
    fi
    return 0
}

br_pkg_tree_hash() {
    # Hash terikat seluruh pohon paket: path relatif + sha256 tiap berkas.
    command -v python3 >/dev/null 2>&1 || return 1
    python3 - "$1" <<'PY'
import hashlib, os, sys
root = sys.argv[1]
h = hashlib.sha256()
for dp, dns, fns in os.walk(root):
    dns.sort()
    for d in dns:
        if os.path.islink(os.path.join(dp, d)):
            sys.exit(1)
    for fn in sorted(fns):
        fp = os.path.join(dp, fn)
        if os.path.islink(fp) or not os.path.isfile(fp):
            sys.exit(1)
        rel = os.path.relpath(fp, root).replace(os.sep, "/")
        fh = hashlib.sha256()
        with open(fp, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                fh.update(chunk)
        h.update(rel.encode() + b"\0" + fh.hexdigest().encode() + b"\n")
print(h.hexdigest())
PY
}

br_pkg_valid_id() {
    _val="$1"
    [ -n "$_val" ] || return 1
    case "$_val" in
        *[!a-zA-Z0-9_-]*|-*) return 1 ;;
    esac
    return 0
}

br_pkg_valid_relpath() {
    _p="$1"
    [ -n "$_p" ] || return 1
    case "$_p" in
        /*|../*|*/../*|*/..|..) return 1 ;;
        *//*) return 1 ;;
        *[!a-zA-Z0-9_./-]*) return 1 ;;
    esac
    return 0
}

br_pkg_valid_version() {
    _v="$1"
    [ -n "$_v" ] || return 1
    case "$_v" in
        *[!0-9.]*|.*|*.) return 1 ;;
    esac
    return 0
}

br_pkg_ver_lt() {
    # Return 0 (true) jika versi v1 < v2 secara numerik per-segmen
    _v1="$1"
    _v2="$2"
    awk -v a="$_v1" -v b="$_v2" 'BEGIN {
        na = split(a, pa, ".");
        nb = split(b, pb, ".");
        m = (na > nb) ? na : nb;
        for (i = 1; i <= m; i++) {
            va = (i <= na) ? pa[i] + 0 : 0;
            vb = (i <= nb) ? pb[i] + 0 : 0;
            if (va < vb) exit 0;
            if (va > vb) exit 1;
        }
        exit 1;
    }'
}

br_pkg_manifest_get() {
    _mf="$1"
    _key="$2"
    awk -v k="$_key" '
        index($0, k "=") == 1 {
            print substr($0, length(k) + 2);
            exit;
        }
    ' "$_mf"
}

br_pkg_check_tar_safe() {
    _archive="$1"
    _reject_manifest="${2:-0}"
    [ -f "$_archive" ] || return 1
    _max_bytes="${BERRIES_MAX_EXTRACT_BYTES:-268435456}"
    _max_entries="${BERRIES_MAX_ENTRIES:-10000}"
    if command -v python3 >/dev/null 2>&1; then
        python3 - "$_archive" "$_max_bytes" "$_max_entries" "$_reject_manifest" <<'PY'
import sys, tarfile
arch, max_b, max_n, rej_m = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4] == "1"
try:
    total = 0
    count = 0
    with tarfile.open(arch, "r:gz") as tf:
        for m in tf.getmembers():
            count += 1
            if count > max_n:
                sys.exit(1)
            name = m.name or ""
            if name.startswith("/") or name.startswith("\\") or name.startswith("-"):
                sys.exit(1)
            if "\x00" in name or "\r" in name or "\n" in name:
                sys.exit(1)
            parts = [p for p in name.replace("\\", "/").split("/") if p not in ("", ".")]
            if ".." in parts:
                sys.exit(1)
            if rej_m and len(parts) >= 1 and parts[0] in ("manifest.br", "manifest.br.sig"):
                sys.exit(1)
            if m.issym() or m.islnk() or m.ischr() or m.isblk() or m.isfifo():
                sys.exit(1)
            total += max(0, int(m.size or 0))
            if total > max_b:
                sys.exit(1)
except Exception:
    sys.exit(1)
PY
        return $?
    fi
    _bad="$(tar -tzf "$_archive" 2>/dev/null | awk '
        /^\// || /^-/ || /(^|\/)\.\.(\/|$)/ || /\r/ { bad=1 }
        END { print bad+0 }
    ')"
    [ "$_bad" = "0" ] || return 1
    _tv="$(tar -tvzf "$_archive" 2>/dev/null | awk '
        NF < 6 { bad=1 }
        /^[lhcbps]/ { bad=1 }
        END { print bad+0 }
    ')"
    [ "$_tv" = "0" ]
}

br_pkg_now_ms() {
    if command -v python3 >/dev/null 2>&1; then
        python3 -c 'import time; print(int(time.perf_counter()*1000))'
    else
        echo "0"
    fi
}

br_pkg_fmt_elapsed() {
    _ms="$1"
    _sec=$(( _ms / 1000 ))
    _rem=$(( _ms % 1000 ))
    printf '%d.%03ds' "$_sec" "$_rem"
}

br_pkg_gen_keys() {
    _out_dir="$1"
    if [ -L "$_out_dir" ]; then
        br_ui_fail "kunci Ed25519" "direktori keluaran tidak boleh symlink: $_out_dir"
        return 1
    fi
    mkdir -p "$_out_dir" || return 1
    chmod 700 "$_out_dir" 2>/dev/null || return 1
    for _kf in "$_out_dir/viana-ed25519-priv.pem" "$_out_dir/viana-ed25519-pub.pem"; do
        if [ -e "$_kf" ] || [ -L "$_kf" ]; then
            br_ui_fail "kunci Ed25519" "berkas kunci sudah ada, menolak menimpa: $_kf"
            return 1
        fi
    done
    ( umask 077; openssl genpkey -algorithm ED25519 -out "$_out_dir/viana-ed25519-priv.pem" 2>/dev/null ) || return 1
    chmod 600 "$_out_dir/viana-ed25519-priv.pem" || return 1
    openssl pkey -in "$_out_dir/viana-ed25519-priv.pem" -pubout -out "$_out_dir/viana-ed25519-pub.pem" 2>/dev/null || return 1
    br_ui_done "kunci Ed25519" "dibuat di $_out_dir" "ok"
}

br_pkg_pack() {
    _src_dir="$1"
    _name="$2"
    _ver="$3"
    _entry_cmd="$4"
    _entry_script="$5"
    _privkey="$6"
    _out_vpkg="$7"

    br_pkg_valid_id "$_name" || { br_ui_fail "kemas" "nama paket tidak valid: $_name"; return 1; }
    br_pkg_valid_id "$_entry_cmd" || { br_ui_fail "kemas" "entry_cmd tidak valid: $_entry_cmd"; return 1; }
    br_pkg_valid_relpath "$_entry_script" || { br_ui_fail "kemas" "entry_script tidak aman: $_entry_script"; return 1; }
    br_pkg_valid_version "$_ver" || { br_ui_fail "kemas" "versi tidak valid: $_ver"; return 1; }

    if [ ! -f "$_privkey" ] || [ -L "$_privkey" ]; then
        br_ui_fail "kemas" "kunci privat tidak ditemukan atau symlink: $_privkey"
        return 1
    fi
    if [ -L "$_src_dir" ] || [ ! -d "$_src_dir" ]; then
        br_ui_fail "kemas" "direktori sumber tidak valid atau symlink: $_src_dir"
        return 1
    fi
    if [ -n "$(find "$_src_dir" -type l -print 2>/dev/null | head -n 1)" ]; then
        br_ui_fail "kemas" "direktori sumber memuat symlink (ditolak)"
        return 1
    fi
    if [ -L "$_out_vpkg" ]; then
        br_ui_fail "kemas" "berkas keluaran tidak boleh symlink: $_out_vpkg"
        return 1
    fi
    _ttl_hari="${BERRIES_PKG_TTL_HARI:-365}"
    case "$_ttl_hari" in
        ''|*[!0-9]*|0) br_ui_fail "kemas" "BERRIES_PKG_TTL_HARI tidak valid"; return 1 ;;
    esac

    _t0="$(br_pkg_now_ms)"
    _tmp="$(mktemp -d)"
    trap 'rm -rf "$_tmp"' EXIT

    br_ui_step "kemas" "$_name $_ver" 25 "membuat payload"
    tar -C "$_src_dir" -czf "$_tmp/payload.tar.gz" .
    _sha="$(sha256sum "$_tmp/payload.tar.gz" | awk '{print $1}')"

    br_ui_step "kemas" "$_name $_ver" 60 "menulis manifest.br"
    _dibuat="$(date +%s)"
    _kedaluwarsa=$(( _dibuat + _ttl_hari * 86400 ))
    cat > "$_tmp/manifest.br" <<EOF
nama=$_name
versi=$_ver
entry_cmd=$_entry_cmd
entry_script=$_entry_script
sha256=$_sha
dibuat=$_dibuat
kedaluwarsa=$_kedaluwarsa
EOF

    br_ui_step "kemas" "$_name $_ver" 85 "tanda tangan Ed25519"
    openssl pkeyutl -sign -inkey "$_privkey" -rawin -in "$_tmp/manifest.br" -out "$_tmp/manifest.br.sig"
    tar -C "$_tmp" -czf "$_out_vpkg" manifest.br manifest.br.sig payload.tar.gz

    rm -rf "$_tmp"
    trap - EXIT
    _t1="$(br_pkg_now_ms)"
    br_ui_done "$_name $_ver" "dikemas ke $(basename "$_out_vpkg")" "$(br_pkg_fmt_elapsed $(( _t1 - _t0 )))"
}

br_pkg_verify_file() {
    _vpkg="$1"
    _pubkey="$2"
    _tmp="$3"

    if [ ! -f "$_vpkg" ] || [ -L "$_vpkg" ]; then
        br_ui_fail "verifikasi" "file tidak ditemukan atau symlink: $_vpkg"
        return 1
    fi
    br_pkg_check_pubkey "$_pubkey" || return 1

    if ! br_pkg_check_tar_safe "$_vpkg"; then
        br_ui_fail "$(basename "$_vpkg")" "arsip .vpkg memuat entri tidak aman (ditolak)"
        return 1
    fi

    tar -C "$_tmp" -xzf "$_vpkg" --no-same-owner 2>/dev/null || { br_ui_fail "verifikasi" "arsip .vpkg rusak"; return 1; }
    for _f in manifest.br manifest.br.sig payload.tar.gz; do
        [ -f "$_tmp/$_f" ] || { br_ui_fail "verifikasi" "berkas wajib hilang: $_f"; return 1; }
        [ ! -L "$_tmp/$_f" ] || { br_ui_fail "verifikasi" "berkas wajib tidak boleh symlink: $_f"; return 1; }
    done

    br_ui_step "verif" "$(basename "$_vpkg")" 40 "cek signature Ed25519"
    openssl pkeyutl -verify -pubin -inkey "$_pubkey" -rawin \
        -in "$_tmp/manifest.br" -sigfile "$_tmp/manifest.br.sig" >/dev/null 2>&1 || {
        br_ui_fail "$(basename "$_vpkg")" "tanda tangan TIDAK VALID (ditolak)"
        return 1
    }

    if ! awk '/\r/ || /\|/ {exit 1} /^[a-zA-Z0-9_]+=/ {k=substr($0,1,index($0,"=")-1); if (seen[k]++) exit 1}' "$_tmp/manifest.br"; then
        br_ui_fail "$(basename "$_vpkg")" "manifest.br duplikat kunci atau karakter terlarang (ditolak)"
        return 1
    fi

    # Anti-replay: manifest bertanda tangan wajib punya masa berlaku.
    _exp_ts="$(br_pkg_manifest_get "$_tmp/manifest.br" kedaluwarsa)"
    _made_ts="$(br_pkg_manifest_get "$_tmp/manifest.br" dibuat)"
    if [ -z "$_exp_ts" ] || [ -z "$_made_ts" ]; then
        if [ "${BERRIES_ALLOW_LEGACY_MANIFEST:-0}" != "1" ]; then
            br_ui_fail "$(basename "$_vpkg")" "manifest tanpa dibuat/kedaluwarsa ditolak (anti-replay; BERRIES_ALLOW_LEGACY_MANIFEST=1 untuk paket lama)"
            return 1
        fi
    else
        case "$_exp_ts$_made_ts" in
            *[!0-9]*)
                br_ui_fail "$(basename "$_vpkg")" "stempel waktu manifest tidak valid (ditolak)"
                return 1
                ;;
        esac
        _now_ts="$(date +%s)"
        if [ "$_exp_ts" -le "$_now_ts" ]; then
            br_ui_fail "$(basename "$_vpkg")" "manifest kedaluwarsa, kemungkinan replay versi lama (ditolak)"
            return 1
        fi
        if [ "$_made_ts" -gt $(( _now_ts + 86400 )) ]; then
            br_ui_fail "$(basename "$_vpkg")" "manifest dari masa depan (ditolak)"
            return 1
        fi
    fi

    br_ui_step "verif" "$(basename "$_vpkg")" 75 "cek SHA-256 payload"
    _exp="$(br_pkg_manifest_get "$_tmp/manifest.br" sha256)"
    _got="$(sha256sum "$_tmp/payload.tar.gz" | awk '{print $1}')"
    if [ -z "$_exp" ] || [ "$_exp" != "$_got" ]; then
        br_ui_fail "$(basename "$_vpkg")" "checksum SHA-256 berubah (ditolak)"
        return 1
    fi

    if ! br_pkg_check_tar_safe "$_tmp/payload.tar.gz" 1; then
        br_ui_fail "$(basename "$_vpkg")" "payload memuat path traversal/symlink berbahaya (ditolak)"
        return 1
    fi
    return 0
}

br_pkg_find_perify() {
    _root="$(CDPATH= cd -- "$BR_PKG_DIR/../.." 2>/dev/null && pwd || pwd)"
    case "$(uname -m)" in
        aarch64|arm64)
            for _cand in "${BR_PERIFY_BIN:-}" "$_root/bin/perify-v3-arm64" "$_root/bin/perify-arm64"; do
                [ -n "$_cand" ] && [ -x "$_cand" ] && { printf '%s' "$_cand"; return 0; }
            done
            ;;
        *)
            for _cand in "${BR_PERIFY_BIN:-}" "$_root/bin/perify-v3-x86_64" "$_root/bin/perify-x86_64"; do
                [ -n "$_cand" ] && [ -x "$_cand" ] && { printf '%s' "$_cand"; return 0; }
            done
            ;;
    esac
    return 1
}

br_pkg_perify_stage() {
    # Perify wajib untuk setiap paket: .vu/.VU dipindai Perify native
    # (fallback Perify Python hanya bila biner native tidak dapat jalan),
    # .sh dicek sintaks, biner/executable asing ditolak, symlink ditolak.
    # Nama berkas ditangani NUL-aman lewat python3; tanpa python3 = gagal.
    _stage_dir="$1"
    _pkg_name="$2"
    if ! command -v python3 >/dev/null 2>&1; then
        br_ui_fail "$_pkg_name" "python3 wajib untuk pemindaian Perify paket (fail-closed)"
        return 1
    fi
    _pbin="$(br_pkg_find_perify 2>/dev/null || true)"
    _root_pv="$(CDPATH= cd -- "$BR_PKG_DIR/../.." 2>/dev/null && pwd || pwd)"
    _perify_py=""
    [ -f "$_root_pv/bin/br-perify-v2.py" ] && _perify_py="$_root_pv/bin/br-perify-v2.py"
    if [ -z "$_pbin" ] && [ -z "$_perify_py" ]; then
        br_ui_fail "$_pkg_name" "Perify tidak tersedia, paket ditolak (fail-closed)"
        return 1
    fi
    if ! python3 - "$_stage_dir" "$_pbin" "$_perify_py" "${BERRIES_ALLOW_BIN:-0}" <<'PY'
import hashlib, os, subprocess, sys
stage, pbin, perify_py, allow_bin = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4] == "1"
files = []
for dp, dns, fns in os.walk(stage):
    for d in dns:
        if os.path.islink(os.path.join(dp, d)):
            print("symlink direktori di paket", file=sys.stderr); sys.exit(1)
    for fn in fns:
        fp = os.path.join(dp, fn)
        if os.path.islink(fp) or not os.path.isfile(fp):
            print("symlink/berkas tidak reguler di paket: " + fn, file=sys.stderr); sys.exit(1)
        files.append(fp)
def digest(fp):
    h = hashlib.sha256()
    with open(fp, "rb") as f:
        for c in iter(lambda: f.read(65536), b""):
            h.update(c)
    return h.hexdigest()
if not any(fp.lower().endswith(('.vu','.sh')) for fp in files):
    print('paket tanpa berkas .vu/.sh yang dapat dipindai Perify', file=sys.stderr); sys.exit(1)
before = {fp: digest(fp) for fp in files}
for fp in files:
    low = fp.lower()
    with open(fp, "rb") as f:
        magic = f.read(4)
    is_exec = bool(os.stat(fp).st_mode & 0o111)
    if low.endswith(".vu"):
        rc = 127
        if pbin:
            rc = subprocess.run([pbin, fp], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode
        if rc >= 128 or rc == 127:
            if perify_py:
                rc = subprocess.run([sys.executable, perify_py, fp], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode
        if rc != 0:
            print("ditolak Perify: " + os.path.basename(fp), file=sys.stderr); sys.exit(1)
    elif low.endswith(".sh"):
        import re as _re
        _txt = open(fp, "r", encoding="utf-8", errors="strict").read()
        if _re.search(r"rm\s+-[a-zA-Z]*r[a-zA-Z]*f|chmod\s+0?777|curl[^|]*\|\s*(sh|bash)|wget[^|]*\|\s*(sh|bash)", _txt):
            print("pola shell berbahaya ditolak Perify: " + os.path.basename(fp), file=sys.stderr); sys.exit(1)
        if subprocess.run(["sh", "-n", fp], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode != 0:
            print("sintaks shell tidak valid: " + os.path.basename(fp), file=sys.stderr); sys.exit(1)
    elif magic == b"\x7fELF" or low.endswith((".so", ".elf", ".bin", ".o", ".a")) or is_exec:
        if not allow_bin:
            print("berkas executable/biner asing ditolak: " + os.path.basename(fp), file=sys.stderr); sys.exit(1)
# Hash terikat: isi tidak boleh berubah selama pemindaian.
for fp in files:
    if digest(fp) != before[fp]:
        print("isi paket berubah saat pemindaian Perify", file=sys.stderr); sys.exit(1)
PY
    then
        br_ui_fail "$_pkg_name" "ditolak Perify/pemindaian paket (lihat pesan di atas)"
        return 1
    fi
    return 0
}

br_pkg_install() {
    _vpkg="$1"
    _pubkey="${2:-$BERRIES_PUBKEY}"
    _expected_name="${3:-}"
    br_pkg_ensure_home || return 1

    _t0="$(br_pkg_now_ms)"
    _tmp="$(mktemp -d)"
    if ! br_pkg_verify_file "$_vpkg" "$_pubkey" "$_tmp"; then
        rm -rf "$_tmp"
        return 1
    fi

    _name="$(br_pkg_manifest_get "$_tmp/manifest.br" nama)"
    _ver="$(br_pkg_manifest_get "$_tmp/manifest.br" versi)"
    _cmd="$(br_pkg_manifest_get "$_tmp/manifest.br" entry_cmd)"
    _scr="$(br_pkg_manifest_get "$_tmp/manifest.br" entry_script)"

    if ! br_pkg_valid_id "$_name"; then
        br_ui_fail "pasang" "nama paket di manifest tidak aman: $_name"
        rm -rf "$_tmp"
        return 1
    fi
    if [ -n "$_expected_name" ] && [ "$_name" != "$_expected_name" ]; then
        br_ui_fail "pasang" "nama paket di manifest ($_name) tidak cocok dengan yang diminta ($_expected_name)"
        rm -rf "$_tmp"
        return 1
    fi
    if ! br_pkg_valid_id "$_cmd"; then
        br_ui_fail "pasang" "entry_cmd di manifest tidak aman: $_cmd"
        rm -rf "$_tmp"
        return 1
    fi
    if ! br_pkg_valid_relpath "$_scr"; then
        br_ui_fail "pasang" "entry_script di manifest tidak aman: $_scr"
        rm -rf "$_tmp"
        return 1
    fi
    if ! br_pkg_valid_version "$_ver"; then
        br_ui_fail "pasang" "versi di manifest tidak valid: $_ver"
        rm -rf "$_tmp"
        return 1
    fi

    # Proteksi anti-hijack entry_cmd (tolak jika dipakai paket lain)
    _cmd_owner="$(awk -F'|' -v c="$_cmd" -v n="$_name" '$3==c && $1!=n {print $1; exit}' "$BERRIES_REGISTRY")"
    if [ -n "$_cmd_owner" ]; then
        br_ui_fail "$_name" "perintah 'br $_cmd' sudah dipakai oleh paket '$_cmd_owner' (ditolak)"
        rm -rf "$_tmp"
        return 1
    fi

    # Proteksi anti-downgrade (kecuali BERRIES_ALLOW_DOWNGRADE=1)
    _old_ver="$(awk -F'|' -v n="$_name" '$1==n {print $2; exit}' "$BERRIES_REGISTRY")"
    if [ -n "$_old_ver" ] && [ "${BERRIES_ALLOW_DOWNGRADE:-0}" != "1" ]; then
        if br_pkg_ver_lt "$_ver" "$_old_ver"; then
            br_ui_fail "$_name $_ver" "downgrade ditolak (terpasang: $_old_ver)"
            rm -rf "$_tmp"
            return 1
        fi
    fi

    br_ui_step "rakit" "$_name $_ver" 90 "memasang ke registry"
    _dest="$BERRIES_PKG_ROOT/$_name"
    if [ -L "$_dest" ]; then
        br_ui_fail "$_name" "direktori tujuan paket adalah symlink (ditolak)"
        rm -rf "$_tmp"
        return 1
    fi
    _stage="$(mktemp -d "$BERRIES_PKG_ROOT/.staging.XXXXXX")" || { rm -rf "$_tmp"; return 1; }
    chmod 700 "$_stage" || { rm -rf "$_stage" "$_tmp"; return 1; }
    tar -C "$_stage" -xzf "$_tmp/payload.tar.gz" --no-same-owner || { rm -rf "$_stage" "$_tmp"; return 1; }
    if [ ! -f "$_stage/$_scr" ] || [ -L "$_stage/$_scr" ]; then
        br_ui_fail "$_name" "entry_script tidak ditemukan atau symlink di payload: $_scr"
        rm -rf "$_stage" "$_tmp"
        return 1
    fi
    if ! br_pkg_perify_stage "$_stage" "$_name"; then
        rm -rf "$_stage" "$_tmp"
        return 1
    fi
    cp "$_tmp/manifest.br" "$_stage/manifest.br"
    cp "$_tmp/manifest.br.sig" "$_stage/manifest.br.sig"
    rm -rf "$_tmp"
    _entry_sha="$(sha256sum "$_stage/$_scr" | awk '{print $1}')"
    _manifest_sha="$(sha256sum "$_stage/manifest.br" | awk '{print $1}')"
    _tree_sha="$(br_pkg_tree_hash "$_stage")" || { rm -rf "$_stage"; br_ui_fail "$_name" "gagal mengikat hash pohon paket"; return 1; }

    _bak="$(mktemp -d "$BERRIES_PKG_ROOT/.bak.XXXXXX")" || { rm -rf "$_stage"; return 1; }
    rmdir "$_bak"
    if [ -e "$_dest" ]; then
        mv "$_dest" "$_bak"
    fi
    if ! mv "$_stage" "$_dest"; then
        [ -e "$_bak" ] && mv "$_bak" "$_dest"
        rm -rf "$_stage"
        br_ui_fail "$_name $_ver" "gagal menukar direktori paket secara atomik"
        return 1
    fi
    rm -rf "$_bak"

    _reg_tmp="$(mktemp "$BERRIES_HOME/.registry.XXXXXX")" || return 1
    awk -F'|' -v n="$_name" '$1 != n { print }' "$BERRIES_REGISTRY" > "$_reg_tmp" 2>/dev/null || : > "$_reg_tmp"
    printf '%s|%s|%s|%s|%s|%s|%s|%s\n' "$_name" "$_ver" "$_cmd" "$_scr" "$_dest" "$_entry_sha" "$_manifest_sha" "$_tree_sha" >> "$_reg_tmp"
    chmod 600 "$_reg_tmp" 2>/dev/null || true
    mv "$_reg_tmp" "$BERRIES_REGISTRY"

    _t1="$(br_pkg_now_ms)"
    br_ui_done "$_name $_ver" "terpasang (perintah: br $_cmd)" "$(br_pkg_fmt_elapsed $(( _t1 - _t0 )))"
}

br_pkg_fetch() {
    _name="$1"
    _pubkey="${2:-$BERRIES_PUBKEY}"
    br_pkg_ensure_home || return 1

    if ! br_pkg_valid_id "$_name"; then
        br_ui_fail "unduh" "nama paket tidak valid: $_name"
        return 1
    fi
    br_pkg_check_pubkey "$_pubkey" || return 1

    _proto=""
    case "$BERRIES_REPO_URL" in
        https://*) _proto="https" ;;
        http://*)
            if [ "${BERRIES_ALLOW_HTTP:-0}" != "1" ]; then
                br_ui_fail "unduh $_name" "HTTP polos ditolak; pakai HTTPS (BERRIES_ALLOW_HTTP=1 hanya untuk pengembangan lokal)"
                return 1
            fi
            br_ui_info "peringatan: memakai koneksi HTTP ke server Berries; integritas tetap dijaga Ed25519 + SHA-256"
            _proto="http"
            ;;
        file://*)
            if [ "${BERRIES_ALLOW_FILE:-0}" != "1" ]; then
                br_ui_fail "unduh $_name" "skema file:// ditolak di produksi (BERRIES_ALLOW_FILE=1 hanya untuk pengembangan lokal)"
                return 1
            fi
            _proto="file"
            ;;
        *)
            br_ui_fail "unduh $_name" "skema server Berries tidak didukung"
            return 1
            ;;
    esac

    _url="$BERRIES_REPO_URL/$_name/latest.vpkg"
    _out="$BERRIES_HOME/cache/${_name}.vpkg"
    if [ -L "$_out" ]; then
        br_ui_fail "unduh $_name" "berkas cache adalah symlink (ditolak)"
        return 1
    fi
    _dl_tmp="$(mktemp "$BERRIES_HOME/cache/.unduh.XXXXXX")" || return 1
    br_ui_step "unduh" "$_name" 15 "dari server Berries"
    if ! curl -fsSL --proto "=$_proto" --proto-redir "=$_proto" --max-redirs 3 --max-time 60 --max-filesize 67108864 "$_url" -o "$_dl_tmp" 2>/dev/null; then
        rm -f "$_dl_tmp"
        br_ui_fail "unduh $_name" "gagal mengunduh dari server Berries"
        return 1
    fi
    mv "$_dl_tmp" "$_out" || { rm -f "$_dl_tmp"; return 1; }
    br_pkg_install "$_out" "$_pubkey" "$_name" || { rm -f "$_out"; return 1; }
}

br_pkg_is_installed() {
    _name="$1"
    [ -f "$BERRIES_REGISTRY" ] || return 1
    br_pkg_valid_id "$_name" || return 1
    awk -F'|' -v n="$_name" '$1==n {found=1; exit} END {exit !found}' "$BERRIES_REGISTRY"
}

br_pkg_dispatch() {
    _cmd="$1"
    shift || true
    br_pkg_ensure_home || return 1
    if ! br_pkg_valid_id "$_cmd"; then
        br_ui_fail "br $_cmd" "nama perintah tidak valid"
        return 1
    fi
    _line="$(awk -F'|' -v c="$_cmd" '$3==c {print; exit}' "$BERRIES_REGISTRY")"
    if [ -z "$_line" ]; then
        br_ui_fail "br $_cmd" "paket '$_cmd' belum terpasang — jalankan: br unduh $_cmd"
        return 1
    fi
    _pname="$(printf '%s' "$_line" | cut -d'|' -f1)"
    _pver="$(printf '%s' "$_line" | cut -d'|' -f2)"
    _scr="$(printf '%s' "$_line" | cut -d'|' -f4)"
    _dest="$(printf '%s' "$_line" | cut -d'|' -f5)"
    _entry_sha="$(printf '%s' "$_line" | cut -d'|' -f6)"
    _manifest_sha="$(printf '%s' "$_line" | cut -d'|' -f7)"
    _tree_sha="$(printf '%s' "$_line" | cut -d'|' -f8)"
    if ! br_pkg_valid_relpath "$_scr" || [ -z "$_scr" ]; then
        br_ui_fail "br $_cmd" "entry script tidak valid: $_scr"
        return 1
    fi
    case "$_dest" in
        "$BERRIES_PKG_ROOT"/*) ;;
        *)
            br_ui_fail "br $_cmd" "direktori paket di luar registry: $_dest"
            return 1
            ;;
    esac
    if [ -L "$_dest" ] || [ ! -d "$_dest" ]; then
        br_ui_fail "br $_cmd" "direktori paket tidak valid atau symlink: $_dest"
        return 1
    fi
    if [ ! -f "$_dest/$_scr" ] || [ -L "$_dest/$_scr" ]; then
        br_ui_fail "br $_cmd" "entry script tidak ditemukan atau symlink: $_dest/$_scr"
        return 1
    fi
    # Verifikasi ulang sebelum dispatch (T-02): signature manifest dengan
    # pubkey ter-pin + hash entry/manifest/pohon terikat sejak install
    # (saat Perify memindai). Paket lama tanpa hash wajib dipasang ulang.
    if [ -z "$_entry_sha" ] || [ -z "$_manifest_sha" ] || [ -z "$_tree_sha" ]; then
        if [ "${BERRIES_ALLOW_LEGACY_MANIFEST:-0}" != "1" ]; then
            br_ui_fail "br $_cmd" "paket lama tanpa hash terikat; pasang ulang paket ini (ditolak)"
            return 1
        fi
    else
        br_pkg_check_pubkey "$BERRIES_PUBKEY" || return 1
        for _mf in "$_dest/manifest.br" "$_dest/manifest.br.sig"; do
            if [ ! -f "$_mf" ] || [ -L "$_mf" ]; then
                br_ui_fail "br $_cmd" "manifest paket hilang atau symlink (ditolak)"
                return 1
            fi
        done
        if ! openssl pkeyutl -verify -pubin -inkey "$BERRIES_PUBKEY" -rawin \
            -in "$_dest/manifest.br" -sigfile "$_dest/manifest.br.sig" >/dev/null 2>&1; then
            br_ui_fail "br $_cmd" "tanda tangan manifest paket TIDAK VALID (ditolak)"
            return 1
        fi
        _m_nama="$(br_pkg_manifest_get "$_dest/manifest.br" nama)"
        _m_versi="$(br_pkg_manifest_get "$_dest/manifest.br" versi)"
        _m_scr="$(br_pkg_manifest_get "$_dest/manifest.br" entry_script)"
        if [ "$_m_nama" != "$_pname" ] || [ "$_m_versi" != "$_pver" ] || [ "$_m_scr" != "$_scr" ]; then
            br_ui_fail "br $_cmd" "manifest paket tidak cocok dengan registry (ditolak)"
            return 1
        fi
        _now_entry="$(sha256sum "$_dest/$_scr" | awk '{print $1}')"
        _now_manifest="$(sha256sum "$_dest/manifest.br" | awk '{print $1}')"
        _now_tree="$(br_pkg_tree_hash "$_dest")" || { br_ui_fail "br $_cmd" "gagal memverifikasi hash pohon paket"; return 1; }
        if [ "$_now_entry" != "$_entry_sha" ] || [ "$_now_manifest" != "$_manifest_sha" ] || [ "$_now_tree" != "$_tree_sha" ]; then
            br_ui_fail "br $_cmd" "isi paket berubah sejak dipasang & dipindai Perify (ditolak)"
            return 1
        fi
    fi
    if ! br_pkg_perify_stage "$_dest" "$_cmd"; then
        return 1
    fi
    sh "$_dest/$_scr" "$@"
}

br_pkg_auto_resolve() {
    _vu_file="$1"
    _local_stdlib="${2:-./stdlib}"
    _pubkey="${3:-$BERRIES_PUBKEY}"
    [ -f "$_vu_file" ] || { br_ui_fail "resolve" "file tidak ada: $_vu_file"; return 1; }

    _mods="$(sed -n 's/^[[:space:]]*masukan[[:space:]]*<\([a-zA-Z0-9_]*\)>.*/\1/p' "$_vu_file" | sort -u)"
    for _m in $_mods; do
        case "$_m" in
            arus|mem|teks|berkas|bit) continue ;;
        esac
        if [ -d "$_local_stdlib/$_m" ] || [ -f "$_local_stdlib/${_m}.vu" ]; then
            continue
        fi
        if br_pkg_is_installed "$_m"; then
            continue
        fi
        br_ui_info "modul <$_m> tidak ada di lokal — otomatis unduh & verifikasi..."
        br_pkg_fetch "$_m" "$_pubkey" || return 1
    done
    return 0
}
