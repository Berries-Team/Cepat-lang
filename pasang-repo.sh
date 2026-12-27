#!/bin/sh
set -e
URL_REPO="${1:-https://berries-team.github.io/Vue-Lang}"
PREFIX_DIR="${PREFIX:-/data/data/com.termux/files/usr}"
LIST_FILE="$PREFIX_DIR/etc/apt/sources.list.d/vuelang.list"
mkdir -p "$PREFIX_DIR/etc/apt/sources.list.d"
printf "deb [trusted=yes] %s stable main\n" "$URL_REPO" > "$LIST_FILE"
pkg update && pkg install -y vuelang
vuelang-info
