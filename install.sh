#!/data/data/com.termux/files/usr/bin/sh
# Pemasang Vue-Lang 3.3.0 untuk Termux.
# Satu-satunya berkas shell di paket, atas izin Gagahs khusus
# installer. Inti bahasa dan alat tetap .vu full Indo.
set -eu

PREFIX="${PREFIX:-/data/data/com.termux/files/usr}"
HOME_DIR="${HOME:-/data/data/com.termux/files/home}"

case "$0" in
  */*) SRC_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd) ;;
  *) SRC_DIR=$(pwd) ;;
esac

if [ -L "$SRC_DIR/berries.vue" ] || [ ! -f "$SRC_DIR/berries.vue" ] || [ ! -s "$SRC_DIR/berries.vue" ] || [ ! -d "$SRC_DIR/bin" ]; then
  echo "x gagal sumber paket tidak ditemukan di $SRC_DIR" >&2
  echo "  jalankan dari folder paket: sh install.sh" >&2
  exit 1
fi

ARCH=$(uname -m)
case "$ARCH" in
  aarch64|arm64) LABEL=arm64 ;;
  x86_64|amd64) LABEL=x86_64 ;;
  *)
    echo "x gagal arsitektur tidak didukung: $ARCH" >&2
    exit 1
    ;;
esac

if [ ! -f "$SRC_DIR/bin/br-$LABEL" ]; then
  echo "x gagal biner br-$LABEL tidak ditemukan di $SRC_DIR/bin" >&2
  exit 1
fi

DEST="$PREFIX/share/vue-lang"
mkdir -p "$PREFIX/share" "$PREFIX/bin"

if [ -e "$DEST" ] && [ "$DEST" != "$SRC_DIR" ]; then
  CADANGAN="$DEST.cadangan-$(date +%Y%m%d%H%M%S)"
  mv "$DEST" "$CADANGAN"
  echo "Instalasi lama dicadangkan di $CADANGAN"
fi

mkdir -p "$DEST"
cp -R "$SRC_DIR"/. "$DEST"/

# Mode benar: biner dieksekusi, sumber dan data tidak.
chmod 755 "$DEST"/bin/br "$DEST"/bin/br-* "$DEST"/bin/pasang-* \
  "$DEST"/bin/perify-* "$DEST"/bin/vue-* "$DEST"/bin/berry-* \
  "$DEST"/bin/bench-* "$DEST"/bin/uji-* 2>/dev/null || true
chmod 644 "$DEST"/bin/README.md "$DEST"/bin/*.sha256 2>/dev/null || true
chmod 644 "$DEST"/blueprint/* 2>/dev/null || true
chmod 700 "$DEST/sementara" 2>/dev/null || mkdir -p "$DEST/sementara"
chmod 755 "$DEST/install.sh" 2>/dev/null || true

cp "$DEST/bin/br-$LABEL" "$PREFIX/bin/br"
chmod 755 "$PREFIX/bin/br"

# Gerbang versi fail-closed: launcher harus arsitektur mesin ini dan
# versi sama dengan sumber paket, bukan biner lama tertinggal di repo.
VERSI_OUT=$("$PREFIX/bin/br" versi 2>/dev/null || true)
case "$VERSI_OUT" in
  *"3.3.0"*"$LABEL"*) ;;
  *)
    echo "x gagal launcher tidak cocok: $VERSI_OUT" >&2
    echo "  diharapkan Vue-Lang 3.3.0 arsitektur $LABEL dari bin/br-$LABEL" >&2
    echo "  jangan jalankan bin/br langsung; pasang lewat sh install.sh" >&2
    exit 1
    ;;
esac

# Tema dipertahankan; buat bawaan hanya bila belum ada.
if [ -n "$HOME_DIR" ] && [ ! -e "$HOME_DIR/.berries_tema" ]; then
  printf 'ungu\n' > "$HOME_DIR/.berries_tema" 2>/dev/null || true
fi

echo "Vue-Lang terpasang di $DEST"
"$PREFIX/bin/br" versi

# Contoh proyek di home pengguna. Payload di share hanya toolchain
# (tetap punya berries.vue sendiri), bukan tempat bangun pengguna.
CONTOH="$HOME_DIR/halo-vue"
if [ -e "$CONTOH" ] || [ -L "$CONTOH" ]; then
  echo "Contoh proyek sudah ada di $CONTOH dan tidak ditimpa"
elif mkdir "$CONTOH" 2>/dev/null; then
  cat > "$CONTOH/berries.vue" <<'EOF'
// Kunci arah Perify dan pembangunan proyek halo-vue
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
  echo "Contoh proyek gagal dibuat di $CONTOH" >&2
fi
echo "Coba: br versi"
echo "Lalu: cd ~/halo-vue && br bangun && br jalankan"
echo "Satu berkas langsung tanpa berries.vue: cd ~/halo-vue && br jalankan halo.vu"
