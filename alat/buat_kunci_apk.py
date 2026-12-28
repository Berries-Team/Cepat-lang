#!/usr/bin/env python3
"""Membuat pasangan kunci RSA-2048 + sertifikat X.509 self-signed + SPKI
untuk penandatangan APK v2 native Vue! (arsitek-vu/vue-apk-sign-dyn.vu).

Keluaran (semua di sementara/):
  - vdk_rsa_key.hex   (mode 0600, 9 baris x 256 hex little-endian)
  - vdk_cert_der.hex  (sertifikat X.509 DER hex)
  - vdk_spki_der.hex  (SubjectPublicKeyInfo DER hex)
"""
import os
import re
import subprocess
import sys

OUT_DIR = "sementara"
KEY_PEM = os.path.join(OUT_DIR, ".vdk_tmp_key.pem")
CERT_DER = os.path.join(OUT_DIR, ".vdk_tmp_cert.der")
SPKI_DER = os.path.join(OUT_DIR, ".vdk_tmp_spki.der")
KEY_HEX = os.path.join(OUT_DIR, "vdk_rsa_key.hex")
CERT_HEX = os.path.join(OUT_DIR, "vdk_cert_der.hex")
SPKI_HEX = os.path.join(OUT_DIR, "vdk_spki_der.hex")

def parse_rsa_int(txt: str, label: str) -> int:
    m = re.search(rf"{label}:\s*(?:0x)?([0-9a-fA-F:\s]+?)(?:\n\S|\Z)", txt)
    if not m:
        raise ValueError(f"Tidak menemukan field {label}")
    hex_str = re.sub(r"[^0-9a-fA-F]", "", m.group(1))
    return int(hex_str, 16)

def le_hex_128(x: int) -> str:
    return x.to_bytes(128, "little").hex()

def main() -> int:
    subject = sys.argv[1] if len(sys.argv) > 1 else "/C=ID/O=Vue-Lang/CN=Vue App"
    days = sys.argv[2] if len(sys.argv) > 2 else "3650"
    os.makedirs(OUT_DIR, exist_ok=True)
    try:
        subprocess.run(
            ["openssl", "genrsa", "-out", KEY_PEM, "2048"],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        os.chmod(KEY_PEM, 0o600)
        subprocess.run(
            ["openssl", "req", "-new", "-x509", "-key", KEY_PEM,
             "-outform", "DER", "-out", CERT_DER, "-days", str(days), "-subj", subject],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        subprocess.run(
            ["openssl", "rsa", "-in", KEY_PEM, "-pubout", "-outform", "DER", "-out", SPKI_DER],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        txt = subprocess.check_output(
            ["openssl", "rsa", "-in", KEY_PEM, "-text", "-noout"], text=True
        )
        p = parse_rsa_int(txt, "prime1")
        q = parse_rsa_int(txt, "prime2")
        dp = parse_rsa_int(txt, "exponent1")
        dq = parse_rsa_int(txt, "exponent2")
        R = 1 << 1024
        r2p = (R * R) % p
        r3p = (r2p * R) % p
        r2q = (R * R) % q
        r3q = (r2q * R) % q
        qinv = pow(q, -1, p)
        qinv_rp = (qinv * R) % p

        lines = [le_hex_128(v) for v in (p, q, dp, dq, r2p, r3p, r2q, r3q, qinv_rp)]
        with open(KEY_HEX, "w") as f:
            f.write("\n".join(lines) + "\n")
        os.chmod(KEY_HEX, 0o600)

        with open(CERT_DER, "rb") as f:
            cert_bytes = f.read()
        with open(SPKI_DER, "rb") as f:
            spki_bytes = f.read()
        with open(CERT_HEX, "w") as f:
            f.write(cert_bytes.hex() + "\n")
        with open(SPKI_HEX, "w") as f:
            f.write(spki_bytes.hex() + "\n")

        print(f"[mantap] Kunci RSA-2048 & sertifikat siap:")
        print(f"  - {KEY_HEX} (0600, 9x256 hex)")
        print(f"  - {CERT_HEX} ({len(cert_bytes)} byte DER)")
        print(f"  - {SPKI_HEX} ({len(spki_bytes)} byte DER)")
        return 0
    finally:
        for tmp in (KEY_PEM, CERT_DER, SPKI_DER):
            if os.path.exists(tmp):
                os.remove(tmp)

if __name__ == "__main__":
    raise SystemExit(main())
