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

# Gerbang sidik distribusi anti-basi SEBELUM cadangan dan salin:
# manifest bin/sidik-distribusi.txt kunci=nilai ketat versi 1
# mengikat biner arsitektur mesin ini ke satu commit paket yang
# sama. Klaimnya kesinkronan, bukan keaslian. Penolakan di sini
# tidak menyentuh instalasi lama sama sekali.
MANIFEST="$SRC_DIR/bin/sidik-distribusi.txt"
sidik_tolak() {
  echo "x gagal sidik distribusi tidak sinkron: bin/$1" >&2
  echo "  $2" >&2
  echo "  harapan $3 aktual $4 (manifest bin/sidik-distribusi.txt)" >&2
  echo "  biner tidak dijalankan dan instalasi lama tidak disentuh." >&2
  echo "  Perbaikan: ambil paket utuh dari satu commit yang sama ke folder" >&2
  echo "  baru, lalu jalankan sh install.sh dari folder itu. Jangan" >&2
  echo "  menimpa berkas bin/ satu per satu." >&2
  exit 1
}
if [ -L "$MANIFEST" ] || [ ! -f "$MANIFEST" ]; then
  sidik_tolak "br-$LABEL" "manifest sidik distribusi tidak ditemukan" "(tidak ada)" "(tidak ada)"
fi
if ! command -v sha256sum >/dev/null 2>&1; then
  sidik_tolak "br-$LABEL" "sha256sum tidak tersedia untuk memeriksa sidik distribusi" "(tidak ada)" "(tidak ada)"
fi
KUNCI_DIKENAL=" versi rilis br br-arm64 br-cli-arm64 vue-elf64-arm64 perify-v4-arm64 uji-jalankan-arm64 br-x86_64 br-cli-x86_64 vue-elf64-x86_64 perify-v4-x86_64 perify-audit-x86_64 uji-jalankan-x86_64 sumber-elf-arm64 sumber-elf-x86_64 sumber-perify "
TERLIHAT=" "
V_versi="" V_rilis="" V_br=""
V_br_arm64="" V_br_cli_arm64="" V_vue_arm64="" V_perify_arm64="" V_uji_arm64=""
V_br_x86_64="" V_br_cli_x86_64="" V_vue_x86_64="" V_perify_x86_64="" V_audit_x86_64="" V_uji_x86_64=""
while IFS= read -r baris || [ -n "$baris" ]; do
  case "$baris" in
    ""|*" "*|*"	"*|*"="*"="*)
      sidik_tolak "br-$LABEL" "manifest sidik distribusi rusak: baris tidak sah" "(tidak ada)" "(tidak ada)" ;;
    *=*) ;;
    *)
      sidik_tolak "br-$LABEL" "manifest sidik distribusi rusak: baris tanpa kunci=nilai" "(tidak ada)" "(tidak ada)" ;;
  esac
  kunci=${baris%%=*}
  nilai=${baris#*=}
  case "$KUNCI_DIKENAL" in
    *" $kunci "*) ;;
    *) sidik_tolak "br-$LABEL" "manifest sidik distribusi rusak: kunci asing $kunci" "(tidak ada)" "(tidak ada)" ;;
  esac
  case "$TERLIHAT" in
    *" $kunci "*)
      sidik_tolak "br-$LABEL" "manifest sidik distribusi rusak: kunci dobel $kunci" "(tidak ada)" "(tidak ada)" ;;
  esac
  TERLIHAT="$TERLIHAT$kunci "
  case "$kunci" in
    versi) V_versi=$nilai ;;
    rilis) V_rilis=$nilai ;;
    br) V_br=$nilai ;;
    br-arm64) V_br_arm64=$nilai ;;
    br-cli-arm64) V_br_cli_arm64=$nilai ;;
    vue-elf64-arm64) V_vue_arm64=$nilai ;;
    perify-v4-arm64) V_perify_arm64=$nilai ;;
    uji-jalankan-arm64) V_uji_arm64=$nilai ;;
    br-x86_64) V_br_x86_64=$nilai ;;
    br-cli-x86_64) V_br_cli_x86_64=$nilai ;;
    vue-elf64-x86_64) V_vue_x86_64=$nilai ;;
    perify-v4-x86_64) V_perify_x86_64=$nilai ;;
    perify-audit-x86_64) V_audit_x86_64=$nilai ;;
    uji-jalankan-x86_64) V_uji_x86_64=$nilai ;;
    sumber-elf-arm64|sumber-elf-x86_64|sumber-perify) ;;
  esac
  case "$kunci" in
    versi|rilis) ;;
    *)
      if [ "${#nilai}" -ne 64 ]; then
        sidik_tolak "br-$LABEL" "manifest sidik distribusi rusak: sidik bukan 64 heksa pada $kunci" "(tidak ada)" "(tidak ada)"
      fi
      case "$nilai" in
        *[!0-9a-f]*)
          sidik_tolak "br-$LABEL" "manifest sidik distribusi rusak: sidik bukan 64 heksa pada $kunci" "(tidak ada)" "(tidak ada)" ;;
      esac
      ;;
  esac
done < "$MANIFEST"
for kunci in $KUNCI_DIKENAL; do
  case "$TERLIHAT" in
    *" $kunci "*) ;;
    *) sidik_tolak "br-$LABEL" "manifest sidik distribusi rusak: kunci hilang $kunci" "(tidak ada)" "(tidak ada)" ;;
  esac
done
if [ "$V_versi" != "1" ]; then
  sidik_tolak "br-$LABEL" "manifest sidik distribusi versi tidak didukung: $V_versi" "(tidak ada)" "(tidak ada)"
fi
if [ "$V_rilis" != "3.3.0" ]; then
  sidik_tolak "br-$LABEL" "manifest sidik distribusi rilis tidak cocok: $V_rilis" "(tidak ada)" "(tidak ada)"
fi
cek_sidik() {
  # $1 nama berkas bin, $2 sidik harapan
  if [ -L "$SRC_DIR/bin/$1" ] || [ ! -f "$SRC_DIR/bin/$1" ]; then
    sidik_tolak "$1" "biner tidak ditemukan atau symlink" "$(printf '%.12s' "$2")..." "(tidak ada)"
  fi
  aktual=$(sha256sum "$SRC_DIR/bin/$1" | awk '{print $1}')
  if [ "$aktual" != "$2" ]; then
    sidik_tolak "$1" "sidik biner tidak sama dengan manifest" "$(printf '%.12s' "$2")..." "$(printf '%.12s' "$aktual")..."
  fi
}
cek_sidik "br" "$V_br"
if [ "$LABEL" = "arm64" ]; then
  cek_sidik "br-arm64" "$V_br_arm64"
  cek_sidik "br-cli-arm64" "$V_br_cli_arm64"
  cek_sidik "vue-elf64-arm64" "$V_vue_arm64"
  cek_sidik "perify-v4-arm64" "$V_perify_arm64"
  cek_sidik "uji-jalankan-arm64" "$V_uji_arm64"
else
  cek_sidik "br-x86_64" "$V_br_x86_64"
  cek_sidik "br-cli-x86_64" "$V_br_cli_x86_64"
  cek_sidik "vue-elf64-x86_64" "$V_vue_x86_64"
  cek_sidik "perify-v4-x86_64" "$V_perify_x86_64"
  cek_sidik "perify-audit-x86_64" "$V_audit_x86_64"
  cek_sidik "uji-jalankan-x86_64" "$V_uji_x86_64"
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
chmod 644 "$DEST"/bin/README.md "$DEST"/bin/*.sha256 "$DEST"/bin/sidik-distribusi.txt 2>/dev/null || true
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
