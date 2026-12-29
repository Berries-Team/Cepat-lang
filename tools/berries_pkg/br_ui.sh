#!/bin/sh
# Berries Kinetic Progress UI — Copyright (C) 2026 Viana Studio (GPL-3.0-only)

if [ -t 1 ] && [ "${NO_COLOR:-}" = "" ]; then
    BR_C_VIOLET="\033[38;5;141m"
    BR_C_LAVENDER="\033[38;5;183m"
    BR_C_OK="\033[38;5;114m"
    BR_C_ERR="\033[38;5;203m"
    BR_C_DIM="\033[38;5;244m"
    BR_C_BOLD="\033[1m"
    BR_C_RST="\033[0m"
    BR_CLR_EOL="\033[K"
    BR_IS_TTY=1
else
    BR_C_VIOLET=""
    BR_C_LAVENDER=""
    BR_C_OK=""
    BR_C_ERR=""
    BR_C_DIM=""
    BR_C_BOLD=""
    BR_C_RST=""
    BR_CLR_EOL=""
    BR_IS_TTY=0
fi

br_ui_bar() {
    _pct="$1"
    _w=12
    _fill=$(( _pct * _w / 100 ))
    _i=0
    _out=""
    while [ "$_i" -lt "$_w" ]; do
        if [ "$_i" -lt "$_fill" ]; then
            _out="${_out}▰"
        else
            _out="${_out}▱"
        fi
        _i=$(( _i + 1 ))
    done
    printf '%s' "$_out"
}

br_ui_step() {
    _stage="$1"
    _label="$2"
    _pct="$3"
    _detail="$4"
    _bar="$(br_ui_bar "$_pct")"
    if [ "$BR_IS_TTY" -eq 1 ]; then
        printf '\r%b◆%b %b%-7s%b %b%s%b %b[%s]%b %3d%% %b%s%b%b' \
            "$BR_C_VIOLET" "$BR_C_RST" \
            "$BR_C_LAVENDER" "$_stage" "$BR_C_RST" \
            "$BR_C_BOLD" "$_label" "$BR_C_RST" \
            "$BR_C_VIOLET" "$_bar" "$BR_C_RST" \
            "$_pct" \
            "$BR_C_DIM" "$_detail" "$BR_C_RST" "$BR_CLR_EOL"
    fi
}

br_ui_done() {
    _label="$1"
    _detail="$2"
    _elapsed="$3"
    if [ "$BR_IS_TTY" -eq 1 ]; then
        printf '\r%b◆%b %b[mantap]%b %b%s%b %b%s%b %b(%s)%b%b\n' \
            "$BR_C_OK" "$BR_C_RST" \
            "$BR_C_OK" "$BR_C_RST" \
            "$BR_C_BOLD" "$_label" "$BR_C_RST" \
            "$BR_C_DIM" "$_detail" "$BR_C_RST" \
            "$BR_C_LAVENDER" "$_elapsed" "$BR_C_RST" "$BR_CLR_EOL"
    else
        printf '[mantap] %s · %s (%s)\n' "$_label" "$_detail" "$_elapsed"
    fi
}

br_ui_fail() {
    _label="$1"
    _reason="$2"
    if [ "$BR_IS_TTY" -eq 1 ]; then
        printf '\r%b◆%b %b[tolak]%b %b%s%b — %s%b\n' \
            "$BR_C_ERR" "$BR_C_RST" \
            "$BR_C_ERR" "$BR_C_RST" \
            "$BR_C_BOLD" "$_label" "$BR_C_RST" \
            "$_reason" "$BR_CLR_EOL" >&2
    else
        printf '[tolak] %s — %s\n' "$_label" "$_reason" >&2
    fi
}

br_ui_info() {
    _msg="$1"
    printf '%b[info]%b %s\n' "$BR_C_LAVENDER" "$BR_C_RST" "$_msg"
}
