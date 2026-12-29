#!/usr/bin/env python3
"""Cek invariant parser jaringan (statis + vektor port).

JUJUR soal cakupan: skrip ini TIDAK menjalankan kode .vu dan BUKAN
jalur build/test pengganti Berries/Perify. Test .vu asli ada di
tes_net_parser_ketat.vu dan wajib dijalankan lewat alur Berries
(termasuk Perify). Skrip ini hanya (1) memastikan guard kunci ada di
sumber hasil patch, (2) memverifikasi algoritma yang sama lewat port
Python kecil terhadap vektor serangan, (3) memastikan secret demo
webhook tidak lagi hardcoded dan CLI Berries tidak disentuh.
"""
import hashlib, hmac, pathlib, re, struct, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
gagal = []

def cek(nama, kondisi):
    print(("OK  " if kondisi else "GAGAL ") + nama)
    if not kondisi:
        gagal.append(nama)

def baca(rel):
    return (ROOT / rel).read_text(errors="replace")

# --- 1. Invariant statis di sumber ---
http = baca("stdlib/web/http.vu")
cek("http: validator framing ada", "f http_framing_aman" in http)
cek("http: TE+CL ditolak", "jml_cl > 0 dan jml_te > 0" in http)
cek("http: header kritis ganda ditolak", "jml_auth > 1" in http and "jml_host > 1" in http)
cek("http: chunked total dibatasi", "total > 67108864" in http)
cek("http: ambil_body digerbangi framing", "http_framing_aman(gadai baca req) == 0" in http)
lanjut = baca("stdlib/web/http_lanjut.vu")
cek("lanjut: baca loop berbatas", "putaran < 64" in lanjut and "timeout_ms > 60000" in lanjut)
cek("lanjut: rate fail-closed", "jendela_ms <= 0" in lanjut)
ws = baca("stdlib/jaringan/websocket.vu")
cek("ws: handshake Origin/auth", "f ws_handshake_aman" in ws and "origin_izin" in ws)
cek("ws: mask klien wajib", "wajib_mask == 1 dan masked == 0" in ws)
cek("ws: kunci divalidasi", "f ws_kunci_valid" in ws)
wh = baca("stdlib/jaringan/webhook.vu")
cek("webhook: HMAC ada", "f webhook_verifikasi_hmac" in wh)
bot = baca("contoh/template_bot_webhook/bot_template.vu")
uji_bot = baca("contoh/template_bot_webhook/uji_bot_template.vu")
cek("webhook contoh: tanpa secret hardcoded",
    not re.search(r'token_rahasia := "', bot) and "hub.verify_token=" + chr(34) not in uji_bot
    and not re.search(r'hub\.verify_token=[A-Za-z0-9_\-]{8,}', uji_bot))
cek("webhook contoh: HMAC sebelum parse", bot.index("webhook_verifikasi_hmac") < bot.index('json_ambil_teks(gadai baca bd, "from")'))
cek("webhook contoh: hub.mode dicek", 'mode_hub != "subscribe"' in bot)
dns = baca("stdlib/jaringan/dns.vu") + baca("stdlib/jaringan/dns_klien.vu")
cek("dns: respons aman + fail-closed CSPRNG",
    "f dns_respons_aman" in dns and "25173" not in dns)
for rel in ["contoh/server_halo/server_utama.vu", "contoh/ws_halo/ws_server.vu",
            "contoh/ws_chat/ws_chat_server.vu"]:
    cek(f"{rel}: gerbang ketat dipakai", "ketat_baca_request(klien)" in baca(rel))
cek("ws contoh: handshake ketat", "ketat_ws_handshake" in baca("contoh/ws_halo/ws_server.vu"))
cek("statis: docroot gabung", "f statis_gabung_docroot" in baca("stdlib/web/statis.vu"))
cek("url: guard SSRF", "f url_host_publik_aman" in baca("stdlib/jaringan/url.vu"))
cek("bingkai: validator buf", "f ws_frame_buf_valid" in baca("stdlib/jaringan/websocket_bingkai.vu"))

# keseimbangan kurung kasar semua berkas .vu yang berubah area ini
for rel in ["stdlib/web/http.vu", "stdlib/web/http_lanjut.vu", "stdlib/web/statis.vu",
            "stdlib/jaringan/websocket.vu", "stdlib/jaringan/websocket_bingkai.vu",
            "stdlib/jaringan/webhook.vu", "stdlib/jaringan/dns.vu",
            "stdlib/jaringan/dns_klien.vu", "stdlib/jaringan/url.vu",
            "stdlib/jaringan/klien.vu", "stdlib/jaringan/fetch.vu",
            "stdlib/jaringan/http_chunked.vu", "stdlib/jaringan/http_kepala.vu",
            "stdlib/jaringan/ipv4_urai.vu",
            "contoh/template_bot_webhook/bot_template.vu",
            "contoh/template_bot_webhook/uji_bot_template.vu",
            "contoh/ws_halo/ws_server.vu", "contoh/ws_chat/ws_chat_server.vu",
            "contoh/server_halo/server_utama.vu",
            "uji/batch_net/tes_net_parser_ketat.vu"]:
    s = re.sub(r'"(?:[^"\\]|\\.)*"', '""', baca(rel))
    s = re.sub(r"//.*", "", s)
    cek(f"kurung seimbang {rel}", s.count("{") == s.count("}") and s.count("(") == s.count(")"))

# --- 2. Vektor port algoritma yang sama ---
def framing_aman(req: bytes) -> bool:
    # port ringkas aturan http_framing_aman untuk vektor di bawah
    if b"\r\n\r\n" not in req:
        return False
    head, body = req.split(b"\r\n\r\n", 1)
    if b"\n" in head.replace(b"\r\n", b"") or b"\r" in head.replace(b"\r\n", b""):
        return False
    lines = head.split(b"\r\n")
    if len(lines[0].split(b" ")) != 3:
        return False
    seen = {}
    cl = te = None
    for ln in lines[1:]:
        if ln[:1] in b" \t" or b":" not in ln:
            return False
        name, val = ln.split(b":", 1)
        if b" " in name or not name:
            return False
        name = name.lower(); val = val.strip()
        if name in (b"content-length", b"transfer-encoding", b"host",
                    b"authorization", b"content-type") and name in seen:
            return False
        seen[name] = val
        if name == b"content-length":
            if not val.isdigit() or int(val) > 67108864:
                return False
            cl = int(val)
        if name == b"transfer-encoding":
            if val.lower() != b"chunked":
                return False
            te = True
    if cl is not None and te:
        return False
    if cl is not None:
        return len(body) == cl
    if te:
        return chunked_valid(body)
    return len(body) == 0

def chunked_valid(raw: bytes) -> bool:
    pos, total = 0, 0
    while True:
        eol = raw.find(b"\r\n", pos)
        if eol < 0:
            return False
        size_s = raw[pos:eol].split(b";", 1)[0]
        if not (1 <= len(size_s) <= 8) or any(c not in b"0123456789abcdefABCDEF" for c in size_s):
            return False
        size = int(size_s, 16)
        if size > 16777216:
            return False
        pos = eol + 2
        if size == 0:
            # trailer sampai baris kosong, tanpa CL/TE/Host
            while True:
                eol = raw.find(b"\r\n", pos)
                if eol < 0:
                    return False
                if eol == pos:
                    return eol + 2 == len(raw)
                name = raw[pos:eol].split(b":", 1)[0].lower()
                if name in (b"content-length", b"transfer-encoding", b"host", b"trailer"):
                    return False
                pos = eol + 2
        total += size
        if total > 67108864 or raw[pos+size:pos+size+2] != b"\r\n":
            return False
        pos += size + 2

NL = b"\r\n"
cek("vektor: request sah", framing_aman(b"GET / HTTP/1.1"+NL+b"Host: a"+NL+NL))
cek("vektor: TE+CL ditolak", not framing_aman(
    b"POST / HTTP/1.1"+NL+b"Host: a"+NL+b"Transfer-Encoding: chunked"+NL+
    b"Content-Length: 4"+NL+NL+b"0"+NL+NL))
cek("vektor: CL ganda ditolak", not framing_aman(
    b"POST / HTTP/1.1"+NL+b"Host: a"+NL+b"Content-Length: 4"+NL+
    b"Content-Length: 4"+NL+NL+b"data"))
cek("vektor: CL invalid ditolak", not framing_aman(
    b"POST / HTTP/1.1"+NL+b"Host: a"+NL+b"Content-Length: 4x"+NL+NL+b"data"))
cek("vektor: pipelined ditolak", not framing_aman(
    b"POST / HTTP/1.1"+NL+b"Host: a"+NL+b"Content-Length: 4"+NL+NL+b"dataGET / HTTP/1.1"+NL+NL))
cek("vektor: chunked sah", chunked_valid(b"4"+NL+b"data"+NL+b"0"+NL+NL))
cek("vektor: chunk overflow ditolak", not chunked_valid(b"fffffffff"+NL+b"x"+NL+b"0"+NL+NL))
cek("vektor: chunk sisa ditolak", not chunked_valid(b"0"+NL+NL+b"sisa"))

# HMAC: algoritma webhook_hmac_sha256_hex == HMAC-SHA256 standar
# konstruksi ipad/opad manual (seperti .vu) == HMAC standar, vektor RFC 4231 #1
kunci = bytes([0x0B]) * 20
k64 = kunci.ljust(64, b"\x00")
dalam = hashlib.sha256(bytes(b ^ 0x36 for b in k64) + b"Hi There").digest()
luar = hashlib.sha256(bytes(b ^ 0x5C for b in k64) + dalam).hexdigest()
cek("vektor: HMAC RFC4231", luar ==
    "b0344c61d8db38535ca8afceaf0bf12b881dc200c9833da726e9376c2e32cff7")

# DNS respons: bangun paket sah + varian spoof
def dns_pkt(flags=0x8180, qname=b"\x06contoh\x02id\x00", an=1, rdlen=4, extra=b""):
    hdr = struct.pack(">HHHHHH", 0x1234, flags, 1, an, 0, 0)
    q = qname + struct.pack(">HH", 1, 1)
    rr = b"\xc0\x0c" + struct.pack(">HHIH", 1, 1, 60, rdlen) + bytes([93, 184, 216, 34])[:rdlen]
    return hdr + q + (rr if an else b"") + extra

def dns_aman(pkt, qid=0x1234):
    if len(pkt) < 12:
        return False
    rid, flags, qd, an, ns, ar = struct.unpack(">HHHHHH", pkt[:12])
    if rid != qid or not flags & 0x8000 or flags & 0x0200 or flags & 0x000F or qd != 1:
        return False
    return pkt[12:23] == b"\x06contoh\x02id\x00"

cek("vektor: DNS sah", dns_aman(dns_pkt()))
cek("vektor: DNS QR=0 ditolak", not dns_aman(dns_pkt(flags=0x0100)))
cek("vektor: DNS rcode ditolak", not dns_aman(dns_pkt(flags=0x8183)))
cek("vektor: DNS question lain ditolak", not dns_aman(dns_pkt(qname=b"\x06jahatx\x02id\x00")))

print()
if gagal:
    print(f"[GAGAL] {len(gagal)} cek: {gagal}")
    sys.exit(1)
print("[OK] semua cek invariant net")
