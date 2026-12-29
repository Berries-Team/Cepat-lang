#!/usr/bin/env python3
"""Jalankan regresi TLS/kripto lewat Perify, tanpa jalur bypass.

Urutan wajib (fail-closed di tiap tahap):
1. Perify guard penuh (bin/br-perify-guard.sh penuh --diam).
2. Perify native (perify-v3) pada tiap berkas TLS/kripto + berkas uji.
3. Resolver modul Berries (masukan "..." relatif, dedup, anti-siklus,
   jalur wajib di dalam root proyek) menggabungkan modul asli.
4. Perify native pada hasil gabungan yang persis akan dikompilasi.
5. Kompilasi vue-elf64 dan jalankan; wajib marker TLS13_KEAMANAN_OK.

CLI Berries tidak diubah; skrip ini hanya harness uji area TLS dan
tidak menyediakan opsi melewati Perify.
"""
import platform
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEST = ROOT / "uji" / "tls" / "tes_tls13_keamanan.vu"
FILES = [
    "stdlib/kripto/chacha20.vu",
    "stdlib/kripto/poly1305.vu",
    "stdlib/kripto/aead_chacha_poly.vu",
    "stdlib/kripto/hkdf_sha256.vu",
    "stdlib/kripto/sha512.vu",
    "stdlib/kripto/bignum.vu",
    "stdlib/kripto/rsa_verifikasi.vu",
    "stdlib/kripto/p256_ecdsa.vu",
    "stdlib/kripto/ed25519_verifikasi.vu",
    "stdlib/kripto/x25519.vu",
    "stdlib/kripto/csprng.vu",
    "stdlib/kripto/tls13_kunci.vu",
    "stdlib/jaringan/jabat_tangan_tls13.vu",
    "stdlib/jaringan/rekaman_tls.vu",
    "stdlib/jaringan/selesai_tls13.vu",
    "stdlib/jaringan/der_x509.vu",
    "stdlib/jaringan/x509_verifikasi.vu",
    "stdlib/jaringan/sesi_tls13.vu",
    "uji/tls/tes_tls13_keamanan.vu",
    "contoh/uji_x25519/uji_x25519.vu",
    "contoh/uji_sesi_tls13/uji_sesi_tls13.vu",
]
# Contoh yang juga dikompilasi+dijalankan lewat Perify yang sama.
CONTOH = [
    ("contoh/uji_x25519/uji_x25519.vu",
     ["RFC7748_X25519_COCOK", "X25519_SMALL_ORDER_DITOLAK"]),
    ("contoh/uji_sesi_tls13/uji_sesi_tls13.vu",
     ["TLS13_SESI_EKSPERIMENTAL_OK",
      "DATA_APLIKASI_DITOLAK_TANPA_KEPERCAYAAN_X509"]),
]


def run(cmd, **kw):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    return subprocess.run(cmd, cwd=ROOT, text=True,
                          capture_output=True, timeout=600, **kw)


def fail(stage, proc=None):
    print(f"GAGAL tahap {stage}", file=sys.stderr)
    if proc is not None:
        print(proc.stdout, file=sys.stderr)
        print(proc.stderr, file=sys.stderr)
        print(f"exit={proc.returncode}", file=sys.stderr)
    return 1


def arch_suffix():
    return "arm64" if platform.machine() in ("aarch64", "arm64") else "x86_64"


def resolve(entry: Path) -> str:
    """Replikasi resolver Berries: masukan "..." digabung rekursif."""
    done, stack, out = set(), [], []

    def visit(path: Path):
        rp = path.resolve()
        if ROOT not in rp.parents and rp != ROOT:
            raise SystemExit(f"jalur di luar root proyek: {path}")
        if rp in stack:
            raise SystemExit(f"ketergantungan melingkar: {rp}")
        if rp in done:
            return
        stack.append(rp)
        for line in rp.read_text().splitlines():
            t = line.strip()
            m = re.match(r'masukan\s+"([^"]+)"', t)
            if m:
                visit(rp.parent / m.group(1))
            else:
                out.append(line)
        stack.pop()
        done.add(rp)
        out.append("")

    visit(entry)
    text = "\n".join(out) + "\n"
    fns = re.findall(r"^\s*(?:f|fungsi)\s+([A-Za-z0-9_]+)\s*\(", text, re.M)
    dups = sorted({f for f in fns if fns.count(f) > 1})
    if dups:
        raise SystemExit(f"nama fungsi ganda: {dups}")
    return text


def static_invariants():
    sesi = (ROOT / "stdlib/jaringan/sesi_tls13.vu").read_text()
    kunci = (ROOT / "stdlib/kripto/tls13_kunci.vu").read_text()
    x = (ROOT / "stdlib/kripto/x25519.vu").read_text()
    jabat = (ROOT / "stdlib/jaringan/jabat_tangan_tls13.vu").read_text()
    checks = {
        "API lama fail-closed": "API LAMA DITUTUP (fail-closed)" in sesi,
        "gerbang autentikasi ada": "tls13_sesi_boleh_data_aplikasi" in sesi,
        "label c hs traffic": '"c hs traffic"' in kunci,
        "label s hs traffic": '"s hs traffic"' in kunci,
        "label c ap traffic": '"c ap traffic"' in kunci,
        "label s ap traffic": '"s ap traffic"' in kunci,
        "master secret": "tls13_rahasia_master" in kunci,
        "x25519 all-zero": "x25519_hasil_nol" in x,
        "HRR sentinel ditolak": "HelloRetryRequest" in jabat and "207" in jabat,
        "cipher ditawarkan saja": "cs != 4867" in jabat,
    }
    bad = [k for k, v in checks.items() if not v]
    if bad:
        print(f"GAGAL invariant statis: {bad}", file=sys.stderr)
        return False
    print("OK invariant statis:", ", ".join(checks))
    return True


def main():
    suffix = arch_suffix()
    perify = ROOT / "bin" / f"perify-v3-{suffix}"
    compiler = ROOT / "bin" / f"vue-elf64-{suffix}"
    if not perify.is_file() or not compiler.is_file():
        print("GAGAL biner Perify/compiler tidak tersedia (fail-closed)",
              file=sys.stderr)
        return 1

    proc = run(["sh", "bin/br-perify-guard.sh", "penuh", "--diam"])
    if proc.returncode != 0:
        return fail("perify-guard-penuh", proc)
    print("OK Perify guard penuh")

    for rel in FILES:
        proc = run([str(perify), rel])
        if proc.returncode != 0:
            return fail(f"perify-v3 {rel}", proc)
    print("OK Perify native tiap berkas TLS/kripto/uji")

    if not static_invariants():
        return 1

    tmp = ROOT / "sementara"
    tmp.mkdir(exist_ok=True)
    masukan = tmp / "v5_masukan.vu"
    keluaran = tmp / "v5_keluaran.elf"
    targets = [("uji/tls/tes_tls13_keamanan.vu", ["TLS13_KEAMANAN_OK"])]
    targets += CONTOH
    try:
        for rel, markers in targets:
            masukan.write_text(resolve(ROOT / rel))
            proc = run([str(perify), "sementara/v5_masukan.vu"])
            if proc.returncode != 0:
                return fail(f"perify-v3 hasil gabungan {rel}", proc)
            print(f"OK Perify native hasil gabungan {rel}")
            if keluaran.exists():
                keluaran.unlink()
            proc = run([str(compiler)])
            if proc.returncode != 0 or not keluaran.is_file():
                return fail(f"kompilasi {rel}", proc)
            keluaran.chmod(0o700)
            proc = run(["./sementara/v5_keluaran.elf"])
            print(proc.stdout)
            if proc.stderr:
                print(proc.stderr, file=sys.stderr)
            lines = proc.stdout.splitlines()
            if proc.returncode != 0 \
                    or any(m not in lines for m in markers) \
                    or any(ln == "GAGAL" or ln.startswith("GAGAL ")
                           for ln in lines):
                return fail(f"eksekusi {rel}", proc)
            print(f"OK eksekusi {rel}")
    finally:
        masukan.unlink(missing_ok=True)
        keluaran.unlink(missing_ok=True)
    print("TLS13_UJI_LULUS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
