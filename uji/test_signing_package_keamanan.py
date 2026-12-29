#!/usr/bin/env python3
"""Regresi keamanan signing APK + package/blueprint/symlink (K-07, T-01..T-04).

Jalankan dari root repo:  python3 -m unittest uji.test_signing_package_keamanan
atau langsung:            python3 uji/test_signing_package_keamanan.py
Semua biner/skrip hanya dijalankan di direktori sementara terisolasi.
Perify ikut di alur yang diuji (install paket + signer), CLI Berries tidak diubah.
"""
import hashlib
import importlib.util
import os
import platform
import shutil
import struct
import subprocess
import sys
import tarfile
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run(cmd, cwd, env=None, timeout=120):
    e = dict(os.environ)
    if env:
        e.update(env)
    return subprocess.run(cmd, cwd=cwd, env=e, capture_output=True, text=True, timeout=timeout)


class TestBuatKunci(unittest.TestCase):
    def test_generate_overwrite_symlink(self):
        with tempfile.TemporaryDirectory() as td:
            r = run([sys.executable, str(ROOT / "alat/buat_kunci_apk.py")], td)
            self.assertEqual(r.returncode, 0, r.stderr)
            key = Path(td) / "sementara/vdk_rsa_key.hex"
            self.assertEqual(oct(key.stat().st_mode & 0o777), "0o600")
            self.assertEqual(len(key.read_text().splitlines()), 9)
            cert = bytes.fromhex((Path(td) / "sementara/vdk_cert_der.hex").read_text().strip())
            self.assertIn(hashlib.sha256(cert).hexdigest(), r.stdout)
            # Menimpa tanpa --timpa ditolak, kunci lama utuh.
            before = key.read_bytes()
            r2 = run([sys.executable, str(ROOT / "alat/buat_kunci_apk.py")], td)
            self.assertNotEqual(r2.returncode, 0)
            self.assertEqual(key.read_bytes(), before)
        with tempfile.TemporaryDirectory() as td:
            target = Path(td) / "target"
            target.mkdir()
            os.symlink(target, Path(td) / "sementara")
            r = run([sys.executable, str(ROOT / "alat/buat_kunci_apk.py")], td)
            self.assertNotEqual(r.returncode, 0)
            self.assertEqual(list(target.iterdir()), [])


@unittest.skipUnless(platform.machine() in ("x86_64", "AMD64") and (ROOT / "bin/vue-elf64-x86_64").exists(),
                     "butuh kompilator x86_64")
class TestSignerVue(unittest.TestCase):
    def test_self_verify_dan_tamper(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            r = run([sys.executable, str(ROOT / "alat/buat_kunci_apk.py")], td)
            self.assertEqual(r.returncode, 0, r.stderr)
            (td / "hasil").mkdir()
            with zipfile.ZipFile(td / "hasil/vueapp-unsigned.apk", "w") as z:
                z.writestr("AndroidManifest.xml", b"<manifest/>")
                z.writestr("classes.dex", b"dex\n035\0")
            # Perify wajib lolos untuk signer sebelum kompilasi.
            pv = run([str(ROOT / "bin/perify-v3-x86_64"), str(ROOT / "arsitek-vu/vue-apk-sign-dyn.vu")], td)
            self.assertEqual(pv.returncode, 0, pv.stdout + pv.stderr)
            shutil.copy(ROOT / "arsitek-vu/vue-apk-sign-dyn.vu", td / "sementara/v5_masukan.vu")
            c = run([str(ROOT / "bin/vue-elf64-x86_64")], td)
            self.assertEqual(c.returncode, 0, c.stdout + c.stderr)
            elf = td / "sementara/v5_keluaran.elf"
            elf.chmod(0o700)
            ok = run([str(elf)], td)
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            self.assertIn("VUE_DYN_SIGN_OK", ok.stdout)
            signed = (td / "hasil/vueapp-signed-dyn.apk").read_bytes()
            self.assertIn(b"APK Sig Block 42", signed)
            # Verifikasi kriptografis sig^e mod n == EM.
            spki = bytes.fromhex((td / "sementara/vdk_spki_der.hex").read_text().strip())
            i = spki.index(b"\x02\x82\x01\x01\x00")
            n = int.from_bytes(spki[i + 5:i + 261], "big")
            sig = None
            pos = signed.index(b"APK Sig Block 42")
            # Cari tanda tangan 256 byte yang memverifikasi ke EM PKCS#1 v1.5.
            for off in range(len(signed) - 256):
                cand = int.from_bytes(signed[off:off + 256], "big")
                if cand >= n:
                    continue
                em = pow(cand, 65537, n).to_bytes(256, "big")
                if em[:2] == b"\x00\x01" and em[205:224] == bytes.fromhex(
                        "3031300d060960864801650304020105000420"):
                    sig = em
                    break
            self.assertIsNotNone(sig, "tanda tangan RSA tidak terverifikasi sig^e mod n == EM")
            self.assertLess(pos, len(signed))

            key = td / "sementara/vdk_rsa_key.hex"
            orig = key.read_text()
            # Hex invalid tidak boleh menjadi nol.
            key.write_text("z" + orig[1:])
            (td / "hasil/vueapp-signed-dyn.apk").unlink()
            bad = run([str(elf)], td)
            self.assertNotEqual(bad.returncode, 0)
            self.assertFalse((td / "hasil/vueapp-signed-dyn.apk").exists())
            # Satu nibble dp rusak: self-verify anti-Bellcore membatalkan.
            lines = orig.splitlines()
            ch = lines[2][10]
            lines[2] = lines[2][:10] + ("0" if ch != "0" else "1") + lines[2][11:]
            key.write_text("\n".join(lines) + "\n")
            bad2 = run([str(elf)], td)
            self.assertNotEqual(bad2.returncode, 0)
            self.assertIn("self-verify", bad2.stdout + bad2.stderr)
            self.assertFalse((td / "hasil/vueapp-signed-dyn.apk").exists())
            key.write_text(orig)


class TestBrPkg(unittest.TestCase):
    def sh(self, script, env):
        full = ". \"$BR_PKG_DIR/br_pkg.sh\"\n" + script
        return run(["sh", "-c", full], ROOT, env=env)

    def buat_paket(self, td, nama="uji", extra=None, entry="echo halo-paket\n"):
        src = Path(td) / ("src-" + nama)
        src.mkdir(exist_ok=True)
        (src / "jalan.sh").write_text(entry)
        (src / "modul.vu").write_text("fu() hasil angka {\n    balik 0\n}\n")
        if extra:
            extra(src)
        return src

    def test_install_dispatch_tamper_dan_penolakan(self):
        with tempfile.TemporaryDirectory() as td:
            home = str(Path(td) / "berries")
            keys = Path(td) / "keys"
            env = {"BR_PKG_DIR": str(ROOT / "tools/berries_pkg"), "BERRIES_HOME": home}
            r = self.sh(f'br_pkg_gen_keys "{keys}"', env)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            # Gen keys kedua menolak menimpa.
            r = self.sh(f'br_pkg_gen_keys "{keys}"', env)
            self.assertNotEqual(r.returncode, 0)
            pub = keys / "viana-ed25519-pub.pem"
            priv = keys / "viana-ed25519-priv.pem"
            fp = hashlib.sha256(subprocess.check_output(
                ["openssl", "pkey", "-pubin", "-in", str(pub), "-outform", "DER"])).hexdigest()
            env_pin = dict(env, BERRIES_PUBKEY=str(pub), BERRIES_PUBKEY_SHA256=fp)

            src = self.buat_paket(td)
            vpkg = Path(td) / "uji.vpkg"
            r = self.sh(f'br_pkg_pack "{src}" uji 1.0 uji jalan.sh "{priv}" "{vpkg}"', env_pin)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            # Pubkey override tanpa pin ditolak.
            env_nopin = dict(env, BERRIES_PUBKEY=str(pub))
            r = self.sh(f'br_pkg_install "{vpkg}"', env_nopin)
            self.assertNotEqual(r.returncode, 0)
            # Install + dispatch sah (Perify memindai modul.vu saat install).
            r = self.sh(f'br_pkg_install "{vpkg}"', env_pin)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            r = self.sh("br_pkg_dispatch uji", env_pin)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("halo-paket", r.stdout)
            # Isi paket diubah setelah install: dispatch menolak.
            entry = Path(home) / "paket/uji/jalan.sh"
            entry.write_text("echo jahat\n")
            r = self.sh("br_pkg_dispatch uji", env_pin)
            self.assertNotEqual(r.returncode, 0)
            self.assertNotIn("jahat", r.stdout)

            # HTTP polos ditolak sebelum jaringan.
            env_http = dict(env_pin, BERRIES_REPO_URL="http://127.0.0.1:9/paket")
            r = self.sh("br_pkg_fetch uji", env_http)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("HTTP", r.stdout + r.stderr)

            # Biner executable asing di payload ditolak Perify/pemindaian.
            def tambah_bin(s):
                b = s / "jahat"
                b.write_bytes(b"\x7fELF" + b"\0" * 64)
                b.chmod(0o755)
            src2 = self.buat_paket(td, "binpkg", extra=tambah_bin)
            vpkg2 = Path(td) / "binpkg.vpkg"
            r = self.sh(f'br_pkg_pack "{src2}" binpkg 1.0 binpkg jalan.sh "{priv}" "{vpkg2}"', env_pin)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            r = self.sh(f'br_pkg_install "{vpkg2}"', env_pin)
            self.assertNotEqual(r.returncode, 0)

            # Manifest kedaluwarsa (replay) ditolak walau tanda tangan sah.
            work = Path(td) / "replay"
            work.mkdir()
            with tarfile.open(vpkg) as tf:
                tf.extractall(work)
            manifest = (work / "manifest.br").read_text()
            manifest = "\n".join(
                ("kedaluwarsa=1000000000" if ln.startswith("kedaluwarsa=") else ln)
                for ln in manifest.splitlines()) + "\n"
            (work / "manifest.br").write_text(manifest)
            subprocess.run(["openssl", "pkeyutl", "-sign", "-inkey", str(priv), "-rawin",
                            "-in", str(work / "manifest.br"), "-out", str(work / "manifest.br.sig")],
                           check=True)
            vpkg3 = Path(td) / "replay.vpkg"
            with tarfile.open(vpkg3, "w:gz") as tf:
                for name in ("manifest.br", "manifest.br.sig", "payload.tar.gz"):
                    tf.add(work / name, arcname=name)
            r = self.sh(f'br_pkg_install "{vpkg3}"', env_pin)
            self.assertNotEqual(r.returncode, 0)


class TestPerifyV2(unittest.TestCase):
    def scan(self, td, name, text):
        spec = importlib.util.spec_from_file_location("pv", ROOT / "bin/br-perify-v2.py")
        pv = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(pv)
        f = Path(td) / name
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text)
        return pv.scan_vu_file(str(f), do_autofix=False)[0]

    def test_multiline_dan_string_escape(self):
        with tempfile.TemporaryDirectory() as td:
            errs = self.scan(td, "a.vu",
                             'fu() hasil angka {\n'
                             '    cmd := sistem::env("X")\n'
                             '    x := "a//b"\n'
                             '    sistem::jalankan(\n'
                             '        cmd)\n'
                             '    balik 0\n}\n')
            self.assertTrue(any("taint" in m for _, m in errs), errs)
            errs = self.scan(td, "sementara/bp_cache/bp/b.vu",
                             'fu() hasil angka {\n'
                             '    k := sistem::env("X")\n'
                             '    balik 0\n}\n')
            self.assertTrue(any("blueprint" in m for _, m in errs), errs)


class TestStatikPipeline(unittest.TestCase):
    def test_default_aman(self):
        pkg = (ROOT / "tools/berries_pkg/br_pkg.sh").read_text()
        self.assertIn("https://viana.xmpdns.com:6045/paket", pkg)
        self.assertIn("--proto-redir", pkg)
        pipe = (ROOT / "bin/br-pipeline.sh").read_text()
        self.assertIn("--proto-redir '=https'", pipe)
        self.assertIn("Perify guard tidak tersedia", pipe)
        self.assertIn("_perify_satu", pipe)
        guard = (ROOT / "bin/br-perify-guard.sh").read_text()
        self.assertIn("vue-apk-sign-dyn.vu", guard)
        self.assertIn("bp_cache", guard)


if __name__ == "__main__":
    unittest.main(verbosity=2)
