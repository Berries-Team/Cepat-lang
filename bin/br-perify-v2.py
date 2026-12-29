#!/usr/bin/env python3
"""Perify v4 - Penjaga Proyek Terpadu Vue! VDK 2.1
Otomatis (tanpa flag tambahan):
  - Auto-perbaiki aman: izin 0600 kunci privat, +x skrip shell, rapikan = : ( ) di komentar //
  - Pre-flight ARM64: DUP_LOAD, WR_LIT, NEG_ARG, U16
  - Alur memori canggih: MEM-LEAK, MEM-DBL (double-free), MEM-UAF (use-after-free), MEM-PAIR (*_buat/*_tutup)
  - Keamanan & rilis: SEC-KEY, ELF-DYN/16K/HASH, APK-CRC/16K/V2SIG, sidik SHA-256
  - Keluaran ringkas berwarna 3 tingkat tanpa flag tambahan
"""
import glob
import hashlib
import json
import shutil
import textwrap
import os
import re
import stat
import struct
import sys
import zipfile

THEME = os.environ.get("BR_THEME", "ungu").strip().lower()
if THEME not in ("ungu", "biru", "hijau", "kuning", "cyan", "champagne", "gold", "mati"):
    THEME = "ungu"
_THEME_CODES = {
    "ungu": (141, 177),
    "biru": (39, 75),
    "hijau": (48, 84),
    "kuning": (221, 227),
    "cyan": (51, 87),
    "champagne": (223, 224),
    "gold": (220, 214),
}
USE_COLOR = (
    (sys.stdout.isatty() or os.environ.get("BR_FORCE_COLOR") == "1")
    and not os.environ.get("NO_COLOR")
    and os.environ.get("TERM") != "dumb"
    and THEME != "mati"
)
_tc1, _tc2 = _THEME_CODES.get(THEME, (141, 177))
C_RST = "\033[0m" if USE_COLOR else ""
C_WHITE = "\033[38;5;255m" if USE_COLOR else ""
C_YELLOW = "\033[1;38;5;221m" if USE_COLOR else ""
C_ORANGE = "\033[38;5;208m" if USE_COLOR else ""
C_RED = "\033[1;38;5;196m" if USE_COLOR else ""
C_BERRY = f"\033[1;38;5;{_tc1}m" if USE_COLOR else ""
C_ROSE = f"\033[38;5;{_tc2}m" if USE_COLOR else ""


def severity_color(msg: str) -> str:
    low = msg.lower()
    if any(k in low for k in ("double-free", "use-after-free", "kunci privat", "elf", "apk", "crc", "sysv", "sigill", "sigsegv", "vdk", "arsitektur", "perintah berbahaya", "kredensial", "sandbox", "bocor alamat")):
        return C_RED
    if any(k in low for k in ("bocor", "baca_u64", "tulis", "negatif", "u16", "izin", "pasangan")):
        return C_ORANGE
    return C_YELLOW


def check_sysv_hash(data: bytes):
    try:
        e_shoff = struct.unpack_from("<Q", data, 40)[0]
        e_shentsize, e_shnum, e_shstrndx = struct.unpack_from("<HHH", data, 58)
        if e_shoff == 0 or e_shnum == 0:
            return True, 0
        shdrs = [
            struct.unpack_from("<IIQQQQIIQQ", data, e_shoff + i * e_shentsize)
            for i in range(e_shnum)
        ]
        shstr_off = shdrs[e_shstrndx][4]
        def gstr(tbl, idx):
            end = data.index(b"\x00", tbl + idx)
            return data[tbl + idx:end].decode("ascii", errors="replace")
        sec = {gstr(shstr_off, sh[0]): sh for sh in shdrs}
        if ".hash" not in sec or ".dynsym" not in sec or ".dynstr" not in sec:
            return True, 0
        h_off = sec[".hash"][4]
        nbucket, nchain = struct.unpack_from("<II", data, h_off)
        buckets = struct.unpack_from(f"<{nbucket}I", data, h_off + 8)
        chains = struct.unpack_from(f"<{nchain}I", data, h_off + 8 + nbucket * 4)
        ds_off, ds_sz = sec[".dynsym"][4], sec[".dynsym"][5]
        str_off = sec[".dynstr"][4]
        def elf_hash(name_b: bytes) -> int:
            h = 0
            for b in name_b:
                h = ((h << 4) + b) & 0xFFFFFFFF
                g = h & 0xF0000000
                if g:
                    h ^= (g >> 24)
                h &= ~g & 0xFFFFFFFF
            return h
        missing = 0
        for idx in range(1, ds_sz // 24):
            st_name = struct.unpack_from("<I", data, ds_off + idx * 24)[0]
            if st_name == 0:
                continue
            end = data.index(b"\x00", str_off + st_name)
            nm_b = data[str_off + st_name:end]
            cur = buckets[elf_hash(nm_b) % nbucket]
            seen = 0
            found = False
            while cur != 0 and seen <= nchain:
                if cur == idx:
                    found = True
                    break
                cur = chains[cur]
                seen += 1
            if not found:
                missing += 1
        return missing == 0, missing
    except Exception:
        return False, -1


def has_apk_sig_block_v2(raw: bytes) -> bool:
    eocd_pos = raw.rfind(b"PK\x05\x06")
    if eocd_pos < 0 or eocd_pos + 22 > len(raw):
        return False
    cd_off = struct.unpack_from("<I", raw, eocd_pos + 16)[0]
    if cd_off < 24 or cd_off > len(raw):
        return False
    return raw[cd_off - 16:cd_off] == b"APK Sig Block 42"


def get_term_cols() -> int:
    env_c = os.environ.get("COLUMNS", "").strip()
    if env_c.isdigit() and int(env_c) >= 28:
        return int(env_c)
    try:
        return max(28, shutil.get_terminal_size((72, 24)).columns)
    except Exception:
        return 72


def wrap_hanging(msg: str, cols: int) -> list:
    # "     -> " = 8 kolom; baris lanjutan pakai 8 spasi agar sejajar lurus dengan awal teks
    text_w = max(16, cols - 10)
    wrapped = textwrap.wrap(msg, width=text_w, break_long_words=True, break_on_hyphens=False)
    if not wrapped:
        return [f"     {C_WHITE}-> {C_RST}"]
    lines_out = [f"     {C_WHITE}-> {wrapped[0]}{C_RST}"]
    for cont in wrapped[1:]:
        lines_out.append(f"        {C_WHITE}{cont}{C_RST}")
    return lines_out


def check_arch_parity() -> list:
    """Audit paritas biner x86_64 dan arm64 agar progres selalu seimbang."""
    errs = []
    pairs = [
        ("bin/vue-elf64-x86_64", 0x3E, True),
        ("bin/vue-elf64-arm64", 0xB7, True),
        ("bin/br-vu-x86_64", 0x3E, True),
        ("bin/br-vu-arm64", 0xB7, True),
        ("bin/perify-x86_64", 0x3E, True),
        ("bin/perify-arm64", 0xB7, True),
        ("bin/br-ai-x86_64", 0x3E, True),
        ("bin/br-ai-arm64", 0xB7, True),
        ("bin/br-analisis-x86_64", 0x3E, True),
        ("bin/br-analisis-arm64", 0xB7, True),
        ("hasil/libvue_x86_64.so", 0x3E, False),
        ("hasil/libvue_arm64.so", 0xB7, False),
    ]
    for path, exp_mach, need_exec in pairs:
        if not os.path.exists(path):
            errs.append((path, "biner pasangan arsitektur belum tersedia"))
            continue
        if need_exec and not os.access(path, os.X_OK):
            try:
                os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR)
            except Exception:
                errs.append((path, "izin eksekusi (+x) belum aktif"))
        try:
            with open(path, "rb") as f:
                hdr = f.read(20)
            if len(hdr) < 20 or hdr[:4] != b"\x7fELF":
                errs.append((path, "bukan berkas ELF64 valid"))
                continue
            e_mach = struct.unpack_from("<H", hdr, 18)[0]
            if e_mach != exp_mach:
                label = "x86_64" if exp_mach == 0x3E else "arm64"
                errs.append((path, f"arsitektur ELF tidak cocok (harus {label})"))
        except Exception:
            errs.append((path, "gagal membaca header ELF"))
    return errs


def save_sha256_cache(hashes: dict) -> bool:
    """Tulis cache hash secara atomik; kegagalan adalah error (fail-closed),
    bukan diam-diam lolos. Symlink pada sementara/ atau berkas cache ditolak."""
    try:
        if os.path.islink("sementara"):
            return False
        os.makedirs("sementara", mode=0o700, exist_ok=True)
        if os.path.islink("sementara") or not os.path.isdir("sementara"):
            return False
        dest = os.path.join("sementara", ".perify_sha256.json")
        if os.path.islink(dest):
            return False
        fd, tmp = __import__("tempfile").mkstemp(dir="sementara", prefix=".perify_sha256.")
        try:
            os.fchmod(fd, 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as cf:
                json.dump(hashes, cf, sort_keys=True, indent=2)
                cf.write("\n")
            os.replace(tmp, dest)
        except BaseException:
            try:
                os.unlink(tmp)
            except OSError:
                pass
            raise
        return True
    except Exception:
        return False


def strip_code_line(raw: str) -> str:
    """Buang komentar // dan kosongkan isi string (escape dihormati),
    agar pola berbahaya tidak dapat disembunyikan di balik // di dalam
    string dan sebaliknya isi string tidak memicu aturan kode."""
    out = []
    i = 0
    in_str = False
    while i < len(raw):
        ch = raw[i]
        if in_str:
            if ch == "\\":
                i += 2
                continue
            if ch == '"':
                in_str = False
                out.append('"')
            i += 1
            continue
        if ch == '"':
            in_str = True
            out.append('"')
            i += 1
            continue
        if ch == "/" and i + 1 < len(raw) and raw[i + 1] == "/":
            break
        out.append(ch)
        i += 1
    return "".join(out)


def logical_lines(lines: list):
    """Gabung baris fisik menjadi baris logis bila kurung belum seimbang,
    agar panggilan multi-line tidak lolos dari aturan taint/sink."""
    result = []
    buf = None
    start = 1
    depth = 0
    for idx, raw in enumerate(lines, 1):
        code = strip_code_line(raw)
        delta = code.count("(") - code.count(")")
        if buf is None:
            buf = raw.rstrip("\n")
            start = idx
            depth = delta
        else:
            buf = buf + " " + raw.strip()
            depth += delta
        if depth <= 0:
            result.append((start, buf))
            buf = None
            depth = 0
        elif idx - start > 50:
            result.append((start, buf))
            buf = None
            depth = 0
    if buf is not None:
        result.append((start, buf))
    return result


def format_block(title: str, items: list, failed_hdr: bool = False, is_saran: bool = False) -> str:
    cols = get_term_cols()
    out = []
    if failed_hdr:
        out.append(f"{C_RED}x gagal{C_RST}")
        out.append("")
    if is_saran:
        out.append(f"{C_YELLOW}[saran]{C_RST} {C_BERRY}Perify v4{C_RST}")
    else:
        out.append(f"{C_RED}{title}{C_RST}")
    out.append("")
    out.append("")
    for i, (loc, msg) in enumerate(items, 1):
        col = C_ROSE if is_saran else severity_color(msg)
        out.append(f"{i}. {col}{loc}{C_RST}")
        out.extend(wrap_hanging(msg, cols))
        if i != len(items):
            out.append("")
    return "\n".join(out)


def auto_fix_comments(path: str) -> int:
    """Rapikan karakter = : ( ) di komentar // secara aman (lewati baris Copyright dan URL)."""
    changed = 0
    if os.path.islink(path):
        return 0
    try:
        with open(path, "r", encoding="utf-8") as f:
            lines = f.readlines()
    except Exception:
        return 0
    new_lines = []
    for raw in lines:
        if "//" in raw:
            head, cmt = raw.split("//", 1)
            if "Copyright" not in cmt and "http" not in cmt and any(ch in cmt for ch in "=:()"):
                clean = cmt.replace("=", " ").replace(":", " ").replace("(", " ").replace(")", " ")
                # Rapikan spasi ganda tapi pertahankan newline di akhir
                nl = "\n" if clean.endswith("\n") else ""
                clean = re.sub(r"[ \t]{2,}", " ", clean.rstrip("\n")).strip()
                new_lines.append(f"{head}// {clean}{nl}")
                changed += 1
                continue
        new_lines.append(raw)
    if changed > 0:
        with open(path, "w", encoding="utf-8") as f:
            f.writelines(new_lines)
    return changed


def scan_vu_file(path: str, do_autofix: bool = True):
    errors = []
    advices = []
    fixed = 0
    if do_autofix:
        fixed = auto_fix_comments(path)

    if os.path.islink(path):
        return [(path, "berkas sumber tidak boleh symlink")], [], 0
    try:
        with open(path, "rb") as f:
            raw_bytes = f.read()
        text = raw_bytes.decode("utf-8")
    except Exception:
        return [(path, "berkas sumber bukan UTF-8 valid")], [], 0
    if "\x00" in text:
        return [(path, "berkas sumber memuat byte NUL")], [], 0
    lines = text.splitlines(True)

    alok = 0
    bebas = 0
    cur_fn = ""
    fn_start = 1
    scope_stack = [[set(), False, []]]
    fn_has_alok = False
    # Analisis kepemilikan presisi (paritas Perify native): alokasi per
    # variabel per fungsi, bukan hitung teks alok lawan bebas seberkas.
    fn_alok_list = []
    fn_balik_list = []
    fn_escape_list = []
    fn_anon_alok = 0
    fn_is_fu = False
    ctor_alok = False
    dtor_def = False
    defined_fns = set(re.findall(r"^\s*f\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(", text, re.M))
    fn_has_null_chk = False
    fn_has_guard = False
    fn_locals = 0
    tainted_vars = set()
    secret_tainted = set()
    fn_alok_vars = set()
    fn_returned_alok = False
    owned_ctors = set()
    fn_owned_vars = {}
    fn_has_cleanup_call = False
    fn_buf_sizes = {}
    _norm = path.replace("\\", "/")
    is_blueprint = ("blueprint/" in _norm or "bp_cache/" in _norm or _norm.startswith("paket/") or "/paket/" in _norm)

    def active_freed():
        u = set()
        for fs, _, _ in scope_stack:
            u |= fs
        return u

    def flush_fn():
        nonlocal scope_stack, fn_has_alok, fn_has_null_chk, fn_locals, tainted_vars, secret_tainted, fn_alok_vars, fn_returned_alok, fn_owned_vars, fn_has_cleanup_call, fn_buf_sizes
        nonlocal fn_alok_list, fn_balik_list, fn_escape_list, fn_anon_alok, ctor_alok
        if cur_fn:
            # Bocor nyata: alokasi variabel yang tidak dibebaskan pada jalur
            # yang berlanjut, tidak dikembalikan, dan tidak dialihkan
            # kepemilikannya. Bebas di cabang early-return tidak menutup
            # jalur normal, jadi tidak dihitung sebagai penutup.
            cover_bebas = []
            for _fs, _ret, _bl in scope_stack[:2]:
                cover_bebas += _bl
            for _v in sorted(set(fn_alok_list)):
                _cover = cover_bebas.count(_v) + fn_balik_list.count(_v) + fn_escape_list.count(_v)
                if fn_alok_list.count(_v) > _cover:
                    errors.append((f"{path}:{fn_start} ({cur_fn})", f"potensi bocor memori `{_v}` belum dibebaskan atau dialihkan kepemilikannya"))
            if fn_anon_alok > 0:
                errors.append((f"{path}:{fn_start} ({cur_fn})", "potensi bocor memori hasil mem::alok dibuang tanpa dibebaskan"))
            _short = cur_fn[2:].strip() if cur_fn.startswith("f ") else ""
            if fn_has_alok and re.search(r"(_buat|_init)$", _short):
                ctor_alok = True
            if fn_has_alok and not fn_has_null_chk:
                advices.append((f"{path}:{fn_start} ({cur_fn})", "celah null-check: belum ada `== 0` setelah mem::alok"))
            if fn_locals > 40:
                advices.append((f"{path}:{fn_start} ({cur_fn})", f"celah stack ARM64: {fn_locals} variabel lokal, pertimbangkan pecah fungsi"))
            if fn_returned_alok and cur_fn.startswith("f "):
                owned_ctors.add(cur_fn[2:].strip())
            if fn_owned_vars and not fn_has_cleanup_call:
                for ov, (oline, osrc) in fn_owned_vars.items():
                    advices.append((f"{path}:{oline} ({cur_fn})", f"celah kepemilikan antarfungsi: `{ov}` dari `{osrc}()` belum dibebaskan/ditutup"))
        scope_stack = [[set(), False, []]]
        fn_alok_list = []
        fn_balik_list = []
        fn_escape_list = []
        fn_anon_alok = 0
        fn_has_alok = False
        fn_has_null_chk = False
        fn_has_guard = False
        fn_locals = 0
        tainted_vars = set()
        secret_tainted = set()
        fn_alok_vars = set()
        fn_returned_alok = False
        fn_owned_vars = {}
        fn_has_cleanup_call = False
        fn_buf_sizes = {}

    for idx, raw in logical_lines(lines):
        st = raw.strip()
        if st.startswith("f ") or st.startswith("fu("):
            flush_fn()
            cur_fn = st.split("(")[0].strip()
            fn_start = idx
            fn_is_fu = st.startswith("fu(")
            _short = cur_fn[2:].strip() if cur_fn.startswith("f ") else ""
            if re.search(r"(_tutup|_bersih|_bebas|_hancur|_reset)$", _short):
                dtor_def = True

        code = strip_code_line(raw)
        if ":=" in code:
            fn_locals += 1
        if "mem::alok(" in code:
            alok += code.count("mem::alok(")
            fn_has_alok = True
        if "== 0" in code or "!= 0" in code:
            fn_has_null_chk = True
        if re.search(r"\bkalau\b", code):
            fn_has_guard = True
        if cur_fn.startswith("f "):
            fn_short = cur_fn[2:].strip()
            if fn_short and not st.startswith("f ") and re.search(rf"\b{re.escape(fn_short)}\s*\(", code):
                if not fn_has_guard:
                    advices.append((f"{path}:{idx} ({cur_fn})", f"celah rekursi: `{fn_short}` memanggil dirinya tanpa kondisi `kalau` sebelumnya"))

        # Reset hanya variabel yang dialokasikan ulang dari active_freed.
        # Alokasi variabel lain tidak boleh menghapus status bebas variabel
        # ini, karena itu membuka bypass double-free dan use-after-free.
        m_reassign = re.search(r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*:?=\s*mem::alok\(", code)
        n_alok_line = code.count("mem::alok(")
        if n_alok_line:
            if m_reassign:
                rptr = m_reassign.group(1)
                fn_alok_list.append(rptr)
                for _sc in scope_stack:
                    _sc[0].discard(rptr)
                if n_alok_line > 1:
                    fn_anon_alok += n_alok_line - 1
            elif re.match(r"^\s*balik\s+mem::alok\(", code) and not fn_is_fu:
                pass  # kepemilikan langsung dialihkan ke pemanggil
            else:
                fn_anon_alok += n_alok_line

        # Deteksi Use-After-Free (mem::baca_*/tulis_* setelah mem::bebas pada cabang yang sama)
        for m_use in re.finditer(r"mem::(?:baca|tulis)_u(?:64|32|8)\(\s*([A-Za-z_][A-Za-z0-9_]*)\s*,", code):
            uptr = m_use.group(1)
            if uptr in active_freed():
                errors.append((f"{path}:{idx}", f"use-after-free `{uptr}`, memori sudah dibebaskan sebelumnya"))

        for m_free in re.finditer(r"mem::bebas\(\s*([A-Za-z_][A-Za-z0-9_]*)\s*[,)]", code):
            bebas += 1
            ptr = m_free.group(1)
            if ptr in active_freed():
                errors.append((f"{path}:{idx}", f"double-free `{ptr}`, hapus mem::bebas ganda atau reset `{ptr} = 0`"))
            scope_stack[-1][0].add(ptr)
            scope_stack[-1][2].append(ptr)
        if "mem::bebas(" in code and not re.search(r"mem::bebas\(\s*[A-Za-z_][A-Za-z0-9_]*\s*[,)]", code):
            bebas += 1

        # Mengembalikan pointer yang sudah dibebaskan adalah use-after-free.
        # Mengembalikan variabel alokasi mengalihkan kepemilikan ke pemanggil.
        m_balik_var = re.match(r"^\s*balik\s+([A-Za-z_][A-Za-z0-9_]*)\s*$", code)
        if m_balik_var:
            _bv = m_balik_var.group(1)
            if _bv in active_freed():
                errors.append((f"{path}:{idx}", f"use-after-free `{_bv}` dikembalikan setelah mem::bebas"))
            if not fn_is_fu and _bv in fn_alok_list:
                fn_balik_list.append(_bv)

        # Pengalihan kepemilikan yang sah: disimpan ke field objek lain
        # lewat mem::tulis_u64/u32, atau diserahkan ke *_miliki dari modul
        # lain. *_miliki yang didefinisikan di berkas yang sama tidak
        # dipercaya, agar tidak menjadi bypass buatan sendiri.
        for m_st in re.finditer(r"mem::tulis_u(?:64|32)\(\s*([A-Za-z_][A-Za-z0-9_]*)\s*,[^,]+,\s*([A-Za-z_][A-Za-z0-9_]*)\s*\)", code):
            if m_st.group(2) in fn_alok_list and m_st.group(1) != m_st.group(2):
                fn_escape_list.append(m_st.group(2))
        for m_mil in re.finditer(r"([A-Za-z_][A-Za-z0-9_]*_miliki)\s*\(([^)]*)\)", code):
            if m_mil.group(1) in defined_fns:
                continue
            for _arg in m_mil.group(2).split(","):
                _a = _arg.strip()
                if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", _a) and _a in fn_alok_list:
                    fn_escape_list.append(_a)

        # Tandai cabang early-return agar free di cabang error tidak bocor ke luar
        if re.match(r"^\s*balik\b", code):
            scope_stack[-1][1] = True

        # Kelola kedalaman kurung kurawal per baris. Bebas dari cabang yang
        # berlanjut merambat ke induk; bebas dari cabang early-return tidak.
        for ch in code:
            if ch == "{":
                scope_stack.append([set(), False, []])
            elif ch == "}" and len(scope_stack) > 1:
                child_freed, child_ret, child_bebas = scope_stack.pop()
                if not child_ret or len(scope_stack) < 2:
                    scope_stack[-1][0].update(child_freed)
                    scope_stack[-1][2] += child_bebas

        if code.count("mem::baca_u64(") >= 2:
            errors.append((f"{path}:{idx}", "dua mem::baca_u64() dalam 1 baris, pisah ke variabel lokal"))
        if re.search(r"mem::tulis_u(?:64|32|8)\([^,]+,[^,]+,\s*-?\d+\s*\)", code):
            errors.append((f"{path}:{idx}", "literal di argumen ke-3 mem::tulis, simpan ke variabel dulu"))
        if re.search(r",\s*-\d+", code) and "mem::" not in code:
            errors.append((f"{path}:{idx}", "literal negatif di argumen fungsi, pakai `neg := 0 - n`"))
        if "mem::baca_u16(" in code or "mem::tulis_u16(" in code:
            errors.append((f"{path}:{idx}", "u16 belum tersedia di ARM64, susun dari baca_u8/tulis_u8"))
        # Deep security scan: SEC-CMD, SEC-CRED, SEC-HTTP
        if "sistem::jalankan(" in code:
            cl = code.lower()
            if any(bad in cl for bad in ("rm -rf /", "chmod 777", "curl ", "wget ")) and ("| sh" in cl or "| bash" in cl or "rm -rf /" in cl or "chmod 777" in cl):
                errors.append((f"{path}:{idx}", "perintah berbahaya terdeteksi di sistem::jalankan"))
        if any(tok in code for tok in ("ghp_", "AKIA", "AIza", "BEGIN PRIVATE KEY", "BEGIN RSA PRIVATE KEY")):
            errors.append((f"{path}:{idx}", "kredensial atau kunci rahasia tertanam di kode sumber"))
        if "http://" in code and "127.0.0.1" not in code and "localhost" not in code:
            advices.append((f"{path}:{idx}", "tautan http:// tanpa enkripsi, pertimbangkan https://"))
        if "arus::baris(" in raw and re.search(r"https?://|\.[a-z]{2,6}:[0-9]{2,5}", raw):
            errors.append((f"{path}:{idx}", "bocor alamat atau port ke output terminal di arus::baris"))

        # Perify v4: Taint analysis lintas baris (sumber -> propagasi -> sanitasi -> sink)
        m_assign = re.match(r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*:?=\s*(.+)$", code)
        if m_assign:
            lhs, rhs = m_assign.group(1), m_assign.group(2)
            if "mem::alok(" in rhs:
                fn_alok_vars.add(lhs)
            if any(san in rhs for san in ("saring_jalur(", "validasi(", "bersih_input(", "teks::saring(")):
                tainted_vars.discard(lhs)
                secret_tainted.discard(lhs)
            elif any(src in rhs for src in ("sistem::arg_ambil(", "jaringan::terima(", "arus::baca(")):
                tainted_vars.add(lhs)
            elif "sistem::env(" in rhs:
                tainted_vars.add(lhs)
                secret_tainted.add(lhs)
            else:
                for tv in list(tainted_vars):
                    if re.search(rf"\b{re.escape(tv)}\b", rhs):
                        tainted_vars.add(lhs)
                        break
                for sv in list(secret_tainted):
                    if re.search(rf"\b{re.escape(sv)}\b", rhs):
                        secret_tainted.add(lhs)
                        break
            # Track inter-procedural constructor capture
            m_ctor_call = re.search(r"\b([A-Za-z_][A-Za-z0-9_]*)\s*\(", rhs)
            if m_ctor_call and m_ctor_call.group(1) in owned_ctors:
                fn_owned_vars[lhs] = (idx, m_ctor_call.group(1))

        # Check ownership return / cleanup
        if re.match(r"^\s*balik\b", code):
            for av in fn_alok_vars:
                if re.search(rf"\b{re.escape(av)}\b", code):
                    fn_returned_alok = True
            for ov in list(fn_owned_vars.keys()):
                if re.search(rf"\b{re.escape(ov)}\b", code):
                    fn_owned_vars.pop(ov, None)
        if any(k in code for k in ("mem::bebas(", "_tutup(", "_bersih(", "_reset(", "_hancur(")):
            fn_has_cleanup_call = True

        # Taint sinks
        if "sistem::jalankan(" in code:
            for tv in tainted_vars:
                if re.search(rf"\b{re.escape(tv)}\b", code):
                    errors.append((f"{path}:{idx}", f"aliran data kotor (taint) `{tv}` masuk ke sistem::jalankan tanpa sanitasi"))
                    break
        if any(fk in code for fk in ("berkas::baca(", "berkas::tulis(", "berkas::hapus(")):
            if "../" in code or "/etc/" in code:
                errors.append((f"{path}:{idx}", "celah path traversal terdeteksi di akses berkas"))
        if "arus::baris(" in code:
            for sv in secret_tainted:
                if re.search(rf"\b{re.escape(sv)}\b", code):
                    errors.append((f"{path}:{idx}", f"aliran data sensitif `{sv}` bocor ke arus::baris"))
                    break

        # Perify v4: Gerbang izin & supply chain blueprint
        if is_blueprint:
            if ".berries_reg" in code or "sistem::env(" in code:
                errors.append((f"{path}:{idx}", "gerbang blueprint menolak akses kredensial atau konfigurasi privat"))

        # Perify v4.1: Cek ukuran mem::alok nol/negatif, overflow perkalian, & batas buffer statis
        if re.search(r"mem::alok\(\s*(?:0|-\d+)\s*\)", code):
            errors.append((f"{path}:{idx}", "ukuran mem::alok tidak valid (nol atau negatif)"))
        if re.search(r"mem::alok\([^)]*\*[^)]*\)", code):
            advices.append((f"{path}:{idx}", "potensi integer overflow perkalian sebelum mem::alok, tambahkan batas atas"))
        m_buf = re.match(r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*:?=\s*mem::alok\(\s*(\d+)\s*\)", code)
        if m_buf:
            fn_buf_sizes[m_buf.group(1)] = int(m_buf.group(2))
        m_oob = re.search(r"mem::(?:baca|tulis)_u(64|32|8)\(\s*([A-Za-z_][A-Za-z0-9_]*)\s*,\s*(-?\d+)", code)
        if m_oob:
            bits, bptr, boff = int(m_oob.group(1)), m_oob.group(2), int(m_oob.group(3))
            width = bits // 8
            if bptr in fn_buf_sizes:
                bsize = fn_buf_sizes[bptr]
                if boff < 0 or boff + width > bsize:
                    errors.append((f"{path}:{idx}", f"akses memori melewati batas buffer `{bptr}` (offset {boff}+{width} > ukuran {bsize})"))

    flush_fn()
    if ctor_alok and not dtor_def:
        advices.append((path, "celah siklus hidup: fungsi *_buat/*_init mengalokasikan memori tetapi belum punya pasangan *_tutup() di modul ini"))
    return errors, advices, fixed



def category_scores(errors: list, advices: list) -> dict:
    cats = {"memori": 100, "keamanan": 100, "siklus": 100, "stack": 100, "blueprint": 100}
    for _, msg in errors:
        ml = msg.lower()
        if any(k in ml for k in ("bocor memori", "use-after-free", "double-free", "batas buffer", "mem::alok", "baca_u64", "tulis")):
            cats["memori"] = max(0, cats["memori"] - 20)
        elif "blueprint" in ml:
            cats["blueprint"] = max(0, cats["blueprint"] - 30)
        else:
            cats["keamanan"] = max(0, cats["keamanan"] - 20)
    for _, msg in advices:
        ml = msg.lower()
        if "stack" in ml:
            cats["stack"] = max(60, cats["stack"] - 5)
        elif "siklus" in ml or "kepemilikan" in ml:
            cats["siklus"] = max(60, cats["siklus"] - 5)
        elif "overflow" in ml or "null-check" in ml:
            cats["memori"] = max(60, cats["memori"] - 5)
        elif "blueprint" in ml:
            cats["blueprint"] = max(60, cats["blueprint"] - 5)
        else:
            cats["keamanan"] = max(60, cats["keamanan"] - 5)
    return cats

def main():
    args = sys.argv[1:]
    mode = "penuh"
    target = None
    for a in args:
        if a in ("penuh", "artefak"):
            mode = a
        elif not a.startswith("--"):
            target = a

    errors = []
    advices = []
    total_fixed = 0

    if target:
        if os.path.islink(target) or not os.path.isfile(target):
            print(f"{C_RED}x gagal{C_RST}\n\n{C_RED}[eror]{C_RST}\n\n\n1. {C_RED}{target}{C_RST}\n     {C_WHITE}-> berkas tidak ditemukan{C_RST}", file=sys.stderr)
            return 1
        e, adv, fx = scan_vu_file(target, do_autofix=False)
        errors.extend(e)
        advices.extend(adv)
        if errors:
            print(format_block("[eror]", errors, failed_hdr=True))
        if advices:
            print(format_block("[saran] Perify v4", advices, is_saran=True))
        if not errors:
            score = max(70, 100 - len(advices) * 3)
            cs = category_scores(errors, advices)
            print(f"[ok] perify · {target} · skor {score}/100 · memori {cs['memori']} · keamanan {cs['keamanan']} · siklus {cs['siklus']} · stack {cs['stack']} · blueprint {cs['blueprint']}")
        return 1 if errors else 0

    # Auto-fix izin skrip shell (+x) dan kunci privat (0600)
    for pat in ("bin/*.sh", "alat/*.sh", "uji/*.sh"):
        for sp in glob.glob(pat):
            try:
                st = stat.S_IMODE(os.stat(sp).st_mode)
                if not (st & 0o100):
                    os.chmod(sp, st | 0o100)
                    total_fixed += 1
            except Exception:
                pass

    priv_key = os.path.join("sementara", "vdk_rsa_key.hex")
    if os.path.islink(priv_key):
        errors.append((priv_key, "kunci privat tidak boleh symlink"))
    elif os.path.isfile(priv_key):
        try:
            perm = stat.S_IMODE(os.stat(priv_key).st_mode)
            if perm & 0o077:
                os.chmod(priv_key, 0o600)
                total_fixed += 1
        except Exception:
            errors.append((priv_key, "gagal mengunci izin kunci privat ke 0600"))

    # Kunci privat tidak boleh di luar sementara/
    for root, dirs, files in os.walk("."):
        dirs[:] = [d for d in dirs if d not in (".git", "sementara")]
        for fn in files:
            is_priv = fn in ("vdk_rsa_key.hex",) or fn.endswith((".jks", ".keystore"))
            if fn.endswith(".pem") and not any(k in fn.lower() for k in ("-pub.", "_pub.", "public.")):
                try:
                    with open(os.path.join(root, fn), "r", encoding="utf-8", errors="ignore") as kf:
                        if "PRIVATE KEY" in kf.read(256):
                            is_priv = True
                except Exception:
                    pass
            if is_priv:
                p = os.path.join(root, fn)
                errors.append((p, "kunci privat di luar sementara/, pindahkan segera"))

    # Paritas biner x86_64 dan arm64
    errors.extend(check_arch_parity())

    # Cache sidik SHA-256 artefak
    artifact_hashes = {}

    # Layer ELF64 .so (ET_DYN, 16KB, SysV .hash, SHA-256)
    so_files = sorted(glob.glob("hasil/*.so"))
    for p in so_files:
        sz = os.path.getsize(p)
        with open(p, "rb") as f:
            data = f.read()
        artifact_hashes[p] = hashlib.sha256(data).hexdigest()
        if sz < 64 or data[:4] != b"\x7fELF":
            errors.append((p, "bukan berkas ELF64 valid"))
            continue
        e_type = struct.unpack_from("<H", data, 16)[0]
        if e_type != 3:
            errors.append((p, f"tipe ELF bukan ET_DYN (tipe={e_type})"))
        if sz % 16384 != 0:
            errors.append((p, f"ukuran belum rata 16KB ({sz} byte)"))
        ok_hash, missing = check_sysv_hash(data)
        if not ok_hash:
            errors.append((p, f"tabel SysV .hash tidak sinkron (hilang={missing})"))

    # Layer APK (CRC, 16KB arm64 lib, tanda tangan v2 untuk *-signed*.apk, SHA-256)
    apk_files = sorted(glob.glob("hasil/*.apk"))
    for p in apk_files:
        with open(p, "rb") as f:
            raw = f.read()
        artifact_hashes[p] = hashlib.sha256(raw).hexdigest()
        try:
            with zipfile.ZipFile(p, "r") as zf:
                bad = zf.testzip()
                if bad is not None:
                    errors.append((p, f"CRC rusak pada {bad}"))
                    continue
                for info in zf.infolist():
                    if info.filename == "lib/arm64-v8a/libvueapp.so":
                        fn_len, ex_len = struct.unpack_from("<HH", raw, info.header_offset + 26)
                        data_off = info.header_offset + 30 + fn_len + ex_len
                        if data_off % 16384 != 0:
                            errors.append((p, f"lib arm64 tidak rata 16KB (off={data_off})"))
        except Exception as exc:
            errors.append((p, f"gagal baca arsip APK ({exc})"))
            continue
        if "signed" in os.path.basename(p) and "unsigned" not in os.path.basename(p):
            if not has_apk_sig_block_v2(raw):
                errors.append((p, "blok tanda tangan APK v2 tidak ditemukan"))

    # BP-SANDBOX: pastikan blueprint/ dan sementara/bp_cache/ bebas symlink keluar & biner asing
    for bp_root in ("blueprint", "sementara/bp_cache"):
        if not os.path.isdir(bp_root):
            continue
        real_root = os.path.realpath(bp_root)
        for dp, dns, fns in os.walk(bp_root):
            for entry in list(dns) + list(fns):
                fp = os.path.join(dp, entry)
                if os.path.islink(fp):
                    errors.append((fp, "pelanggaran sandbox blueprint: symlink tidak diizinkan"))
                elif os.path.isfile(fp) and os.stat(fp).st_mode & 0o111:
                    errors.append((fp, "pelanggaran sandbox blueprint: berkas executable tidak diizinkan"))
            for fn in fns:
                ext = os.path.splitext(fn)[1].lower()
                if ext not in (".vu", ".b", ".md", ".txt", ".json", ".png", ".jpg", ".svg", ""):
                    errors.append((os.path.join(dp, fn), f"pelanggaran sandbox blueprint: berkas asing `{ext}`"))

    try:
        with open(os.path.abspath(__file__), "rb") as _pf:
            artifact_hashes["_perify_py"] = hashlib.sha256(_pf.read()).hexdigest()
    except Exception:
        errors.append(("bin/br-perify-v2.py", "gagal mengikat hash Perify"))
    if not save_sha256_cache(artifact_hashes):
        errors.append(("sementara/.perify_sha256.json", "gagal menulis cache hash Perify secara aman"))

    vu_files = []
    if mode == "penuh":
        vu_files = sorted(glob.glob("arsitek-vu/native/grafis/**/*.vu", recursive=True)
                          + glob.glob("uji/vdk/*.vu"))
        for bp_root in ("blueprint", os.path.join("sementara", "bp_cache")):
            if os.path.isdir(bp_root) and not os.path.islink(bp_root):
                for dp, dns, fns in os.walk(bp_root):
                    dns.sort()
                    for fn in sorted(fns):
                        if fn.lower().endswith(".vu"):
                            vu_files.append(os.path.join(dp, fn))
        vu_files = sorted(set(vu_files))
        for p in vu_files:
            # Tanpa autofix: berkas yang dipindai harus identik dengan yang
            # dipakai (hash terikat), Perify tidak mengubah sumber diam-diam.
            e, adv, fx = scan_vu_file(p, do_autofix=False)
            errors.extend(e)
            advices.extend(adv)
            total_fixed += fx

    score = max(0, 100 - len(errors) * 20 - len(advices) * 2)
    print(f"SUMMARY {len(vu_files)} {len(so_files)} {len(apk_files)} {len(errors)} {len(advices)} {score} {total_fixed}")
    if errors:
        print(format_block("[eror]", errors, failed_hdr=True))
    if advices:
        print(format_block("[saran] Perify v4", advices, is_saran=True))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
