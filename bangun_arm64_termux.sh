#!/bin/sh
# Self-host & verifikasi Vue-Lang VDK2 di Termux ARM64
# Jalankan dari root repo: sh bangun_arm64_termux.sh
set -eu
umask 077

ARCH="$(uname -m)"
case "$ARCH" in
  aarch64|arm64) ;;
  *)
    echo "EROR: skrip ini untuk ARM64/aarch64 (terdeteksi: $ARCH)" >&2
    exit 1
    ;;
esac

mkdir -p sementara .backup_arm64
for b in vue-elf64-arm64 br-vu-arm64 perify-arm64; do
  if [ -f "bin/$b" ] && [ ! -f ".backup_arm64/$b.orig" ]; then
    cp -p "bin/$b" ".backup_arm64/$b.orig"
  fi
done

rollback() {
  echo "ROLLBACK: mengembalikan biner ARM64 awal..." >&2
  for b in vue-elf64-arm64 br-vu-arm64 perify-arm64; do
    if [ -f ".backup_arm64/$b.orig" ]; then
      cp -p ".backup_arm64/$b.orig" "bin/$b"
    fi
  done
  exit 1
}

echo "=== [1/5] Self-host tahap 1: orig -> gen1 (vue-elf64-arm64) ==="
cp arsitek-vu/elf-arm64.vu sementara/v5_masukan.vu
rm -f sementara/v5_keluaran.elf
./bin/vue-elf64-arm64 || rollback
[ -f sementara/v5_keluaran.elf ] || rollback
mv -f sementara/v5_keluaran.elf sementara/vue-elf64-arm64.gen1
chmod +x sementara/vue-elf64-arm64.gen1

echo "=== [2/5] Self-host tahap 2: gen1 -> gen2 (vue-elf64-arm64) ==="
cp arsitek-vu/elf-arm64.vu sementara/v5_masukan.vu
rm -f sementara/v5_keluaran.elf
./sementara/vue-elf64-arm64.gen1 || rollback
[ -f sementara/v5_keluaran.elf ] || rollback
mv -f sementara/v5_keluaran.elf bin/vue-elf64-arm64
chmod +x bin/vue-elf64-arm64
rm -f sementara/vue-elf64-arm64.gen1

echo "=== [3/5] Rebuild br-vu-arm64 ==="
cp berries-vu/sumber/utama.vu sementara/v5_masukan.vu
rm -f sementara/v5_keluaran.elf
./bin/vue-elf64-arm64 || rollback
[ -f sementara/v5_keluaran.elf ] || rollback
mv -f sementara/v5_keluaran.elf bin/br-vu-arm64
chmod +x bin/br-vu-arm64

if [ -f arsitek-vu/perify-sec.vu ]; then
  echo "=== [4/5] Rebuild perify-arm64 ==="
  cp arsitek-vu/perify-sec.vu sementara/v5_masukan.vu
  rm -f sementara/v5_keluaran.elf
  ./bin/vue-elf64-arm64 || rollback
  [ -f sementara/v5_keluaran.elf ] || rollback
  mv -f sementara/v5_keluaran.elf bin/perify-arm64
  chmod +x bin/perify-arm64
fi

if command -v readelf >/dev/null 2>&1; then
  echo "=== Verifikasi header NX (GNU_STACK RW) ==="
  for b in bin/vue-elf64-arm64 bin/br-vu-arm64 bin/perify-arm64; do
    if [ -f "$b" ]; then
      echo "-- $b --"
      readelf -lW "$b" | grep -E "GNU_STACK|LOAD" || true
    fi
  done
fi

echo "=== [5/5] Jalankan seluruh test suite ==="
NO_COLOR=1 ./bin/br uji-cepat
sh tools/berries_pkg/demo_test.sh
pass=0; fail=0
for t in uji/vdk_*.sh; do
  if sh "$t" >sementara/vdk_arm64_t.log 2>&1; then
    echo "PASS: $t"
    pass=$((pass+1))
  else
    echo "FAIL: $t"
    tail -n 10 sementara/vdk_arm64_t.log
    fail=$((fail+1))
  fi
done
rm -f sementara/vdk_arm64_t.log
echo "=== VDK_SH: $pass pass, $fail fail ==="
[ "$fail" -eq 0 ] || exit 1
echo "SEMUA SELESAI & LOLOS DI ARM64!"
