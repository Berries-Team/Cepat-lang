#!/data/data/com.termux/files/usr/bin/sh
set -eu
if [ "$#" -eq 1 ]; then
  case "$1" in
    --help|-h)
      echo "Penggunaan: sh ./install.sh"
      echo "Memasang tanpa argumen."
      echo "Opsi: --help atau -h menampilkan bantuan ini."
      exit 0
      ;;
  esac
fi
if [ "$#" -ne 0 ]; then
  echo "x gagal argumen tidak dikenal" >&2
  echo "Penggunaan: sh ./install.sh" >&2
  echo "Opsi: --help atau -h menampilkan bantuan." >&2
  exit 1
fi
PATH="/data/data/com.termux/files/usr/bin:/usr/local/bin:/usr/bin:/bin"
export PATH
umask 022
PREFIX="${PREFIX:-/data/data/com.termux/files/usr}"
HOME_DIR="${HOME:-}"
gagal() {
  echo "x gagal $1" >&2
  exit 1
}
case "$PREFIX" in
  /*) ;;
  *) gagal "PREFIX wajib jalur absolut" ;;
esac
[ "$PREFIX" != "/" ] || gagal "PREFIX tidak boleh akar"
case "$PREFIX" in
  *"
"*) gagal "PREFIX tidak sah" ;;
esac
case "$0" in
  */*) SRC_MENTAH=$(dirname -- "$0") ;;
  *) gagal "jalankan dengan jalur eksplisit sh ./install.sh" ;;
esac
[ ! -L "$SRC_MENTAH" ] || gagal "sumber adalah symlink ditolak"
SRC_DIR=$(CDPATH= cd -- "$SRC_MENTAH" && pwd -P)
[ -f "$SRC_DIR/berries.vue" ] && [ ! -L "$SRC_DIR/berries.vue" ] || gagal "sumber paket tidak ditemukan di $SRC_DIR"
[ -f "$SRC_DIR/pasang.vu" ] && [ -f "$SRC_DIR/arsitek-vu/br-cli.vu" ] || gagal "sumber paket tidak lengkap"
[ -d "$SRC_DIR/bin" ] && [ ! -L "$SRC_DIR/bin" ] || gagal "bin sumber tidak sah"
ARCH=$(uname -m)
case "$ARCH" in
  aarch64|arm64) LABEL=arm64 ;;
  x86_64|amd64) LABEL=x86_64 ;;
  *) gagal "arsitektur tidak didukung: $ARCH" ;;
esac
MANIFEST="$SRC_DIR/bin/sidik-distribusi.txt"
[ -f "$MANIFEST" ] && [ ! -L "$MANIFEST" ] || gagal "manifest sidik distribusi tidak ditemukan"
command -v sha256sum >/dev/null 2>&1 || gagal "sha256sum tidak tersedia"
KUNCI_DIKENAL=" versi rilis br br-arm64 br-cli-arm64 br-cache-arm64 br-diagnostik-arm64 vue-elf64-arm64 perify-v4-arm64 perify-audit-arm64 berry-desugar-arm64 uji-jalankan-arm64 br-format-arm64 br-lsp-arm64 br-registry-arm64 br-pkg-arm64 br-silang-arm64 br-kunci-apk-arm64 br-tanda-apk-arm64 pasang-arm64 br-x86_64 br-cli-x86_64 br-cache-x86_64 br-diagnostik-x86_64 vue-elf64-x86_64 perify-v4-x86_64 perify-audit-x86_64 berry-desugar-x86_64 uji-jalankan-x86_64 br-format-x86_64 br-lsp-x86_64 br-registry-x86_64 br-pkg-x86_64 br-silang-x86_64 br-kunci-apk-x86_64 br-tanda-apk-x86_64 pasang-x86_64 sumber-elf-arm64 sumber-elf-x86_64 sumber-perify "
TERLIHAT=" "
while IFS= read -r baris || [ -n "$baris" ]; do
  case "$baris" in
    ""|*" "*|*"="*"="*) gagal "manifest sidik distribusi rusak" ;;
    *=*) ;;
    *) gagal "manifest sidik distribusi rusak" ;;
  esac
  kunci=${baris%%=*}
  nilai=${baris#*=}
  case "$KUNCI_DIKENAL" in
    *" $kunci "*) ;;
    *) gagal "manifest sidik distribusi kunci asing $kunci" ;;
  esac
  case "$TERLIHAT" in
    *" $kunci "*) gagal "manifest sidik distribusi kunci dobel $kunci" ;;
  esac
  TERLIHAT="$TERLIHAT$kunci "
  case "$kunci" in
    versi|rilis) ;;
    *)
      [ "${#nilai}" -eq 64 ] || gagal "manifest sidik bukan 64 heksa pada $kunci"
      case "$nilai" in
        *[!0-9a-f]*) gagal "manifest sidik bukan 64 heksa pada $kunci" ;;
      esac
      ;;
  esac
  var=$(printf '%s' "$kunci" | tr '-' '_')
  eval "V_$var=\$nilai"
done < "$MANIFEST"
for kunci in versi rilis br "br-$LABEL" "br-cli-$LABEL" "br-cache-$LABEL" "br-diagnostik-$LABEL" "vue-elf64-$LABEL" "perify-v4-$LABEL" "perify-audit-$LABEL" "berry-desugar-$LABEL" "uji-jalankan-$LABEL" "br-format-$LABEL" "br-lsp-$LABEL" "br-registry-$LABEL" "br-pkg-$LABEL" "br-silang-$LABEL" "br-kunci-apk-$LABEL" "br-tanda-apk-$LABEL" "pasang-$LABEL" sumber-elf-arm64 sumber-elf-x86_64 sumber-perify; do
  case "$TERLIHAT" in
    *" $kunci "*) ;;
    *) gagal "manifest sidik distribusi kunci hilang $kunci" ;;
  esac
done
[ "$V_versi" = "1" ] || gagal "manifest sidik versi tidak didukung"
[ "$V_rilis" = "3.3.0" ] || gagal "manifest sidik rilis tidak cocok"
cek_sidik() {
  berkas="$SRC_DIR/bin/$1"
  [ -f "$berkas" ] && [ ! -L "$berkas" ] || gagal "biner tidak ditemukan atau symlink bin/$1"
  aktual=$(sha256sum "$berkas" | awk '{print $1}')
  [ "$aktual" = "$2" ] || gagal "sidik biner tidak sama manifest bin/$1"
}
cek_sidik "br" "$V_br"
for nama in "br-$LABEL" "br-cli-$LABEL" "br-cache-$LABEL" "br-diagnostik-$LABEL" "vue-elf64-$LABEL" "perify-v4-$LABEL" "perify-audit-$LABEL" "berry-desugar-$LABEL" "uji-jalankan-$LABEL" "br-format-$LABEL" "br-lsp-$LABEL" "br-registry-$LABEL" "br-pkg-$LABEL" "br-silang-$LABEL" "br-kunci-apk-$LABEL" "br-tanda-apk-$LABEL" "pasang-$LABEL"; do
  var=$(printf '%s' "$nama" | tr '-' '_')
  eval "harapan=\$V_$var"
  cek_sidik "$nama" "$harapan"
done
[ ! -L "$PREFIX" ] || gagal "PREFIX adalah symlink ditolak"
SHARE="$PREFIX/share"
BINDIR="$PREFIX/bin"
DEST="$SHARE/vue-lang"
LAUNCHER="$BINDIR/br"
[ ! -L "$SHARE" ] && [ ! -L "$BINDIR" ] || gagal "share atau bin PREFIX adalah symlink ditolak"
[ ! -L "$DEST" ] && [ ! -L "$LAUNCHER" ] || gagal "tujuan atau launcher adalah symlink ditolak"
case "$DEST" in
  "$SRC_DIR"|"$SRC_DIR"/*) gagal "tujuan di dalam sumber ditolak alias" ;;
esac
case "$SRC_DIR" in
  "$DEST"/*) gagal "sumber di dalam tujuan ditolak alias" ;;
esac
case "$PREFIX" in
  "$SRC_DIR"/*) gagal "PREFIX di dalam sumber ditolak alias" ;;
esac
if [ -e "$DEST" ] && [ "$DEST" -ef "$SRC_DIR" ]; then
  gagal "sumber dan tujuan sama ditolak alias"
fi
mkdir -p "$SHARE" "$BINDIR"
[ -d "$SHARE" ] && [ -d "$BINDIR" ] || gagal "gagal membuat share atau bin PREFIX"
[ ! -L "$SHARE" ] && [ ! -L "$BINDIR" ] || gagal "share atau bin PREFIX adalah symlink ditolak"
TAHAP="$SHARE/.vue-lang-tahap-$$"
[ ! -e "$TAHAP" ] && [ ! -L "$TAHAP" ] || gagal "staging sudah ada ditolak"
mkdir -m 700 "$TAHAP"
bersihkan_tahap() {
  if [ -d "$TAHAP" ] && [ ! -L "$TAHAP" ]; then
    rm -rf "$TAHAP"
  fi
}
trap bersihkan_tahap EXIT INT TERM
IZIN="alat arsitek arsitek-vu benchmark berries-vu bin blueprint cherry-fase0 cherry-fase2-web contoh docs stdlib tools uji berries.vue install.sh pasang.vu LICENSE README.md CHANGELOG.md CONTRIBUTING.md COPYRIGHT.md SECURITY.md .gitignore"
for nama in $IZIN; do
  src="$SRC_DIR/$nama"
  if [ -e "$src" ]; then
    [ ! -L "$src" ] || gagal "symlink sumber ditolak $nama"
    if [ -d "$src" ]; then
      if [ -n "$(find "$src" -type l -print -quit)" ]; then
        gagal "symlink di sumber ditolak $nama"
      fi
      if [ -n "$(find "$src" ! -type f ! -type d -print -quit)" ]; then
        gagal "berkas khusus di sumber ditolak $nama"
      fi
      cp -R "$src" "$TAHAP/$nama"
    else
      cp "$src" "$TAHAP/$nama"
    fi
  fi
done
rm -rf "$TAHAP/sementara" "$TAHAP/hasil" "$TAHAP/.git"
find "$TAHAP" -name '.env*' -exec rm -rf {} + 2>/dev/null || true
mkdir -m 700 "$TAHAP/sementara"
find "$TAHAP/bin" -type f -exec chmod 755 {} +
chmod 644 "$TAHAP/bin/sidik-distribusi.txt"
for berkas in "$TAHAP"/bin/*.sha256 "$TAHAP"/bin/README.md; do
  if [ -f "$berkas" ]; then
    chmod 644 "$berkas"
  fi
done
chmod 755 "$TAHAP/install.sh"
VERSI_TAHAP=$("$TAHAP/bin/br-$LABEL" versi 2>/dev/null || true)
case "$VERSI_TAHAP" in
  *"3.3.0"*"$LABEL"*) ;;
  *) gagal "launcher staging tidak cocok instalasi lama tidak disentuh" ;;
esac
CADANGAN=""
if [ -e "$DEST" ]; then
  CADANGAN="$DEST.cadangan-$(date +%Y%m%d%H%M%S)-$$"
  mv "$DEST" "$CADANGAN"
fi
if ! mv "$TAHAP" "$DEST"; then
  if [ -n "$CADANGAN" ]; then
    mv "$CADANGAN" "$DEST" || true
  fi
  gagal "gagal memasang staging instalasi di-rollback"
fi
trap - EXIT INT TERM
CADANGAN_LAUNCHER=""
if [ -e "$LAUNCHER" ]; then
  CADANGAN_LAUNCHER="$LAUNCHER.cadangan-$$"
  mv "$LAUNCHER" "$CADANGAN_LAUNCHER"
fi
TMP_LAUNCHER="$BINDIR/.br-tahap-$$"
rollback_pasang() {
  rm -rf "$DEST"
  if [ -n "$CADANGAN" ]; then
    mv "$CADANGAN" "$DEST" || true
  fi
  rm -f "$LAUNCHER"
  if [ -n "$CADANGAN_LAUNCHER" ]; then
    mv "$CADANGAN_LAUNCHER" "$LAUNCHER" || true
  fi
}
if ! cp "$DEST/bin/br-$LABEL" "$TMP_LAUNCHER" || ! chmod 755 "$TMP_LAUNCHER" || ! mv "$TMP_LAUNCHER" "$LAUNCHER"; then
  rm -f "$TMP_LAUNCHER"
  rollback_pasang
  gagal "gagal memasang launcher instalasi di-rollback"
fi
VERSI_OUT=$("$LAUNCHER" versi 2>/dev/null || true)
case "$VERSI_OUT" in
  *"3.3.0"*"$LABEL"*) ;;
  *)
    rollback_pasang
    gagal "launcher tidak cocok instalasi di-rollback"
    ;;
esac
if [ -n "$CADANGAN_LAUNCHER" ]; then
  rm -f "$CADANGAN_LAUNCHER"
fi
case "$HOME_DIR" in
  /*) ;;
  *)
    rollback_pasang
    gagal "HOME absolut tidak ada instalasi di-rollback"
    ;;
esac
TEMA="$HOME_DIR/.berries_tema"
if [ -L "$TEMA" ]; then
  rollback_pasang
  gagal "berkas tema adalah symlink ditolak instalasi di-rollback"
fi
if [ ! -e "$TEMA" ]; then
  if ! (set -C; printf 'ungu\n' > "$TEMA") 2>/dev/null; then
    if [ -L "$TEMA" ] || [ ! -f "$TEMA" ]; then
      rollback_pasang
      gagal "gagal membuat berkas tema instalasi di-rollback"
    fi
  fi
fi
echo "Vue-Lang terpasang di $DEST"
if [ -n "$CADANGAN" ]; then
  echo "Instalasi lama dicadangkan di $CADANGAN"
fi
"$LAUNCHER" versi
CONTOH="$HOME_DIR/halo-vue"
if [ -e "$CONTOH" ] || [ -L "$CONTOH" ]; then
  echo "Contoh proyek sudah ada di $CONTOH dan tidak ditimpa"
elif mkdir "$CONTOH" 2>/dev/null; then
  cat > "$CONTOH/berries.vue" <<'EOF'
#identitas
    nama "halo_vue"
    versi "0.1.0"
    jenis "biner"
    keterangan "Contoh proyek Vue-Lang"
    penerbit "Viana Studio"
    status "offline"

#ketergantungan
    bersihkan "tidak"

#penguncian
    versi pasti
    pemeriksaan sidik

#pembangunan
    sumber "utama.vu"
    backend "elf64"
    arsitektur "ganda"
    hasil "hasil"
EOF
  cat > "$CONTOH/utama.vu" <<'EOF'
masukan <arus>

fu() hasil angka {
    arus::baris("halo dari proyek Vue-Lang")
    balik 0
}
EOF
  cat > "$CONTOH/halo.vu" <<'EOF'
masukan <arus>

fu() hasil angka {
    arus::baris("halo dari halo.vu")
    balik 0
}
EOF
  echo "Contoh proyek dibuat di $CONTOH"
else
  echo "x gagal contoh proyek gagal dibuat di $CONTOH" >&2
  exit 1
fi
echo "Coba: br versi"
echo "Lalu: cd ~/halo-vue && br bangun && br jalankan"
echo "Satu berkas langsung tanpa berries.vue: cd ~/halo-vue && br jalankan halo.vu"
