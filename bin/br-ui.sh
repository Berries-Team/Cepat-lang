#!/bin/sh
# Lapisan tampilan live berwarna tema Berries dan Intel eror Perify (Vue! VDK 2.1)
# Gaya orisinal Berries: 1 baris progres berwarna anti-wrap + penangkap akar eror + Perify intel.

BR_IS_TTY=0
if [ -t 1 ]; then
    BR_IS_TTY=1
fi

# Baca tema aktif (default: ungu; warna pink sudah dihapus total)
BR_THEME="ungu"
for _tf in "${HOME:-}/.berries_tema" ".berries_tema"; do
    if [ -n "$_tf" ] && [ -f "$_tf" ]; then
        _tv="$(tr -d ' \t\r\n' < "$_tf" 2>/dev/null || true)"
        case "$_tv" in
            ungu|biru|hijau|kuning|cyan|champagne|gold|mati) BR_THEME="$_tv"; break ;;
        esac
    fi
done
export BR_THEME

# Palet warna ANSI 256 mengikuti tema aktif (nol bocor warna pink)
if [ "$BR_IS_TTY" -eq 1 ] && [ -z "${NO_COLOR:-}" ] && [ "${TERM:-}" != "dumb" ] && [ "$BR_THEME" != "mati" ]; then
    C_RST="$(printf '\033[0m')"
    C_BOLD="$(printf '\033[1m')"
    case "$BR_THEME" in
        biru)      _c1=39;  _c2=75;  _c3=117 ;;
        hijau)     _c1=48;  _c2=84;  _c3=36  ;;
        kuning)    _c1=221; _c2=227; _c3=179 ;;
        cyan)      _c1=51;  _c2=87;  _c3=45  ;;
        champagne) _c1=223; _c2=224; _c3=180 ;;
        gold)      _c1=220; _c2=214; _c3=178 ;;
        *)         _c1=141; _c2=177; _c3=99  ;; # ungu (default)
    esac
    C_BERRY="$(printf "\033[38;5;%sm" "$_c1")"
    C_ROSE="$(printf "\033[38;5;%sm" "$_c2")"
    C_PLUM="$(printf "\033[38;5;%sm" "$_c3")"
    C_MINT="$(printf '\033[38;5;48m')"
    C_AMBER="$(printf '\033[38;5;221m')"
    C_CRIT="$(printf '\033[1;38;5;196m')"
    C_DIM="$(printf '\033[38;5;245m')"
    C_TRACK="$(printf '\033[38;5;238m')"
    BR_UNICODE=1
else
    C_RST=""; C_BOLD=""; C_BERRY=""; C_ROSE=""; C_PLUM=""
    C_MINT=""; C_AMBER=""; C_CRIT=""; C_DIM=""; C_TRACK=""
    BR_UNICODE=0
fi

BR_SPIN_IDX=0

br_term_cols() {
    _c=""
    if command -v stty >/dev/null 2>&1; then
        _st="$(stty size 2>/dev/null </dev/tty || true)"
        case "$_st" in
            *' '*) _c="${_st##* }" ;;
        esac
    fi
    if [ -z "$_c" ]; then
        _c="${COLUMNS:-}"
    fi
    if [ -z "$_c" ] && command -v tput >/dev/null 2>&1; then
        _c="$(tput cols 2>/dev/null || true)"
    fi
    case "$_c" in
        ''|*[!0-9]*) _c=50 ;;
    esac
    if [ "$_c" -gt 120 ]; then
        _c=120
    fi
    if [ "$_c" -lt 32 ]; then
        _c=32
    fi
    printf '%s' "$_c"
}

BR_SP_CH=""
br_spin_next() {
    if [ "$BR_UNICODE" -eq 1 ]; then
        case "$BR_SPIN_IDX" in
            0) BR_SP_CH='⠋' ;;
            1) BR_SP_CH='⠙' ;;
            2) BR_SP_CH='⠹' ;;
            3) BR_SP_CH='⠸' ;;
            4) BR_SP_CH='⠼' ;;
            5) BR_SP_CH='⠴' ;;
            6) BR_SP_CH='⠦' ;;
            7) BR_SP_CH='⠧' ;;
            8) BR_SP_CH='⠇' ;;
            *) BR_SP_CH='⠏' ;;
        esac
        BR_SPIN_IDX=$(((BR_SPIN_IDX + 1) % 10))
    else
        case "$BR_SPIN_IDX" in
            0) BR_SP_CH='|' ;;
            1) BR_SP_CH='/' ;;
            2) BR_SP_CH='-' ;;
            *) BR_SP_CH='\\' ;;
        esac
        BR_SPIN_IDX=$(((BR_SPIN_IDX + 1) % 4))
    fi
}

br_bar_berry() {
    _cur="$1"
    _tot="$2"
    _w="${3:-24}"
    if [ "$_tot" -le 0 ]; then
        _fill=0
    else
        _fill=$((_cur * _w / _tot))
        [ "$_fill" -gt "$_w" ] && _fill="$_w"
    fi
    _empty=$((_w - _fill))
    _i=0
    while [ "$_i" -lt "$_fill" ]; do
        if [ "$BR_UNICODE" -eq 1 ]; then
            _t1=$((_w / 3))
            _t2=$((_w * 2 / 3))
            if [ "$_i" -lt "$_t1" ]; then
                printf '%s━' "$C_BERRY"
            elif [ "$_i" -lt "$_t2" ]; then
                printf '%s━' "$C_ROSE"
            else
                printf '%s━' "$C_PLUM"
            fi
        else
            printf '#'
        fi
        _i=$((_i + 1))
    done
    if [ "$_empty" -gt 0 ]; then
        if [ "$BR_UNICODE" -eq 1 ]; then
            printf '%s╸' "$C_ROSE"
            _i=1
            while [ "$_i" -lt "$_empty" ]; do
                printf '%s─' "$C_TRACK"
                _i=$((_i + 1))
            done
        else
            _i=0
            while [ "$_i" -lt "$_empty" ]; do
                printf '.'
                _i=$((_i + 1))
            done
        fi
    fi
    printf '%s' "$C_RST"
}

br_trim() {
    _txt="$1"
    _max="$2"
    if [ "$_max" -le 3 ]; then
        printf '%s' "$(printf '%s' "$_txt" | cut -c1-"$_max")"
        return
    fi
    _len="$(printf '%s' "$_txt" | wc -c | tr -d ' ')"
    if [ "$_len" -gt "$_max" ]; then
        _cut=$((_max - 1))
        if [ "$BR_UNICODE" -eq 1 ]; then
            printf '%s…' "$(printf '%s' "$_txt" | cut -c1-"$_cut")"
        else
            printf '%s.' "$(printf '%s' "$_txt" | cut -c1-"$_cut")"
        fi
    else
        printf '%s' "$_txt"
    fi
}

br_live_update() {
    _label="$1"
    _cur="$2"
    _tot="$3"
    _item="$4"
    if [ "$BR_IS_TTY" -ne 1 ]; then
        return
    fi
    _cols="$(br_term_cols)"
    _avail=$((_cols - 2))
    _pct=0
    [ "$_tot" -gt 0 ] && _pct=$((_cur * 100 / _tot))
    br_spin_next
    _sp="$BR_SP_CH"
    _lbl_s="$(printf '%-9s' "$(printf '%s' "$_label" | cut -c1-9)")"
    _base="$(basename "$_item")"
    _base="${_base%.vu}"
    _base="${_base%.sh}"
    # Kiri: spinner(1)+sp(1)+label(9)+sp(1)=12; kanan: sp(1)+pct(4)+sp(1)+cur+slash(1)+tot
    _meta_len=$((12 + 7 + ${#2} + ${#3}))
    _name_budget=0
    if [ "$_cols" -ge 88 ]; then
        _name_budget=18
    fi
    _bar_w=$((_avail - _meta_len - _name_budget))
    [ "$_bar_w" -lt 8 ] && _bar_w=8
    [ "$_bar_w" -gt 48 ] && _bar_w=48
    _bar="$(br_bar_berry "$_cur" "$_tot" "$_bar_w")"
    if [ "$_name_budget" -gt 0 ]; then
        _max_name=$((_avail - _meta_len - _bar_w - 3))
        [ "$_max_name" -lt 6 ] && _max_name=6
        _short="$(br_trim "$_base" "$_max_name")"
        printf '\033[?7l\r\033[2K%s%s%s %s%s%s %s %s%3d%%%s %s%d/%d%s %s· %s%s\033[?7h' \
            "$C_BERRY" "$_sp" "$C_RST" \
            "$C_BOLD$C_PLUM" "$_lbl_s" "$C_RST" \
            "$_bar" \
            "$C_BOLD$C_ROSE" "$_pct" "$C_RST" \
            "$C_DIM" "$_cur" "$_tot" "$C_RST" \
            "$C_DIM" "$_short" "$C_RST"
    else
        printf '\033[?7l\r\033[2K%s%s%s %s%s%s %s %s%3d%%%s %s%d/%d%s\033[?7h' \
            "$C_BERRY" "$_sp" "$C_RST" \
            "$C_BOLD$C_PLUM" "$_lbl_s" "$C_RST" \
            "$_bar" \
            "$C_BOLD$C_ROSE" "$_pct" "$C_RST" \
            "$C_DIM" "$_cur" "$_tot" "$C_RST"
    fi
}

br_live_clear() {
    if [ "$BR_IS_TTY" -eq 1 ]; then
        printf '\r\033[K'
    fi
}

br_ok_baris() {
    _pesan="$1"
    if [ "$BR_UNICODE" -eq 1 ]; then
        printf '%s✓%s %s%s%s\n' "$C_MINT$C_BOLD" "$C_RST" "$C_DIM" "$_pesan" "$C_RST"
    else
        printf '[ok] %s\n' "$_pesan"
    fi
}

br_kode_penyebab() {
    _rc="$1"
    case "$_rc" in
        132)
            printf 'SIGILL (132) - Instruksi ilegal atau tidak didukung CPU\n'
            printf '  Penyebab : opcode AArch64/x86_64 tidak sah, lompatan ke alamat bukan kode, atau slot stack rusak.'
            ;;
        139)
            printf 'SIGSEGV (139) - Akses memori tidak sah\n'
            printf '  Penyebab : pointer nol, offset melebihi mem::alok, atau akses setelah mem::bebas.'
            ;;
        134)
            printf 'SIGABRT (134) - Proses dihentikan paksa\n'
            printf '  Penyebab : kondisi fatal di runtime atau kegagalan validasi internal.'
            ;;
        135)
            printf 'SIGBUS (135) - Perataan alamat memori tidak selaras\n'
            printf '  Penyebab : akses baca/tulis 64-bit atau 32-bit di alamat ganjil pada ARM64.'
            ;;
        136)
            printf 'SIGFPE (136) - Kesalahan aritmetika\n'
            printf '  Penyebab : pembagian dengan nol atau sisa bagi nol.'
            ;;
        127)
            printf 'Exit 127 - Berkas atau perintah tidak ditemukan\n'
            printf '  Penyebab : jalur biner salah atau berkas belum terpasang.'
            ;;
        126)
            printf 'Exit 126 - Izin eksekusi ditolak\n'
            printf '  Penyebab : berkas belum diberi izin +x.'
            ;;
        0)
            printf 'Exit 0 - Berhenti normal namun ditemukan baris FAIL pada keluaran'
            ;;
        *)
            printf 'Exit %s - Pengujian atau kompilasi berhenti dengan eror' "$_rc"
            ;;
    esac
}

br_perify_bin() {
    _dir="$1"
    _arch="$(uname -m)"
    case "$_arch" in
        aarch64|arm64) printf '%s/perify-arm64' "$_dir" ;;
        *) printf '%s/perify-x86_64' "$_dir" ;;
    esac
}

br_perify_ringkas() {
    _target="$1"
    _pbin="$(br_perify_bin "${SELF_DIR:-bin}")"
    [ -f "$_target" ] || return 0
    _alok="$(grep -c 'mem::alok(' "$_target" 2>/dev/null || true)"
    _bebas="$(grep -c 'mem::bebas(' "$_target" 2>/dev/null || true)"
    [ -z "$_alok" ] && _alok=0
    [ -z "$_bebas" ] && _bebas=0
    if [ "$_alok" -gt "$_bebas" ]; then
        printf '  %sIntel Mem%s : %sPOTENSI BOCOR%s (mem::alok=%d > mem::bebas=%d)\n' \
            "$C_PLUM" "$C_RST" "$C_AMBER$C_BOLD" "$C_RST" "$_alok" "$_bebas"
    else
        printf '  %sIntel Mem%s : seimbang (mem::alok=%d, mem::bebas=%d)\n' \
            "$C_PLUM" "$C_RST" "$_alok" "$_bebas"
    fi
    if [ -x "$_pbin" ]; then
        mkdir -p sementara
        cp -f "$_target" sementara/perify_target.vu
        _pout="$( "$_pbin" 2>&1 || true )"
        rm -f sementara/perify_target.vu
        _pclean="$(printf '%s\n' "$_pout" | sed 's/\x1b\[[0-9;]*m//g')"
        _krit="$(printf '%s\n' "$_pclean" | grep -c '\[kritis\]\|\[eror\]' || true)"
        _ring="$(printf '%s\n' "$_pclean" | grep -c '\[peringatan\] MEM-' || true)"
        if [ "$_krit" -gt 0 ]; then
            printf '  %sPerify%s    : %s%d kritis%s · %d peringatan memori\n' \
                "$C_PLUM" "$C_RST" "$C_CRIT" "$_krit" "$C_RST" "$_ring"
            printf '%s\n' "$_pclean" | grep '\[kritis\]\|\[eror\]' | head -n 3 | sed 's/^/    /'
        elif [ "$_ring" -gt 0 ]; then
            printf '  %sPerify%s    : 0 kritis · %d catatan memori mentah\n' \
                "$C_PLUM" "$C_RST" "$_ring"
        else
            printf '  %sPerify%s    : bersih (0 kritis)\n' "$C_PLUM" "$C_RST"
        fi
    fi
}

br_cetak_eror_inti() {
    _tahap="$1"
    _berkas="$2"
    _rc="$3"
    _log_out="$4"
    _log_err="$5"

    br_live_clear
    {
        printf '\n%s[EROR]%s %s\n' "$C_CRIT" "$C_RST" "$_tahap"
        printf '  %sBerkas%s    : %s\n' "$C_PLUM" "$C_RST" "$_berkas"
        printf '  %sStatus%s    : %s\n' "$C_PLUM" "$C_RST" "$(br_kode_penyebab "$_rc")"
        _inti=""
        if [ -f "$_log_out" ] && [ -s "$_log_out" ]; then
            _inti="$(grep -E '^(FAIL:|GAGAL:|EROR:|ELF_ARM64_GALAT|ELF_X86_64_GALAT|\[eror\])' "$_log_out" | head -n 5)"
        fi
        if [ -z "$_inti" ] && [ -f "$_log_err" ] && [ -s "$_log_err" ]; then
            _inti="$(head -n 5 "$_log_err")"
        fi
        if [ -z "$_inti" ] && [ -f "$_log_out" ] && [ -s "$_log_out" ]; then
            _inti="$(tail -n 3 "$_log_out")"
        fi
        if [ -n "$_inti" ]; then
            printf '  %sInti%s      :\n' "$C_PLUM" "$C_RST"
            printf '%s\n' "$_inti" | sed 's/^/    /'
        fi
        case "$_berkas" in
            *.vu) br_perify_ringkas "$_berkas" ;;
        esac
        echo ""
    } | tee -a "sementara/eror_terakhir.txt" >&2
}
