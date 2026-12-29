#!/bin/sh
set -eu
ROOT="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
export BR_PKG_DIR="$ROOT/tools/berries_pkg"
export BERRIES_HOME="$HOME/.berries"
export BERRIES_REPO_URL="${BERRIES_REPO_URL:-https://viana.xmpdns.com:6045/paket}"
export BERRIES_PUBKEY="$ROOT/tools/berries_pkg/viana-ed25519-pub.pem"

. "$BR_PKG_DIR/br_pkg.sh"

echo "=== 1. Unduh & Verifikasi LIVE vdk dari viana.xmpdns.com:6045 ==="
br_pkg_fetch vdk "$BERRIES_PUBKEY"
br_pkg_dispatch vdk

echo "=== 2. Unduh & Verifikasi LIVE jaringan dari viana.xmpdns.com:6045 ==="
br_pkg_fetch jaringan "$BERRIES_PUBKEY"
br_pkg_dispatch jaringan

echo "=== [mantap] BERRIES LIVE END-TO-END SUKSES ==="
