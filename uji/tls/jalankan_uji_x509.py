#!/usr/bin/env python3
"""Uji autentikasi X.509 TLS 1.3 Vue-Lang: vektor positif/negatif dan
interoperabilitas server TLS 1.3 asli (Python ssl/OpenSSL) lokal.

PKI uji dibangun independen di Python (DER + RSA/ECDSA/Ed25519 murni,
hashlib) dengan kunci khusus pengujian di bawah ini; kunci tersebut
BUKAN rahasia dan tidak boleh dipakai di luar pengujian. Sertifikat
hasil juga diverifikasi silang dengan openssl bila tersedia.

Urutan wajib fail-closed: Perify guard penuh, Perify native tiap
berkas, invariant statis, resolver modul asli, Perify hasil gabungan,
kompilasi, eksekusi vektor, lalu interoperabilitas. Tidak ada opsi
melewati Perify. CLI Berries tidak diubah.
"""
import base64
import hashlib
import platform
import re
import socket
import ssl
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FILES = [
    "stdlib/kripto/chacha20.vu",
    "stdlib/kripto/poly1305.vu",
    "stdlib/kripto/aead_chacha_poly.vu",
    "stdlib/kripto/hkdf_sha256.vu",
    "stdlib/kripto/sha512.vu",
    "stdlib/kripto/bignum.vu",
    "stdlib/kripto/rsa_verifikasi.vu",
    "stdlib/kripto/p256_ecdsa.vu",
    "stdlib/kripto/x25519.vu",
    "stdlib/kripto/ed25519_verifikasi.vu",
    "stdlib/kripto/csprng.vu",
    "stdlib/kripto/tls13_kunci.vu",
    "stdlib/jaringan/jabat_tangan_tls13.vu",
    "stdlib/jaringan/rekaman_tls.vu",
    "stdlib/jaringan/selesai_tls13.vu",
    "stdlib/jaringan/der_x509.vu",
    "stdlib/jaringan/x509_verifikasi.vu",
    "stdlib/jaringan/sesi_tls13.vu",
]
IMPORTS = [
    "stdlib/kripto/chacha20.vu",
    "stdlib/kripto/poly1305.vu",
    "stdlib/kripto/aead_chacha_poly.vu",
    "stdlib/kripto/hkdf_sha256.vu",
    "stdlib/kripto/sha512.vu",
    "stdlib/kripto/bignum.vu",
    "stdlib/kripto/rsa_verifikasi.vu",
    "stdlib/kripto/p256_ecdsa.vu",
    "stdlib/kripto/x25519.vu",
    "stdlib/kripto/ed25519_verifikasi.vu",
    "stdlib/kripto/csprng.vu",
    "stdlib/kripto/tls13_kunci.vu",
    "stdlib/jaringan/jabat_tangan_tls13.vu",
    "stdlib/jaringan/rekaman_tls.vu",
    "stdlib/jaringan/selesai_tls13.vu",
    "stdlib/jaringan/der_x509.vu",
    "stdlib/jaringan/x509_verifikasi.vu",
    "stdlib/jaringan/sesi_tls13.vu",
]

import secrets
# ---------- DER ----------
def der_len(n):
    if n<128: return bytes([n])
    b=n.to_bytes((n.bit_length()+7)//8,'big'); return bytes([0x80|len(b)])+b
def tlv(tag,content): return bytes([tag])+der_len(len(content))+content
def seq(*parts): return tlv(0x30,b''.join(parts))
def setof(*parts): return tlv(0x31,b''.join(sorted(parts)))
def oid(arcs):
    out=[40*arcs[0]+arcs[1]]
    for a in arcs[2:]:
        stack=[a&0x7f]; a>>=7
        while a: stack.append(0x80|(a&0x7f)); a>>=7
        out+=reversed(stack)
    return tlv(0x06,bytes(out))
def integer(v):
    if v==0: b=b'\x00'
    else:
        b=v.to_bytes((v.bit_length()+7)//8,'big')
        if b[0]&0x80: b=b'\x00'+b
    return tlv(0x02,b)
def bitstring(content,unused=0): return tlv(0x03,bytes([unused])+content)
def octet(content): return tlv(0x04,content)
def utf8(s): return tlv(0x0c,s.encode())
def ia5(s): return tlv(0x16,s.encode())
def boolean(v): return tlv(0x01,b'\xff' if v else b'\x00')
NULL=b'\x05\x00'
def utctime(y,mo,d,h=0,mi=0,s=0): return tlv(0x17,f"{y%100:02d}{mo:02d}{d:02d}{h:02d}{mi:02d}{s:02d}Z".encode())
def gentime(y,mo,d,h=0,mi=0,s=0): return tlv(0x18,f"{y:04d}{mo:02d}{d:02d}{h:02d}{mi:02d}{s:02d}Z".encode())
def explicit(n,content): return tlv(0xa0+n,content)
def implicit_prim(n,content): return tlv(0x80+n,content)
def name(cn=None,o=None):
    rdns=[]
    if o: rdns.append(setof(seq(oid([2,5,4,10]),utf8(o))))
    if cn: rdns.append(setof(seq(oid([2,5,4,3]),utf8(cn))))
    return seq(*rdns)
# ---------- RSA ----------
def is_prob_prime(n,rounds=24):
    if n<2: return False
    small=[2,3,5,7,11,13,17,19,23,29,31,37]
    for p in small:
        if n%p==0: return n==p
    d=n-1; r=0
    while d%2==0: d//=2; r+=1
    for _ in range(rounds):
        a=2+secrets.randbelow(n-3); x=pow(a,d,n)
        if x in (1,n-1): continue
        for _ in range(r-1):
            x=x*x%n
            if x==n-1: break
        else: return False
    return True
def gen_prime(bits):
    while True:
        c=secrets.randbits(bits)| (1<<(bits-1)) | 1
        if is_prob_prime(c): return c
def rsa_keygen(bits=2048,e=65537):
    while True:
        p=gen_prime(bits//2); q=gen_prime(bits//2)
        if p==q: continue
        n=p*q
        if n.bit_length()!=bits: continue
        phi=(p-1)*(q-1)
        try: d=pow(e,-1,phi)
        except ValueError: continue
        return dict(n=n,e=e,d=d,p=p,q=q)
DI_SHA256=bytes.fromhex('3031300d060960864801650304020105000420')
DI_SHA1=bytes.fromhex('3021300906052b0e03021a05000414')
def rsa_pkcs1_sign(key,msg,digest='sha256'):
    h=hashlib.new(digest,msg).digest()
    di=DI_SHA256 if digest=='sha256' else DI_SHA1
    k=(key['n'].bit_length()+7)//8
    em=b'\x00\x01'+b'\xff'*(k-len(di)-len(h)-3)+b'\x00'+di+h
    return pow(int.from_bytes(em,'big'),key['d'],key['n']).to_bytes(k,'big')
def mgf1(seed,length):
    out=b''; ctr=0
    while len(out)<length:
        out+=hashlib.sha256(seed+ctr.to_bytes(4,'big')).digest(); ctr+=1
    return out[:length]
def rsa_pss_sign(key,msg,salt=None):
    if salt is None: salt=secrets.token_bytes(32)
    k=(key['n'].bit_length()+7)//8
    mhash=hashlib.sha256(msg).digest()
    H=hashlib.sha256(b'\x00'*8+mhash+salt).digest()
    db=b'\x00'*(k-32-32-2)+b'\x01'+salt
    masked=bytes(a^b for a,b in zip(db,mgf1(H,k-33)))
    em_bits=key['n'].bit_length()-1
    lead=8*k-em_bits
    masked=bytes([masked[0]& (0xff>>lead)])+masked[1:]
    em=masked+H+b'\xbc'
    return pow(int.from_bytes(em,'big'),key['d'],key['n']).to_bytes(k,'big')
def rsa_spki(key):
    return seq(seq(oid([1,2,840,113549,1,1,1]),NULL),bitstring(seq(integer(key['n']),integer(key['e']))))
def rsa_pkcs8(key):
    # PKCS#1 RSAPrivateKey inside PKCS8
    p,q,e,d,n=key['p'],key['q'],key['e'],key['d'],key['n']
    priv=seq(integer(0),integer(n),integer(e),integer(d),integer(p),integer(q),
             integer(d%(p-1)),integer(d%(q-1)),integer(pow(q,-1,p)))
    return seq(integer(0),seq(oid([1,2,840,113549,1,1,1]),NULL),octet(priv))
# ---------- P-256 ----------
P256_P=0xffffffff00000001000000000000000000000000ffffffffffffffffffffffff
P256_N=0xffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551
P256_B=0x5ac635d8aa3a93e7b3ebbd55769886bc651d06b0cc53b0f63bce3c3e27d2604b
P256_G=(0x6b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296,
        0x4fe342e2fe1a7f9b8ee7eb4a7c0f9e162bce33576b315ececbb6406837bf51f5)
def ec_add(P,Q):
    if P is None: return Q
    if Q is None: return P
    x1,y1=P; x2,y2=Q
    if x1==x2 and (y1+y2)%P256_P==0: return None
    if P==Q: lam=(3*x1*x1-3)*pow(2*y1,-1,P256_P)%P256_P
    else: lam=(y2-y1)*pow(x2-x1,-1,P256_P)%P256_P
    x3=(lam*lam-x1-x2)%P256_P; y3=(lam*(x1-x3)-y1)%P256_P
    return (x3,y3)
def ec_mul(k,P=P256_G):
    R=None
    while k:
        if k&1: R=ec_add(R,P)
        P=ec_add(P,P); k>>=1
    return R
def ec_keygen():
    d=1+secrets.randbelow(P256_N-1); return dict(d=d,Q=ec_mul(d))
def ec_spki(key,curve_oid=(1,2,840,10045,3,1,7)):
    q=b'\x04'+key['Q'][0].to_bytes(32,'big')+key['Q'][1].to_bytes(32,'big')
    return seq(seq(oid([1,2,840,10045,2,1]),oid(list(curve_oid))),bitstring(q))
def ec_pkcs8(key):
    q=b'\x04'+key['Q'][0].to_bytes(32,'big')+key['Q'][1].to_bytes(32,'big')
    priv=seq(integer(1),octet(key['d'].to_bytes(32,'big')),explicit(1,bitstring(q)))
    return seq(integer(0),seq(oid([1,2,840,10045,2,1]),oid([1,2,840,10045,3,1,7])),octet(priv))
def ecdsa_sign(key,msg):
    z=int.from_bytes(hashlib.sha256(msg).digest(),'big')
    while True:
        k=1+secrets.randbelow(P256_N-1); R=ec_mul(k); r=R[0]%P256_N
        if r==0: continue
        s=pow(k,-1,P256_N)*(z+r*key['d'])%P256_N
        if s: return seq(integer(r),integer(s))
# ---------- Ed25519 ----------
ED_P=2**255-19; ED_L=2**252+27742317777372353535851937790883648493
ED_D=(-121665*pow(121666,-1,ED_P))%ED_P; ED_I=pow(2,(ED_P-1)//4,ED_P)
def ed_xrecover(y):
    xx=(y*y-1)*pow(ED_D*y*y+1,-1,ED_P)%ED_P
    x=pow(xx,(ED_P+3)//8,ED_P)
    if (x*x-xx)%ED_P: x=x*ED_I%ED_P
    if x&1: x=ED_P-x
    return x
ED_BY=4*pow(5,-1,ED_P)%ED_P; ED_B=(ed_xrecover(ED_BY),ED_BY)
def ed_add(P,Q):
    x1,y1=P; x2,y2=Q
    t=ED_D*x1*x2*y1*y2%ED_P
    return ((x1*y2+x2*y1)*pow(1+t,-1,ED_P)%ED_P,(y1*y2+x1*x2)*pow(1-t,-1,ED_P)%ED_P)
def ed_mul(k,P=ED_B):
    R=(0,1)
    while k:
        if k&1: R=ed_add(R,P)
        P=ed_add(P,P); k>>=1
    return R
def ed_encode(P):
    x,y=P; b=bytearray(y.to_bytes(32,'little'))
    if x&1: b[31]|=0x80
    return bytes(b)
def ed_keygen(seed=None):
    if seed is None: seed=secrets.token_bytes(32)
    h=hashlib.sha512(seed).digest()
    a=int.from_bytes(h[:32],'little'); a&= (1<<254)-8; a|=1<<254
    return dict(seed=seed,a=a,prefix=h[32:],pub=ed_encode(ed_mul(a)))
def ed_sign(key,msg):
    r=int.from_bytes(hashlib.sha512(key['prefix']+msg).digest(),'little')%ED_L
    R=ed_encode(ed_mul(r))
    h=int.from_bytes(hashlib.sha512(R+key['pub']+msg).digest(),'little')%ED_L
    S=(r+h*key['a'])%ED_L
    return R+S.to_bytes(32,'little')
def ed_spki(key): return seq(seq(oid([1,3,101,112])),bitstring(key['pub']))
def ed_pkcs8(key):
    return seq(integer(0),seq(oid([1,3,101,112])),octet(octet(key['seed'])))

# Kunci KHUSUS PENGUJIAN (bukan rahasia).
KEYS_JSON = '{\n "rsa_root": {\n  "n": "0xac5fcfb36ae9e86fe61071cdb196d49aa91f9ab94e3f6c778412a98b6438d2917101a6bf03cf98712ea1207a5ff1d5c9378eb1593a6fa057486a9f329ce4516855e4e883affa7d7124ad80c273cd57db7b6855f97abbe72379fb7c00f170e56aadce040e762dc30e389990ed5497e403664732752d8c2b2c0d484ac43b72194cb24e4e14ce10dc19ca79c9013c34624d06dbfa5f336f27568079f619cf6ac447850c43502958c2159ea4650c7cdf9f1180e0e81c29ecd1cce1c902e03fc453629b52823d37ad74281b4d83f401d7562f5b4a5ede3a3ca29aea5ac05ab1f5e5b996ac062a26dadad55d9aae7cb4d0c6bfdf05a2d0db8bfa1ce217ef9683403403",\n  "e": "0x10001",\n  "d": "0x53483761c8561b2775509cab75121ac65ed0164151bcf2fb0ba4b8a5d05663e641633add2f4a2dad018a77d6a8647f96287198de338d9b3a9092733850f53f1fd9e02f36f0df659c34cc5f5993f9b26928c6d0432939800373fc3d7d7729c4ae362b436a794ec2df2c19861c24b2fe4766331ffddd73cba80d02d09cdedbd1bca12b9b3efb381e026abf59906d5e7421d8cae95eacdf8e63a6eb84438cdc6ce53b4e08961f21362149b0b86828d0991a82f6b4a597753957ca12cd2f85f20be9c958da34679ee654b82ace04b84ba27d9727ad55853ac715ae4dd8a20c079b410a8b2110fa6857b620fd315b0b492a3be0016d14fa0b4c8dbf38196dccd8a99",\n  "p": "0xe16391909929c2ca51a59d74a84ccaba4d5a1358d09641ccf1bfddfe94b787f30f8177d83e1797eb3f11d8d1ff8587e3a6dd3c4af11f3b0c82c1f82029060891f9f030747ea3d8bc37b72a178f839a25d762d709f9d7787ca7225e1ccfa3ada82249cf3d7bc114e12d09f861ba47007e325eadc7f3d980c6a78c17a0059cb69d",\n  "q": "0xc3c900bb63ee86ebcb9a9221cd170deefb6082b1dd5d239a75e598f469a84a6aa4790a8fc9b1045f69632f89424b32e6bc82c4d037f082564511fa8fd019dce4e5a9f489f8233c92944b670f3bbc2b35efbf226f54d4d49bd36d1b18763a9deebd5f67771e489574f5cf4d42338d17d742576ce5ebb47d885313baae20f7431f"\n },\n "rsa_inter": {\n  "n": "0x8e75bbc73b9e61acbcd4bff659beffcd52f5616abb5f73ba8645d00fc0c22f0d548c89a68dce234c77cf6026e2dc161dce20f5dfb4838455c3869d15e5f8308777e8082aea134638ab045b53235a59b06e8b8b3b91b36b16e78fff4b7a963b52908801ce9924367a9cea54cb81796ea2d3e0f014e77723aa98533f7b1e387809fc7c97b6fa168282d42859f08b859bc114c17e70e1608e590710d0dce8f3426c9d6c4ae8d7e0208d1a7e5857f31590c727ffc0d61d0aa5cc402000523b08f6d5362041bb4a04d598d847d26571ca9df69a8a88be46207d233b0c05ebd1213e6b27bc7fe5a9e6993f045dfcceb17083f996b4146f562c5cd67e1056577da322d9",\n  "e": "0x10001",\n  "d": "0x78e7b8ffc53c8d3f326009af85c991866c22ef93cb049eceae48afe5bebdcf7b2bc7bec789506b2aea002965b761fcaf3d134239a3157f89de50f01ef6b7665082d67da0165b575c9ee02ab5ebaa31b6888b8c167978e1a965cc136ab6d6abf04dd3f05cac224cce51409bc8bfd114b1c2cb0457697ef6d941405dff1acde829a3e575a8a91cd358fa154f26c925d4f3ca4964ea52ae42f9b901a200a0855c33761b0b6d195ca99acea745cffc40792eb967ed871a0e9f0ce42ec9eae38f6e2a25c6dadc5bf8e08099eafca800f23061f86541caedf23c26cff0a22934ea3d7723fffe744fd90c088ea53cb1fc56bd9f088ae69b81408e6e68680c9eb24df801",\n  "p": "0xd23b5e2999bbd9e63615726fda142751b2a5f2554d3ff443646c157fa7cf0f6f3564aff7418c9f1423cd797e61a8a96a91ea74d40615c0650e89abb4f766de0903157a44121962a50f8d1a5fbcf19dbf262f1185e5f90476beb78403f742ac682ec83cbf0f3f32857819109d395aa4917134e97d79249e0fa8b7e3d2c19a41d9",\n  "q": "0xad794cd16e603e7a2ca5870e248e3031c47591750cccb6582b977089f9ad5f00238e08ef79c126058fdfa03e9243fc1e4e5a864b8a1e77522521285a514742fb7320de5ccf42b76197295800db6e20a1c088944d94b4a6818b0e6a10a70e0dac038a1a0c61c0265e67908a9a8f418e51d3ebc3d01d03d7fc34a3c83f4e124901"\n },\n "rsa_leaf": {\n  "n": "0x930b2dfe1b83934a5d738147efdab547e4dbabaea8f7cc71b3b314e8b0c58ef6997df3ec5b91e98b39bbdfe1db21a159f37a09b43322b0a6f212c80d3cecb8d0866b6a76ad111ad461075b646edafc047b59a802ec702cb619123dd770627830f78aba4f84573b12bd25659050c4fc6c67ef119cc9f00da8c31dbe4449ca75377970c2185243a398e9ffb0745251faa8e5863d45cf2367b86ad9d9fb9229c98a1ce2be697d821dc5083f58b9689d1aa52811ad9060fd788482e69996b84c8d764daad5dbc0fa2f90f4f7fcadb6f7bd0812e14010350c3374d07831643643c68c69d30328bf7378629d4d5e0db2f605fdfb017def78a01441e7edfe0a6697931d",\n  "e": "0x10001",\n  "d": "0x650e19ddb92b03dee7baa9eeb678a87d705b47f2114dbbc3a8ac3a82707a557644a6bb2c8502126f0c8e819ec6eaa5e91bdb932fb4b4f292c96afef19a1d5626793af93ff650fb0f5a5fa3ffb1efeda366e28704fb595c610979efe64fe65c93ca8c1cdee924ca0466d97ca361deff5bc1521bd8952fd5335664ea8e23e87005537ec482d92c148948d7dea93a21e440ac965741e2a9ad4d1624385128fb2c19f546daedca5224f45c8bbc50e4c9cc0ba53cdb27a8fb0c15c63fc3852b7300b8258c522d0c337b45e7d16bc43a6c26a7e5d723e9ef48bdf36506eea5e359fa0764730f162d0d94889e381a40fe69f24ca7acac6897aa6702c14296a0a7ce2601",\n  "p": "0xac99db3a3da62f5de5a394acb041393c948ca0bf42c1cf0bd9073c4be61cd39956fc47eeeb618902195b52b64786a9ebc10dd957dcdf351b290b36be91df0b8fa697a021eb4d6f08071ef860eb1a1675dcc6eb0975534e88c238550806144e7f61036349965560bec59ae5d8a1f8921fae469f8b85e6044b2cd104cc99cde989",\n  "q": "0xda17f868f610994ddb56b3482c98d0241aa4a67b7cf248ca03db150fca2c4e7cff304e58e48541e07b07e51c50510078bc5c500ea8d7d88cfc9c4ee66f0b2170933973c91f3e4e882f1a1c46c250982dec439067ac9bfd96d39fdfbe3630361c523b75fc77370052e39b3b39906d7d04131c6cf4e2b43fe7f38eb249e770bbf5"\n },\n "rsa_untrusted": {\n  "n": "0x81637bddf5b2c0c0028a6d16348e16bbda3dbaacdd0bec55cdd96a3a9d170ca1e4d3ad5b0359bdbe65b2239f35df3234ba9e3f4ec095fc7d8bb9cc79ac72eb901cad521293e3c47001369e19b3e0c9030b5c866b47fd07c82897be0f903fcc9208c9d0b15d9c957c908d9563f4230f091cc8235eabc6f3793ebde715e90a1edf8a0549984d90bc620c6c7337d51663f4b2231204c4c56dff47144b237158d3256c6ee6929c083767b55136cdf2e12961fce9fcba2686e2fc6b8248a0b642f213f1029a1d1cebcffb88239fc5a08597362f27e5ec05e4607746b557c6cff5e0d52dacb2db1c4cd2acb99bc6122f1ce8cfb3b09915ec52fa5521869513dbfcc187",\n  "e": "0x10001",\n  "d": "0x41ecde8009603ab59a95cd5f3307f2ad64556f780468bed239403dcfff9a6ee54e224c81c303469a6c5687afe75301d1bc04455d6ae300f336ee4430fa9cd3496a53252e320c2b5aa6439dea9aac3dbf3f5ab562941b688ba3a32d43e0cba100075a4ceb1237663341b3e21a3b9a615ed33b664a265c08520e95d3d86614b205970ea6f2cb1b89018507384a4e005f1e8d590b532875234347394bea503861c0f49aae0722346736799afaa3bb2dac78aaa4df55c48c968313f77320a7dfc8877e79fa3b5b90d883e445ac0e6a484f1c2b812cef8a23c18bcd54ee3d8754a648e3f4eac86e3617bbc95f891047872d1988cb5af007c9450e4c5cc9e97590471",\n  "p": "0x9690cd89d97e1ed03b95938bcc66bee8544fa9a4f7bbf06cc6831b8703b9945677c79a62a8fcde2b551e74774ad1b7c1ce96d2592c825cbbec68474b1073fa6e9e7cd6929efb5271168541cfefccab710501b9eaf4f9bb11f4a20d58a2567aa66f45b8e77ac3e08bf373f39769b9359d15da73d6ec301583b5df1de0c80076f9",\n  "q": "0xdbfe5fd5274c3c7133c32535fb9a13f1e5ecbb91d1a27c47f6f6d9b7ef41e200b5646cecba48f9f7107498e34ec0058290799b068b1c7b565f7f06ab6d9ffbe21c2bc8c64ebe2ab4c99e3de9be4958e82a4ac8a4084e097e3ae2df53650cd57532759543c8cc7cf829ead6e59b619447ea3800ba41d01ea8513245f69bd29c7f"\n },\n "rsa_weak": {\n  "n": "0x8a8121d5784638ddc34357f43aec85c12261d42eb50931e2787b1f53fa2c09524a7d3830ed0b35f311f69e24ca1afcb0554fbc6ab639b05b821139309972e578520acbc862557e3e5e6195102a291a9db262266fa201904343d1634513fd2cae4af457b78dea20cb0d9c615b71c7bf51a3a5034f7b14b757b976c1c83b2d5b2f",\n  "e": "0x10001",\n  "d": "0x887a4a1e914f90c5649d3d53d9a42b006ea2bb73f2cbc6ae044e3e467fa358e40fa667f23e01e7fd465c1ee4dd89ce28eb4790c00e23b655d54aa771ee22bb5d6b3f301df74d719980420ab2fbce3fbbcc0d2243a97ab4c5abc624f977b19298ec92ad79e9d24268e52eabe3b32642616de80b39539e0ecfd0ebd780138ae9a1",\n  "p": "0xb89d95dd9d2d6e414005a2dff6abd20a4f2fa5fdf5c071b994bc04ed8ed9b3477de172192aae5636573ee3b8ccd214598f4e28a3d8e8c210462dd85c949858f9",\n  "q": "0xc00f2ca6f1ec2cfaa94e5e6c358bbf291bb1ff3d5ec8d83212ae43c26e8deb7317e7528144f85e095d4ea70933b5e8d7efc485f131a37405e028ae62d078c767"\n },\n "ec_ca": {\n  "d": "0xa108377220970d74f47983440bbc787c25b9e6af7b4b28d260daa206a563008d"\n },\n "ec_leaf": {\n  "d": "0x96028e10876202b013d8d487b93168512d5b6f9cebb720a3359c94c30465b321"\n },\n "ed_ca": {\n  "seed": "202122232425262728292a2b2c2d2e2f303132333435363738393a3b3c3d3e3f"\n },\n "ed_leaf": {\n  "seed": "404142434445464748494a4b4c4d4e4f505152535455565758595a5b5c5d5e5f"\n }\n}'
import json as _json
_KEYS = _json.loads(KEYS_JSON)

def _rsa(name):
    k = _KEYS[name]
    return {f: int(k[f], 16) for f in ("n", "e", "d", "p", "q")}
def _ec(name):
    d = int(_KEYS[name]["d"], 16)
    return {"d": d, "Q": ec_mul(d)}
def _ed(name):
    return ed_keygen(bytes.fromhex(_KEYS[name]["seed"]))
RSA_ROOT = _rsa("rsa_root")
RSA_INTER = _rsa("rsa_inter")
RSA_LEAF = _rsa("rsa_leaf")
RSA_UNTRUSTED = _rsa("rsa_untrusted")
RSA_WEAK = _rsa("rsa_weak")
EC_CA = _ec("ec_ca")
EC_LEAF = _ec("ec_leaf")
ED_CA = _ed("ed_ca")
ED_LEAF = _ed("ed_leaf")

# ---------- pembangun sertifikat uji ----------
OID_BC = [2, 5, 29, 19]
OID_KU = [2, 5, 29, 15]
OID_EKU = [2, 5, 29, 37]
OID_SAN = [2, 5, 29, 17]
OID_SERVER_AUTH = [1, 3, 6, 1, 5, 5, 7, 3, 1]
OID_CLIENT_AUTH = [1, 3, 6, 1, 5, 5, 7, 3, 2]
OID_ANY_EKU = [2, 5, 29, 37, 0]
OID_SKI = [2, 5, 29, 14]
OID_AKI = [2, 5, 29, 35]
OID_NC = [2, 5, 29, 30]
OID_UNKNOWN_CRIT = [1, 2, 3, 4, 5, 6]

def ext(oid_arcs, value_der, critical=False):
    parts = [oid(oid_arcs)]
    if critical:
        parts.append(boolean(True))
    parts.append(octet(value_der))
    return seq(*parts)

def ext_bc(ca=True, pathlen=None, critical=True):
    parts = []
    if ca:
        parts.append(boolean(True))
    if pathlen is not None:
        parts.append(integer(pathlen))
    return ext(OID_BC, seq(*parts), critical)

def ext_ku(bits, critical=True):
    # bits: set nama; byte0 DS=0x80 NR=0x40 KE=0x20 DE=0x10 KA=0x08 KCS=0x04 CRL=0x02
    table = {"ds": 0x80, "nr": 0x40, "ke": 0x20, "de": 0x10,
             "ka": 0x08, "kcs": 0x04, "crl": 0x02}
    b0 = 0
    for name in bits:
        b0 |= table[name]
    unused = 0
    while unused < 7 and not (b0 & (1 << unused)):
        unused += 1
    return ext(OID_KU, bitstring(bytes([b0]), unused), critical)

def ext_eku(oids, critical=False):
    return ext(OID_EKU, seq(*[oid(o) for o in oids]), critical)

def ext_san(entries, critical=False):
    parts = []
    for kind, val in entries:
        if kind == "dns":
            parts.append(implicit_prim(2, val.encode()))
        elif kind == "ip":
            parts.append(implicit_prim(7, val))
        elif kind == "email":
            parts.append(implicit_prim(1, val.encode()))
    return ext(OID_SAN, seq(*parts), critical)

def alg_id(kind):
    if kind == "rsa256":
        return seq(oid([1, 2, 840, 113549, 1, 1, 11]), NULL)
    if kind == "rsa1":
        return seq(oid([1, 2, 840, 113549, 1, 1, 5]), NULL)
    if kind == "ecdsa256":
        return seq(oid([1, 2, 840, 10045, 4, 3, 2]))
    if kind == "ed":
        return seq(oid([1, 3, 101, 112]))
    if kind == "rsapss256":
        params = seq(
            explicit(0, seq(oid([2, 16, 840, 1, 101, 3, 4, 2, 1]), NULL)),
            explicit(1, seq(oid([1, 2, 840, 113549, 1, 1, 8]),
                            seq(oid([2, 16, 840, 1, 101, 3, 4, 2, 1]), NULL))),
            explicit(2, integer(32)),
        )
        return seq(oid([1, 2, 840, 113549, 1, 1, 10]), params)
    raise ValueError(kind)

def sign_tbs(kind, key, tbs):
    if kind == "rsa256":
        return rsa_pkcs1_sign(key, tbs, "sha256")
    if kind == "rsa1":
        return rsa_pkcs1_sign(key, tbs, "sha1")
    if kind == "rsapss256":
        return rsa_pss_sign(key, tbs, salt=bytes(range(32)))
    if kind == "ecdsa256":
        return ecdsa_sign(key, tbs)
    if kind == "ed":
        return ed_sign(key, tbs)
    raise ValueError(kind)

def make_cert(subject, issuer, spki, sig_kind, sign_key, serial=0x1001,
              nb=(2025, 1, 1), na=(2030, 1, 1), extensions=(), version=3,
              nb_general=False, na_general=False, tbs_alg_kind=None,
              raw_validity=None, signature_override=None):
    def waktu(t, general):
        if general:
            return gentime(*t)
        return utctime(*t)
    validity = raw_validity or seq(waktu(nb, nb_general), waktu(na, na_general))
    parts = []
    if version == 3:
        parts.append(explicit(0, integer(2)))
    elif version == 2:
        parts.append(explicit(0, integer(1)))
    parts.append(integer(serial))
    parts.append(alg_id(tbs_alg_kind or sig_kind))
    parts.append(issuer)
    parts.append(validity)
    parts.append(subject)
    parts.append(spki)
    if extensions:
        parts.append(explicit(3, seq(*extensions)))
    tbs = seq(*parts)
    sig = signature_override
    if sig is None:
        sig = sign_tbs(sig_kind, sign_key, tbs)
    return seq(tbs, alg_id(sig_kind), bitstring(sig))

def ca_extensions(pathlen=None, ku=("kcs", "crl"), eku=None):
    exts = [ext_bc(True, pathlen), ext_ku(ku)]
    if eku is not None:
        exts.append(ext_eku(eku))
    return exts

def leaf_extensions(san=(("dns", "localhost"), ("ip", bytes([127, 0, 0, 1]))),
                    ku=("ds",), eku=(OID_SERVER_AUTH,), extra=()):
    exts = [ext_bc(False)]
    if ku is not None:
        exts.append(ext_ku(ku))
    if eku is not None:
        exts.append(ext_eku(list(eku)))
    if san is not None:
        exts.append(ext_san(list(san)))
    exts.extend(extra)
    return exts

NOW = 1767225600  # 2026-01-01T00:00:00Z
TRANSCRIPT_HASH = bytes(range(32))

def cv_content(transcript_hash=TRANSCRIPT_HASH):
    return b" " * 64 + b"TLS 1.3, server CertificateVerify" + b"\x00" + transcript_hash

def make_cv(alg, sig):
    body = alg.to_bytes(2, "big") + len(sig).to_bytes(2, "big") + sig
    return bytes([15]) + len(body).to_bytes(3, "big") + body

def cv_rsa(key=RSA_LEAF, transcript_hash=TRANSCRIPT_HASH, salt=None):
    sig = rsa_pss_sign(key, cv_content(transcript_hash),
                       salt=salt if salt is not None else bytes(range(32)))
    return make_cv(0x0804, sig)

def cv_ec(key=EC_LEAF, transcript_hash=TRANSCRIPT_HASH):
    return make_cv(0x0403, ecdsa_sign(key, cv_content(transcript_hash)))

def cv_ed(key=ED_LEAF, transcript_hash=TRANSCRIPT_HASH):
    return make_cv(0x0807, ed_sign(key, cv_content(transcript_hash)))

def cert_message(certs):
    entries = b""
    for c in certs:
        entries += len(c).to_bytes(3, "big") + c + b"\x00\x00"
    body = b"\x00" + len(entries).to_bytes(3, "big") + entries
    return bytes([11]) + len(body).to_bytes(3, "big") + body

def build_pki():
    """Sertifikat dasar yang dipakai banyak kasus."""
    p = {}
    root_name = name("Vue Uji Root RSA", "Vue Uji")
    inter_name = name("Vue Uji Intermediate RSA", "Vue Uji")
    leaf_name = name("localhost", "Vue Uji")
    p["root"] = make_cert(root_name, root_name, rsa_spki(RSA_ROOT),
                          "rsa256", RSA_ROOT, serial=0x01,
                          extensions=ca_extensions())
    p["inter"] = make_cert(inter_name, root_name, rsa_spki(RSA_INTER),
                           "rsa256", RSA_ROOT, serial=0x02,
                           extensions=ca_extensions())
    p["leaf_rsa"] = make_cert(leaf_name, inter_name, rsa_spki(RSA_LEAF),
                              "rsa256", RSA_INTER, serial=0x03,
                              extensions=leaf_extensions())
    p["leaf_ec_via_inter"] = make_cert(
        leaf_name, inter_name, ec_spki(EC_LEAF), "rsa256", RSA_INTER,
        serial=0x04, extensions=leaf_extensions())
    ec_ca_name = name("Vue Uji CA EC", "Vue Uji")
    p["ec_ca"] = make_cert(ec_ca_name, ec_ca_name, ec_spki(EC_CA),
                           "ecdsa256", EC_CA, serial=0x05,
                           extensions=ca_extensions())
    p["leaf_rsa_via_ec"] = make_cert(
        leaf_name, ec_ca_name, rsa_spki(RSA_LEAF), "ecdsa256", EC_CA,
        serial=0x06, extensions=leaf_extensions())
    p["leaf_ec"] = make_cert(leaf_name, ec_ca_name, ec_spki(EC_LEAF),
                             "ecdsa256", EC_CA, serial=0x07,
                             extensions=leaf_extensions())
    ed_ca_name = name("Vue Uji CA Ed25519", "Vue Uji")
    p["ed_ca"] = make_cert(ed_ca_name, ed_ca_name, ed_spki(ED_CA),
                           "ed", ED_CA, serial=0x08,
                           extensions=ca_extensions())
    p["leaf_ed"] = make_cert(leaf_name, ed_ca_name, ed_spki(ED_LEAF),
                             "ed", ED_CA, serial=0x09,
                             extensions=leaf_extensions())
    untrusted_name = name("Vue Uji Root Tak Tepercaya", "Vue Uji")
    p["untrusted_root"] = make_cert(
        untrusted_name, untrusted_name, rsa_spki(RSA_UNTRUSTED),
        "rsa256", RSA_UNTRUSTED, serial=0x0a, extensions=ca_extensions())
    p["names"] = {
        "root": root_name, "inter": inter_name, "leaf": leaf_name,
        "ec_ca": ec_ca_name, "ed_ca": ed_ca_name,
        "untrusted": untrusted_name,
    }
    return p

def build_cases(p):
    """(nama, pesan_sertifikat, pesan_cv, [anchor], host, sekarang, harap_sukses)"""
    n = p["names"]
    cases = []
    def add(nama, certs, cv, anchors, host="localhost", now=NOW, ok=True):
        cases.append((nama, cert_message(certs), cv, anchors, host, now, ok))
    # --- positif ---
    add("OK_RANTAI_RSA_PSS", [p["leaf_rsa"], p["inter"]], cv_rsa(), [p["root"]])
    add("OK_LEAF_EC_CV_ECDSA", [p["leaf_ec_via_inter"], p["inter"]], cv_ec(), [p["root"]])
    add("OK_RANTAI_ECDSA_LEAF_RSA", [p["leaf_rsa_via_ec"]], cv_rsa(), [p["ec_ca"]])
    add("OK_LEAF_EC_RANTAI_EC", [p["leaf_ec"]], cv_ec(), [p["ec_ca"]])
    add("OK_ED25519_PENUH", [p["leaf_ed"]], cv_ed(), [p["ed_ca"]])
    add("OK_IP_SAN", [p["leaf_rsa"], p["inter"]], cv_rsa(), [p["root"]],
        host="127.0.0.1")
    # wildcard
    leaf_wild = make_cert(
        name("api.contoh.id"), n["root"], rsa_spki(RSA_LEAF), "rsa256",
        RSA_ROOT, serial=0x11,
        extensions=leaf_extensions(san=(("dns", "*.contoh.id"),)))
    add("OK_SAN_WILDCARD", [leaf_wild], cv_rsa(), [p["root"]],
        host="api.contoh.id")
    add("OK_SAN_WILDCARD_KAPITAL", [leaf_wild], cv_rsa(), [p["root"]],
        host="API.Contoh.ID")
    # IPv6 SAN
    leaf_v6 = make_cert(
        n["leaf"], n["root"], rsa_spki(RSA_LEAF), "rsa256", RSA_ROOT,
        serial=0x12,
        extensions=leaf_extensions(san=(
            ("ip", bytes(15) + b"\x01"),
            ("ip", bytes.fromhex("20010db8000000000000000000000001")),
        )))
    add("OK_IPV6_SAN", [leaf_v6], cv_rsa(), [p["root"]], host="::1")
    add("OK_IPV6_SAN_PENUH", [leaf_v6], cv_rsa(), [p["root"]],
        host="2001:0db8:0000:0000:0000:0000:0000:0001")
    # pinning leaf self-signed sebagai anchor eksplisit
    leaf_pin = make_cert(
        n["leaf"], n["leaf"], rsa_spki(RSA_LEAF), "rsa256", RSA_LEAF,
        serial=0x13, extensions=leaf_extensions())
    add("OK_PINNING_LEAF_ANCHOR", [leaf_pin], cv_rsa(), [leaf_pin])
    # root ikut disajikan dan identik anchor
    add("OK_ROOT_DISAJIKAN", [p["leaf_rsa"], p["inter"], p["root"]],
        cv_rsa(), [p["root"]])
    # GeneralizedTime
    leaf_gt = make_cert(
        n["leaf"], n["root"], rsa_spki(RSA_LEAF), "rsa256", RSA_ROOT,
        serial=0x14, nb=(2025, 6, 1), na=(2040, 6, 1),
        nb_general=True, na_general=True, extensions=leaf_extensions())
    add("OK_GENERALIZED_TIME", [leaf_gt], cv_rsa(), [p["root"]])
    # KU leaf absen; CA EKU absen; pathlen 0 intermediate langsung leaf
    leaf_noku = make_cert(
        n["leaf"], n["inter"], rsa_spki(RSA_LEAF), "rsa256", RSA_INTER,
        serial=0x15, extensions=leaf_extensions(ku=None))
    inter_pl0 = make_cert(
        n["inter"], n["root"], rsa_spki(RSA_INTER), "rsa256", RSA_ROOT,
        serial=0x16, extensions=ca_extensions(pathlen=0))
    add("OK_PATHLEN0_LANGSUNG_LEAF", [leaf_noku, inter_pl0], cv_rsa(),
        [p["root"]])
    # anchor intermediate (trust anchor bukan root)
    add("OK_ANCHOR_INTERMEDIATE", [p["leaf_rsa"]], cv_rsa(), [p["inter"]])
    # --- negatif: kepercayaan / rantai ---
    add("TOLAK_ANCHOR_SALAH", [p["leaf_rsa"], p["inter"]], cv_rsa(),
        [p["untrusted_root"]], ok=False)
    add("TOLAK_RANTAI_TERBALIK", [p["inter"], p["leaf_rsa"]], cv_rsa(),
        [p["root"]], ok=False)
    leaf_issuer_salah = make_cert(
        n["leaf"], name("Nama Penerbit Lain"), rsa_spki(RSA_LEAF),
        "rsa256", RSA_INTER, serial=0x17, extensions=leaf_extensions())
    add("TOLAK_NAMA_ISSUER_BEDA", [leaf_issuer_salah, p["inter"]],
        cv_rsa(), [p["root"]], ok=False)
    rusak = bytearray(p["leaf_rsa"])
    # ubah satu byte di dalam SAN localhost (di TBS) sesudah ditandatangani
    idx = bytes(rusak).find(b"localhost")
    rusak[idx] = ord("m")
    add("TOLAK_TBS_DIRUSAK", [bytes(rusak), p["inter"]], cv_rsa(),
        [p["root"]], ok=False)
    # tanda tangan rantai SHA-1
    leaf_sha1 = make_cert(
        n["leaf"], n["root"], rsa_spki(RSA_LEAF), "rsa1", RSA_ROOT,
        serial=0x18, extensions=leaf_extensions())
    add("TOLAK_SHA1_RANTAI", [leaf_sha1], cv_rsa(), [p["root"]], ok=False)
    # tanda tangan rantai RSA-PSS (belum didukung, wajib tolak jujur)
    leaf_pss_chain = make_cert(
        n["leaf"], n["root"], rsa_spki(RSA_LEAF), "rsapss256", RSA_ROOT,
        serial=0x19, extensions=leaf_extensions())
    add("TOLAK_PSS_RANTAI_BELUM_DIDUKUNG", [leaf_pss_chain], cv_rsa(),
        [p["root"]], ok=False)
    # kunci lemah 1024 leaf dan CA
    leaf_weak = make_cert(
        n["leaf"], n["root"], rsa_spki(RSA_WEAK), "rsa256", RSA_ROOT,
        serial=0x1a, extensions=leaf_extensions())
    add("TOLAK_RSA1024_LEAF", [leaf_weak], cv_rsa(RSA_WEAK), [p["root"]],
        ok=False)
    weak_ca_name = name("Vue Uji CA Lemah")
    weak_ca = make_cert(weak_ca_name, weak_ca_name, rsa_spki(RSA_WEAK),
                        "rsa256", RSA_WEAK, serial=0x1b,
                        extensions=ca_extensions())
    leaf_via_weak = make_cert(
        n["leaf"], weak_ca_name, rsa_spki(RSA_LEAF), "rsa256", RSA_WEAK,
        serial=0x1c, extensions=leaf_extensions())
    add("TOLAK_RSA1024_CA", [leaf_via_weak], cv_rsa(), [weak_ca], ok=False)
    # --- negatif: masa berlaku / waktu ---
    leaf_exp = make_cert(
        n["leaf"], n["root"], rsa_spki(RSA_LEAF), "rsa256", RSA_ROOT,
        serial=0x1d, nb=(2020, 1, 1), na=(2021, 1, 1),
        extensions=leaf_extensions())
    add("TOLAK_LEAF_KEDALUWARSA", [leaf_exp], cv_rsa(), [p["root"]], ok=False)
    leaf_future = make_cert(
        n["leaf"], n["root"], rsa_spki(RSA_LEAF), "rsa256", RSA_ROOT,
        serial=0x1e, nb=(2035, 1, 1), na=(2040, 1, 1),
        extensions=leaf_extensions())
    add("TOLAK_LEAF_BELUM_BERLAKU", [leaf_future], cv_rsa(), [p["root"]],
        ok=False)
    inter_exp = make_cert(
        n["inter"], n["root"], rsa_spki(RSA_INTER), "rsa256", RSA_ROOT,
        serial=0x1f, nb=(2020, 1, 1), na=(2021, 1, 1),
        extensions=ca_extensions())
    add("TOLAK_INTERMEDIATE_KEDALUWARSA", [p["leaf_rsa"], inter_exp],
        cv_rsa(), [p["root"]], ok=False)
    root_exp = make_cert(
        n["root"], n["root"], rsa_spki(RSA_ROOT), "rsa256", RSA_ROOT,
        serial=0x20, nb=(2020, 1, 1), na=(2021, 1, 1),
        extensions=ca_extensions())
    add("TOLAK_ANCHOR_KEDALUWARSA", [p["leaf_rsa"], p["inter"]], cv_rsa(),
        [root_exp], ok=False)
    add("TOLAK_WAKTU_NOL", [p["leaf_rsa"], p["inter"]], cv_rsa(),
        [p["root"]], now=0, ok=False)
    # --- negatif: hostname / SAN ---
    add("TOLAK_HOST_SALAH", [p["leaf_rsa"], p["inter"]], cv_rsa(),
        [p["root"]], host="jahat.contoh.id", ok=False)
    add("TOLAK_WILDCARD_DUA_LABEL", [leaf_wild], cv_rsa(), [p["root"]],
        host="a.b.contoh.id", ok=False)
    add("TOLAK_WILDCARD_TANPA_LABEL", [leaf_wild], cv_rsa(), [p["root"]],
        host="contoh.id", ok=False)
    add("TOLAK_IP_SALAH", [p["leaf_rsa"], p["inter"]], cv_rsa(),
        [p["root"]], host="127.0.0.2", ok=False)
    add("TOLAK_IPV6_SALAH", [leaf_v6], cv_rsa(), [p["root"]],
        host="::2", ok=False)
    leaf_nosan = make_cert(
        n["leaf"], n["root"], rsa_spki(RSA_LEAF), "rsa256", RSA_ROOT,
        serial=0x21, extensions=leaf_extensions(san=None))
    add("TOLAK_SAN_ABSEN_CN_SAJA", [leaf_nosan], cv_rsa(), [p["root"]],
        ok=False)
    leaf_partial_wild = make_cert(
        n["leaf"], n["root"], rsa_spki(RSA_LEAF), "rsa256", RSA_ROOT,
        serial=0x22,
        extensions=leaf_extensions(san=(("dns", "a*.contoh.id"),)))
    add("TOLAK_WILDCARD_PARSIAL", [leaf_partial_wild], cv_rsa(),
        [p["root"]], host="api.contoh.id", ok=False)
    leaf_ipmask = make_cert(
        n["leaf"], n["root"], rsa_spki(RSA_LEAF), "rsa256", RSA_ROOT,
        serial=0x23,
        extensions=leaf_extensions(san=(("ip", bytes(8)),)))
    add("TOLAK_IP_SAN_NETMASK", [leaf_ipmask], cv_rsa(), [p["root"]],
        host="127.0.0.1", ok=False)
    # --- negatif: peran / ekstensi ---
    leaf_clienteku = make_cert(
        n["leaf"], n["root"], rsa_spki(RSA_LEAF), "rsa256", RSA_ROOT,
        serial=0x24, extensions=leaf_extensions(eku=(OID_CLIENT_AUTH,)))
    add("TOLAK_EKU_CLIENT_SAJA", [leaf_clienteku], cv_rsa(), [p["root"]],
        ok=False)
    leaf_noeku = make_cert(
        n["leaf"], n["root"], rsa_spki(RSA_LEAF), "rsa256", RSA_ROOT,
        serial=0x25, extensions=leaf_extensions(eku=None))
    add("TOLAK_EKU_ABSEN", [leaf_noeku], cv_rsa(), [p["root"]], ok=False)
    leaf_anyeku = make_cert(
        n["leaf"], n["root"], rsa_spki(RSA_LEAF), "rsa256", RSA_ROOT,
        serial=0x26, extensions=leaf_extensions(eku=(OID_ANY_EKU,)))
    add("TOLAK_EKU_ANY_SAJA_LEAF", [leaf_anyeku], cv_rsa(), [p["root"]],
        ok=False)
    leaf_ku_salah = make_cert(
        n["leaf"], n["root"], rsa_spki(RSA_LEAF), "rsa256", RSA_ROOT,
        serial=0x27, extensions=leaf_extensions(ku=("ke",)))
    add("TOLAK_KU_LEAF_TANPA_DS", [leaf_ku_salah], cv_rsa(), [p["root"]],
        ok=False)
    leaf_is_ca = make_cert(
        n["leaf"], n["root"], rsa_spki(RSA_LEAF), "rsa256", RSA_ROOT,
        serial=0x28,
        extensions=[ext_bc(True), ext_ku(("ds", "kcs")),
                    ext_eku([OID_SERVER_AUTH]),
                    ext_san([("dns", "localhost")])])
    add("TOLAK_LEAF_IS_CA", [leaf_is_ca], cv_rsa(), [p["root"]], ok=False)
    inter_not_ca = make_cert(
        n["inter"], n["root"], rsa_spki(RSA_INTER), "rsa256", RSA_ROOT,
        serial=0x29,
        extensions=[ext_bc(False), ext_ku(("kcs",))])
    add("TOLAK_INTERMEDIATE_BUKAN_CA", [p["leaf_rsa"], inter_not_ca],
        cv_rsa(), [p["root"]], ok=False)
    inter_no_bc = make_cert(
        n["inter"], n["root"], rsa_spki(RSA_INTER), "rsa256", RSA_ROOT,
        serial=0x2a, extensions=[ext_ku(("kcs",))])
    add("TOLAK_INTERMEDIATE_TANPA_BC", [p["leaf_rsa"], inter_no_bc],
        cv_rsa(), [p["root"]], ok=False)
    inter_ku_salah = make_cert(
        n["inter"], n["root"], rsa_spki(RSA_INTER), "rsa256", RSA_ROOT,
        serial=0x2b, extensions=ca_extensions(ku=("ds",)))
    add("TOLAK_KU_CA_TANPA_KCS", [p["leaf_rsa"], inter_ku_salah],
        cv_rsa(), [p["root"]], ok=False)
    # pathlen: root pathlen0 tetapi ada intermediate di bawahnya
    root_pl0 = make_cert(
        n["root"], n["root"], rsa_spki(RSA_ROOT), "rsa256", RSA_ROOT,
        serial=0x2c, extensions=ca_extensions(pathlen=0))
    add("TOLAK_PATHLEN_ROOT_0", [p["leaf_rsa"], p["inter"]], cv_rsa(),
        [root_pl0], ok=False)
    # sub-intermediate di bawah intermediate pathlen0
    sub_name = name("Vue Uji Sub Intermediate")
    sub_inter = make_cert(
        sub_name, n["inter"], rsa_spki(RSA_UNTRUSTED), "rsa256",
        RSA_INTER, serial=0x2d, extensions=ca_extensions())
    leaf_via_sub = make_cert(
        n["leaf"], sub_name, rsa_spki(RSA_LEAF), "rsa256", RSA_UNTRUSTED,
        serial=0x2e, extensions=leaf_extensions())
    add("TOLAK_PATHLEN_INTER_0_SUB",
        [leaf_via_sub, sub_inter, inter_pl0], cv_rsa(), [p["root"]],
        ok=False)
    leaf_unknown_crit = make_cert(
        n["leaf"], n["root"], rsa_spki(RSA_LEAF), "rsa256", RSA_ROOT,
        serial=0x2f,
        extensions=leaf_extensions(extra=[ext(OID_UNKNOWN_CRIT,
                                               octet(b"x"), True)]))
    add("TOLAK_EKSTENSI_KRITIS_ASING", [leaf_unknown_crit], cv_rsa(),
        [p["root"]], ok=False)
    leaf_dup_ext = make_cert(
        n["leaf"], n["root"], rsa_spki(RSA_LEAF), "rsa256", RSA_ROOT,
        serial=0x30,
        extensions=leaf_extensions(extra=[ext_san([("dns", "localhost")])]))
    add("TOLAK_EKSTENSI_DUPLIKAT", [leaf_dup_ext], cv_rsa(), [p["root"]],
        ok=False)
    leaf_nc = make_cert(
        n["leaf"], n["root"], rsa_spki(RSA_LEAF), "rsa256", RSA_ROOT,
        serial=0x31,
        extensions=leaf_extensions(extra=[ext(OID_NC, seq(), True)]))
    add("TOLAK_NAME_CONSTRAINTS_BELUM_DIDUKUNG", [leaf_nc], cv_rsa(),
        [p["root"]], ok=False)
    # --- negatif: CertificateVerify ---
    cv_rusak = bytearray(cv_rsa())
    cv_rusak[-1] ^= 1
    add("TOLAK_CV_DIRUSAK", [p["leaf_rsa"], p["inter"]], bytes(cv_rusak),
        [p["root"]], ok=False)
    add("TOLAK_CV_TRANSCRIPT_BEDA", [p["leaf_rsa"], p["inter"]],
        cv_rsa(transcript_hash=bytes([9] * 32)), [p["root"]], ok=False)
    add("TOLAK_CV_ALG_BEDA_KUNCI", [p["leaf_rsa"], p["inter"]], cv_ec(),
        [p["root"]], ok=False)
    add("TOLAK_CV_PSS_SALT16", [p["leaf_rsa"], p["inter"]],
        cv_rsa(salt=bytes(range(16))), [p["root"]], ok=False)
    add("TOLAK_CV_ECDSA_R_NOL", [p["leaf_ec"]],
        make_cv(0x0403, seq(integer(0), integer(12345))), [p["ec_ca"]],
        ok=False)
    # --- negatif: struktur DER / sertifikat ---
    leaf_serial0 = make_cert(
        n["leaf"], n["root"], rsa_spki(RSA_LEAF), "rsa256", RSA_ROOT,
        serial=0, extensions=leaf_extensions())
    add("TOLAK_SERIAL_NOL", [leaf_serial0], cv_rsa(), [p["root"]], ok=False)
    leaf_v2 = make_cert(
        n["leaf"], n["root"], rsa_spki(RSA_LEAF), "rsa256", RSA_ROOT,
        serial=0x32, version=2, extensions=leaf_extensions())
    add("TOLAK_VERSI_V2", [leaf_v2], cv_rsa(), [p["root"]], ok=False)
    add("TOLAK_TRAILING_BYTE", [p["leaf_rsa"] + b"\x00", p["inter"]],
        cv_rsa(), [p["root"]], ok=False)
    # panjang indefinite pada SEQUENCE luar
    indef = b"\x30\x80" + p["leaf_rsa"][4:] + b"\x00\x00"
    add("TOLAK_PANJANG_INDEFINITE", [indef, p["inter"]], cv_rsa(),
        [p["root"]], ok=False)
    # tanggal tidak sah 30 Februari (GeneralizedTime)
    leaf_baddate = make_cert(
        n["leaf"], n["root"], rsa_spki(RSA_LEAF), "rsa256", RSA_ROOT,
        serial=0x33,
        raw_validity=seq(gentime(2025, 2, 30), gentime(2030, 1, 1)),
        extensions=leaf_extensions())
    add("TOLAK_TANGGAL_30_FEB", [leaf_baddate], cv_rsa(), [p["root"]],
        ok=False)
    # UTCTime dengan offset zona (bukan Z)
    leaf_offset = make_cert(
        n["leaf"], n["root"], rsa_spki(RSA_LEAF), "rsa256", RSA_ROOT,
        serial=0x34,
        raw_validity=seq(tlv(0x17, b"250101000000+0700"), utctime(2030, 1, 1)),
        extensions=leaf_extensions())
    add("TOLAK_UTCTIME_OFFSET", [leaf_offset], cv_rsa(), [p["root"]],
        ok=False)
    # kunci EC P-384 (OID kurva lain) wajib ditolak jujur
    p384_spki = seq(seq(oid([1, 2, 840, 10045, 2, 1]),
                        oid([1, 3, 132, 0, 34])),
                    bitstring(b"\x04" + bytes(96)))
    leaf_p384 = make_cert(
        n["leaf"], n["root"], p384_spki, "rsa256", RSA_ROOT,
        serial=0x35, extensions=leaf_extensions())
    add("TOLAK_P384_BELUM_DIDUKUNG", [leaf_p384], cv_ec(), [p["root"]],
        ok=False)
    # kunci Ed25519 identitas (small-order) sebagai leaf
    ed_identity_spki = seq(seq(oid([1, 3, 101, 112])),
                           bitstring(b"\x01" + bytes(31)))
    leaf_ed_id = make_cert(
        n["leaf"], n["ed_ca"], ed_identity_spki, "ed", ED_CA,
        serial=0x36, extensions=leaf_extensions())
    add("TOLAK_ED25519_IDENTITAS", [leaf_ed_id],
        make_cv(0x0807, bytes(64)), [p["ed_ca"]], ok=False)
    # tanda tangan rantai >= modulus
    sig_ge_n = RSA_ROOT["n"].to_bytes(256, "big")
    leaf_sig_ge = make_cert(
        n["leaf"], n["root"], rsa_spki(RSA_LEAF), "rsa256", RSA_ROOT,
        serial=0x37, extensions=leaf_extensions(),
        signature_override=sig_ge_n)
    add("TOLAK_TANDA_TANGAN_GE_MODULUS", [leaf_sig_ge], cv_rsa(),
        [p["root"]], ok=False)
    # --- kasus tepi tambahan ---
    add("OK_ANCHOR_KEDUA_COCOK", [p["leaf_rsa"], p["inter"]], cv_rsa(),
        [p["untrusted_root"], p["root"]])
    leaf_batas = make_cert(
        n["leaf"], n["root"], rsa_spki(RSA_LEAF), "rsa256", RSA_ROOT,
        serial=0x40, nb=(2026, 1, 1), na=(2026, 1, 1),
        extensions=leaf_extensions())
    add("OK_BATAS_WAKTU_PERSIS", [leaf_batas], cv_rsa(), [p["root"]],
        now=NOW)
    leaf_ext_lain = make_cert(
        n["leaf"], n["root"], rsa_spki(RSA_LEAF), "rsa256", RSA_ROOT,
        serial=0x41,
        extensions=leaf_extensions(
            eku=(OID_SERVER_AUTH, OID_CLIENT_AUTH),
            extra=[ext(OID_SKI, octet(bytes(20))),
                   ext(OID_UNKNOWN_CRIT, octet(b"bebas"))]))
    add("OK_EKSTENSI_NONKRITIS_ASING", [leaf_ext_lain], cv_rsa(),
        [p["root"]])
    leaf_tanpa_bc = make_cert(
        n["leaf"], n["root"], rsa_spki(RSA_LEAF), "rsa256", RSA_ROOT,
        serial=0x42,
        extensions=[ext_ku(("ds",)), ext_eku([OID_SERVER_AUTH]),
                    ext_san([("email", "uji@contoh.id"),
                             ("dns", "localhost")])])
    add("OK_LEAF_TANPA_BC_SAN_EMAIL", [leaf_tanpa_bc], cv_rsa(),
        [p["root"]])
    inter_eku_server = make_cert(
        n["inter"], n["root"], rsa_spki(RSA_INTER), "rsa256", RSA_ROOT,
        serial=0x43,
        extensions=ca_extensions(eku=[OID_SERVER_AUTH]))
    add("OK_CA_EKU_SERVER", [p["leaf_rsa"], inter_eku_server], cv_rsa(),
        [p["root"]])
    inter_tanpa_ku = make_cert(
        n["inter"], n["root"], rsa_spki(RSA_INTER), "rsa256", RSA_ROOT,
        serial=0x44, extensions=[ext_bc(True)])
    add("OK_CA_TANPA_KU", [p["leaf_rsa"], inter_tanpa_ku], cv_rsa(),
        [p["root"]])
    # titik EC leaf tidak pada kurva
    q_bad = b"\x04" + (EC_LEAF["Q"][0]).to_bytes(32, "big") + \
        ((EC_LEAF["Q"][1] + 1) % P256_P).to_bytes(32, "big")
    leaf_ec_bad = make_cert(
        n["leaf"], n["ec_ca"],
        seq(seq(oid([1, 2, 840, 10045, 2, 1]),
                oid([1, 2, 840, 10045, 3, 1, 7])), bitstring(q_bad)),
        "ecdsa256", EC_CA, serial=0x45, extensions=leaf_extensions())
    add("TOLAK_EC_TITIK_TAK_PADA_KURVA", [leaf_ec_bad], cv_ec(),
        [p["ec_ca"]], ok=False)
    # r >= n pada CV ECDSA
    add("TOLAK_CV_ECDSA_R_GE_N", [p["leaf_ec"]],
        make_cv(0x0403, seq(integer(P256_N), integer(12345))),
        [p["ec_ca"]], ok=False)
    # S >= L pada CV Ed25519
    sig_ed = bytearray(cv_ed())
    sig_ed[-32:] = ED_L.to_bytes(32, "little")
    add("TOLAK_CV_ED25519_S_GE_L", [p["leaf_ed"]], bytes(sig_ed),
        [p["ed_ca"]], ok=False)
    # y Ed25519 non-kanonis (= p) sebagai kunci leaf
    ed_y_p = seq(seq(oid([1, 3, 101, 112])),
                 bitstring(ED_P.to_bytes(32, "little")))
    leaf_ed_yp = make_cert(
        n["leaf"], n["ed_ca"], ed_y_p, "ed", ED_CA, serial=0x46,
        extensions=leaf_extensions())
    add("TOLAK_ED25519_Y_NONKANONIS", [leaf_ed_yp],
        make_cv(0x0807, bytes(64)), [p["ed_ca"]], ok=False)
    return cases

# ---------- generator program uji Vue ----------
HEX_HELPER = '''
f nilai_hex(b: angka) hasil angka {
    kalau (b >= 48 dan b <= 57) {
        balik b - 48
    }
    kalau (b >= 97 dan b <= 102) {
        balik b - 87
    }
    balik 0 - 1
}
f isi_hex(dst: angka, s: teks) hasil angka {
    n := teks::panjang(gadai baca s)
    i := 0
    selama (i * 2 < n) {
        p1 := i * 2
        p2 := p1 + 1
        b1 := teks::byte_di(gadai baca s, p1)
        b2 := teks::byte_di(gadai baca s, p2)
        hi := nilai_hex(b1)
        lo := nilai_hex(b2)
        w := mem::tulis_u8(dst, i, hi * 16 + lo)
        i = i + 1
    }
    balik i
}
f harap(kondisi: angka, nama: teks) hasil angka {
    kalau (kondisi == 1) {
        arus::baris(nama)
        balik 0
    }
    arus::baris("GAGAL")
    arus::baris(nama)
    balik 1
}
// Jalankan satu kasus autentikasi lewat gerbang sesi penuh.
f kasus(sesi: angka, params: angka, arena: angka, harap_sukses: angka, nama: teks) hasil angka {
    r0 := tls13_sesi_mulai(sesi)
    r1 := tls13_sesi_tandai_finished_server(sesi)
    r2 := tls13_sesi_autentikasi_server_x509(sesi, params, arena, 262144)
    boleh := tls13_sesi_boleh_data_aplikasi(sesi)
    kond := 0
    kalau (harap_sukses == 1) {
        kalau (r0 == 0 dan r1 == 0 dan r2 == 0 dan boleh == 1) {
            kond = 1
        }
    } kalau tidak {
        kalau (r2 == 0 - 1 dan boleh == 0) {
            kond = 1
        }
    }
    balik harap(kond, nama)
}
'''

def hex_lines(name, data):
    lines = []
    hx = data.hex()
    pos = 0
    for i in range(0, len(hx), 512):
        chunk = hx[i:i + 512]
        lines.append(f'    hx{name}x{i // 512} := isi_hex({name} + {pos}, "{chunk}")')
        pos += len(chunk) // 2
    return lines

def imports_vu():
    lines = ["masukan <arus>", "masukan <teks>", "masukan <mem>",
             "masukan <bit>", "masukan <kripto>", "masukan <sistem>"]
    for rel in IMPORTS:
        lines.append(f'masukan "../../{rel}"')
    return lines

def gen_unit_program(cases):
    arrays = {}
    for idx, (nama, cert_msg, cv_msg, anchors, host, now, ok) in enumerate(cases):
        arrays[f"c{idx}cert"] = cert_msg
        arrays[f"c{idx}cv"] = cv_msg
        for ai, a in enumerate(anchors):
            arrays[f"c{idx}a{ai}"] = a
        arrays[f"c{idx}host"] = host.encode()
    arrays["thash"] = TRANSCRIPT_HASH
    off = 0
    offs = {}
    for k, v in arrays.items():
        offs[k] = off
        off += len(v) + 64
    buf_size = off + 65536
    lines = imports_vu()
    lines.append(HEX_HELPER)
    lines.append("fu() hasil angka {")
    lines.append("    gagal := 0")
    lines.append("    kond := 0")
    lines.append("    arena := mem::alok(262144)")
    lines.append(f"    buf := mem::alok({buf_size})")
    lines.append("    sesi := buf + %d" % (off + 1024))
    lines.append("    params := buf + %d" % (off + 2048))
    lines.append("    tabel_anchor := buf + %d" % (off + 4096))
    for k, v in arrays.items():
        lines.append(f"    {k} := buf + {offs[k]}")
        lines += hex_lines(k, v)
    for idx, (nama, cert_msg, cv_msg, anchors, host, now, ok) in enumerate(cases):
        for ai, a in enumerate(anchors):
            lines.append(f"    wa{idx}x{ai} := mem::tulis_u64(tabel_anchor, {ai * 16}, c{idx}a{ai})")
            lines.append(f"    wb{idx}x{ai} := mem::tulis_u64(tabel_anchor, {ai * 16 + 8}, {len(a)})")
        lines.append(f"    wp{idx}x0 := mem::tulis_u64(params, 0, c{idx}cert)")
        lines.append(f"    wp{idx}x1 := mem::tulis_u64(params, 8, {len(cert_msg)})")
        lines.append(f"    wp{idx}x2 := mem::tulis_u64(params, 16, c{idx}cv)")
        lines.append(f"    wp{idx}x3 := mem::tulis_u64(params, 24, {len(cv_msg)})")
        lines.append(f"    wp{idx}x4 := mem::tulis_u64(params, 32, thash)")
        lines.append(f"    wp{idx}x5 := mem::tulis_u64(params, 40, c{idx}host)")
        lines.append(f"    wp{idx}x6 := mem::tulis_u64(params, 48, {len(host.encode())})")
        lines.append(f"    wp{idx}x7 := mem::tulis_u64(params, 56, tabel_anchor)")
        lines.append(f"    wp{idx}x8 := mem::tulis_u64(params, 64, {len(anchors)})")
        lines.append(f"    wp{idx}x9 := mem::tulis_u64(params, 72, {now})")
        lines.append(f'    gagal = gagal + kasus(sesi, params, arena, {1 if ok else 0}, "{nama}")')
    lines.append(f"    f1 := mem::bebas(buf, {buf_size})")
    lines.append("    f2 := mem::bebas(arena, 262144)")
    lines.append('    kalau (gagal == 0) {')
    lines.append('        arus::baris("X509_AUTENTIKASI_OK")')
    lines.append("        balik 0")
    lines.append("    }")
    lines.append("    balik 1")
    lines.append("}")
    return "\n".join(lines) + "\n"


KLIEN_TEMPLATE = '// Klien TLS 1.3 uji interoperabilitas (dihasilkan harness uji).\n// Menghubungi server TLS asli lokal, memverifikasi Finished +\n// autentikasi X.509 ke anchor eksplisit, lalu hanya bila gerbang\n// terbuka mengirim data aplikasi dan memeriksa balasan.\nf baca_tepat(fd: angka, dst: angka, n: angka, kode_ars: angka) hasil angka {\n    nr := 0\n    kalau (kode_ars == 1) {\n        nr = 63\n    }\n    pos := 0\n    selama (pos < n) {\n        tujuan := dst + pos\n        r := sys::panggil3(nr, fd, tujuan, n - pos)\n        kalau (r <= 0) {\n            balik 0 - 1\n        }\n        pos = pos + r\n    }\n    balik 0\n}\nf tulis_semua(fd: angka, src: angka, n: angka, kode_ars: angka) hasil angka {\n    nr := 1\n    kalau (kode_ars == 1) {\n        nr = 64\n    }\n    pos := 0\n    selama (pos < n) {\n        sumber := src + pos\n        r := sys::panggil3(nr, fd, sumber, n - pos)\n        kalau (r <= 0) {\n            balik 0 - 1\n        }\n        pos = pos + r\n    }\n    balik 0\n}\n// Baca satu rekaman TLS ke dst; balik total panjang atau -1.\nf baca_rekaman(fd: angka, dst: angka, kode_ars: angka) hasil angka {\n    r := baca_tepat(fd, dst, 5, kode_ars)\n    kalau (r < 0) {\n        balik 0 - 1\n    }\n    isi_len := tls13_baca_be16(dst, 3)\n    kalau (isi_len < 1 atau isi_len > 18432) {\n        balik 0 - 1\n    }\n    r2 := baca_tepat(fd, dst + 5, isi_len, kode_ars)\n    kalau (r2 < 0) {\n        balik 0 - 1\n    }\n    balik 5 + isi_len\n}\nfu() hasil angka {\n    kode_ars := __KODE_ARS__\n    arena := mem::alok(262144)\n    buf := mem::alok(524288)\n    host := buf\n    anchor := buf + 128\n    tabel_anchor := buf + 16640\n    params := buf + 16704\n    sesi := buf + 16832\n    sk_c := buf + 17152\n    pk_c := buf + 17216\n    acak_c := buf + 17280\n    ch := buf + 17408\n    sh := buf + 18432\n    pub_srv := buf + 19456\n    cipher_out := buf + 19520\n    dh := buf + 19584\n    early := buf + 19648\n    th := buf + 19712\n    hs_str := buf + 19776\n    ap_str := buf + 20032\n    transkrip := buf + 20480\n    rekaman := buf + 86016\n    isi_rekaman := buf + 104448\n    aliran := buf + 122880\n    fin := buf + 188416\n    isi_app := buf + 188672\n    hasil_app := buf + 189184\n    rekaman_out := buf + 189696\n    hash_cert := buf + 208128\n    hash_fin := buf + 208192\n    hash_cv := buf + 208256\n    sockaddr := buf + 208320\n    st_kirim_hs := buf + 208448\n    st_terima_hs := buf + 208512\n    st_kirim_ap := buf + 208576\n    st_terima_ap := buf + 208640\n    tipe_out := buf + 208704\n    hxhost := isi_hex(host, "__HOST_HEX__")\n__ANCHOR_LINES__\n    // soket TCP ke 127.0.0.1:__PORT__\n    nr_socket := 41\n    nr_connect := 42\n    nr_close := 3\n    kalau (kode_ars == 1) {\n        nr_socket = 198\n        nr_connect = 203\n        nr_close = 57\n    }\n    fd := sys::panggil3(nr_socket, 2, 1, 0)\n    kalau (fd < 0) {\n        arus::baris("GAGAL soket")\n        balik 1\n    }\n    zi := 0\n    selama (zi < 16) {\n        wz := mem::tulis_u8(sockaddr, zi, 0)\n        zi = zi + 1\n    }\n    wa0 := mem::tulis_u8(sockaddr, 0, 2)\n    wa1 := mem::tulis_u8(sockaddr, 2, __PORT_HI__)\n    wa2 := mem::tulis_u8(sockaddr, 3, __PORT_LO__)\n    wa3 := mem::tulis_u8(sockaddr, 4, 127)\n    wa4 := mem::tulis_u8(sockaddr, 7, 1)\n    rc_conn := sys::panggil3(nr_connect, fd, sockaddr, 16)\n    kalau (rc_conn < 0) {\n        arus::baris("GAGAL sambung")\n        balik 1\n    }\n    ch_len := tls13_bangun_client_hello_aman(host, __HOST_LEN__, sk_c, pk_c, acak_c, ch, arena)\n    kalau (ch_len < 0) {\n        arus::baris("GAGAL clienthello")\n        balik 1\n    }\n    r_tr0 := tls13_transkrip_mulai(transkrip, 65536)\n    r_tr1 := tls13_transkrip_tambah_rekaman(transkrip, ch, ch_len)\n    r_kirim := tulis_semua(fd, ch, ch_len, kode_ars)\n    sh_len := baca_rekaman(fd, sh, kode_ars)\n    kalau (sh_len < 0) {\n        arus::baris("GAGAL baca serverhello")\n        balik 1\n    }\n    r_urai := tls13_urai_server_hello(sh, sh_len, pub_srv, cipher_out)\n    kalau (r_urai < 0) {\n        arus::baris("GAGAL urai serverhello")\n        balik 1\n    }\n    r_tr2 := tls13_transkrip_tambah_rekaman(transkrip, sh, sh_len)\n    r_trh := tls13_transkrip_hash(transkrip, th, arena)\n    r_dh := x25519_skalar(dh, sk_c, pub_srv, arena)\n    z_sk := tls13_nolkan_buf(sk_c, 32)\n    r_early := tls13_rahasia_awal(0, 0, early, arena)\n    r_hs := tls13_sesi_kunci_jabat_tangan(early, dh, th, hs_str, arena)\n    z_dh := tls13_nolkan_buf(dh, 32)\n    kalau (r_dh < 0 atau r_hs < 0) {\n        arus::baris("GAGAL kunci jabat tangan")\n        balik 1\n    }\n    s_kunci := hs_str + 140\n    s_iv := hs_str + 172\n    c_kunci := hs_str + 96\n    c_iv := hs_str + 128\n    s_hs := hs_str + 64\n    c_hs := hs_str + 32\n    r_st := tls_rekaman_state_mulai(st_terima_hs, s_kunci, s_iv)\n    // Terima flight server: EE, Certificate, CertificateVerify,\n    // Finished (boleh terfragmentasi/tergabung antar rekaman).\n    aliran_len := 0\n    parse_pos := 0\n    tahap_pesan := 0\n    cert_ptr := 0\n    cert_len := 0\n    cv_ptr := 0\n    cv_len := 0\n    selesai_flight := 0\n    putaran := 0\n    selama (selesai_flight == 0 dan putaran < 32) {\n        putaran = putaran + 1\n        total := baca_rekaman(fd, rekaman, kode_ars)\n        kalau (total < 0) {\n            arus::baris("GAGAL baca flight")\n            balik 1\n        }\n        tipe_rek := mem::baca_u8(rekaman, 0)\n        kalau (tipe_rek == 20) {\n            // ChangeCipherSpec kompatibilitas: tepat 1 byte 0x01\n            kalau (total != 6) {\n                arus::baris("GAGAL ccs")\n                balik 1\n            }\n            ccs_b := mem::baca_u8(rekaman, 5)\n            kalau (ccs_b != 1) {\n                arus::baris("GAGAL ccs isi")\n                balik 1\n            }\n        } kalau tidak {\n            kalau (tipe_rek != 23) {\n                arus::baris("GAGAL tipe rekaman flight")\n                balik 1\n            }\n            buka_len := tls_rekaman_state_buka(st_terima_hs, rekaman, total, 22, isi_rekaman, arena, 262144)\n            kalau (buka_len < 0) {\n                arus::baris("GAGAL buka flight")\n                balik 1\n            }\n            ci := 0\n            selama (ci < buka_len) {\n                bb := mem::baca_u8(isi_rekaman, ci)\n                wb := mem::tulis_u8(aliran, aliran_len + ci, bb)\n                ci = ci + 1\n            }\n            aliran_len = aliran_len + buka_len\n            // urai pesan handshake lengkap yang tersedia\n            lagi := 1\n            selama (lagi == 1) {\n                sisa := aliran_len - parse_pos\n                kalau (sisa < 4) {\n                    lagi = 0\n                } kalau tidak {\n                    pesan_ptr := aliran + parse_pos\n                    isi_pesan_len := tls13_baca_be24(pesan_ptr, 1)\n                    pesan_total := 4 + isi_pesan_len\n                    kalau (pesan_total > sisa) {\n                        lagi = 0\n                    } kalau tidak {\n                        tipe_pesan := mem::baca_u8(pesan_ptr, 0)\n                        kalau (tahap_pesan == 0) {\n                            kalau (tipe_pesan != 8) {\n                                arus::baris("GAGAL urutan ee")\n                                balik 1\n                            }\n                            r_ee := tls13_urai_encrypted_extensions(pesan_ptr, pesan_total)\n                            kalau (r_ee < 0) {\n                                arus::baris("GAGAL ee")\n                                balik 1\n                            }\n                            r_tp := tls13_transkrip_tambah_pesan(transkrip, pesan_ptr, pesan_total)\n                            tahap_pesan = 1\n                        } kalau tidak {\n                            kalau (tahap_pesan == 1) {\n                                kalau (tipe_pesan != 11) {\n                                    arus::baris("GAGAL urutan cert")\n                                    balik 1\n                                }\n                                cert_ptr = pesan_ptr\n                                cert_len = pesan_total\n                                r_tp2 := tls13_transkrip_tambah_pesan(transkrip, pesan_ptr, pesan_total)\n                                r_hc := tls13_transkrip_hash(transkrip, hash_cert, arena)\n                                tahap_pesan = 2\n                            } kalau tidak {\n                                kalau (tahap_pesan == 2) {\n                                    kalau (tipe_pesan != 15) {\n                                        arus::baris("GAGAL urutan cv")\n                                        balik 1\n                                    }\n                                    cv_ptr = pesan_ptr\n                                    cv_len = pesan_total\n                                    r_tp3 := tls13_transkrip_tambah_pesan(transkrip, pesan_ptr, pesan_total)\n                                    r_hcv := tls13_transkrip_hash(transkrip, hash_cv, arena)\n                                    tahap_pesan = 3\n                                } kalau tidak {\n                                    kalau (tipe_pesan != 20) {\n                                        arus::baris("GAGAL urutan finished")\n                                        balik 1\n                                    }\n                                    r_fin_v := tls13_verifikasi_finished(s_hs, hash_cv, pesan_ptr, pesan_total, arena)\n                                    kalau (r_fin_v < 0) {\n                                        arus::baris("GAGAL finished server")\n                                        balik 1\n                                    }\n                                    r_tp4 := tls13_transkrip_tambah_pesan(transkrip, pesan_ptr, pesan_total)\n                                    r_hf := tls13_transkrip_hash(transkrip, hash_fin, arena)\n                                    tahap_pesan = 4\n                                    selesai_flight = 1\n                                }\n                            }\n                        }\n                        parse_pos = parse_pos + pesan_total\n                    }\n                }\n            }\n        }\n    }\n    kalau (selesai_flight == 0) {\n        arus::baris("GAGAL flight tak lengkap")\n        balik 1\n    }\n    // Autentikasi X.509 ke anchor eksplisit.\n    wt0 := mem::tulis_u64(tabel_anchor, 0, anchor)\n    wt1 := mem::tulis_u64(tabel_anchor, 8, __ANCHOR_LEN__)\n    wp0 := mem::tulis_u64(params, 0, cert_ptr)\n    wp1 := mem::tulis_u64(params, 8, cert_len)\n    wp2 := mem::tulis_u64(params, 16, cv_ptr)\n    wp3 := mem::tulis_u64(params, 24, cv_len)\n    wp4 := mem::tulis_u64(params, 32, hash_cert)\n    wp5 := mem::tulis_u64(params, 40, host)\n    wp6 := mem::tulis_u64(params, 48, __HOST_LEN__)\n    wp7 := mem::tulis_u64(params, 56, tabel_anchor)\n    wp8 := mem::tulis_u64(params, 64, 1)\n    wp9 := mem::tulis_u64(params, 72, __NOW__)\n    r_sesi := tls13_sesi_mulai(sesi)\n    r_tandai := tls13_sesi_tandai_finished_server(sesi)\n    r_auth := tls13_sesi_autentikasi_server_x509(sesi, params, arena, 262144)\n    boleh := tls13_sesi_boleh_data_aplikasi(sesi)\n    kalau (__HARAP_SUKSES__ == 0) {\n        kalau (r_auth == 0 - 1 dan boleh == 0) {\n            arus::baris("__MARKER__")\n            rc_tutup := sys::panggil1(nr_close, fd)\n            balik 0\n        }\n        arus::baris("GAGAL autentikasi seharusnya ditolak")\n        balik 1\n    }\n    kalau (r_auth != 0 atau boleh != 1) {\n        arus::baris("GAGAL autentikasi x509")\n        arus::baris(r_auth)\n        balik 1\n    }\n    // Kunci aplikasi + Finished klien.\n    hs_secret := hs_str\n    r_ap := tls13_sesi_kunci_aplikasi(hs_secret, hash_fin, ap_str, arena)\n    kalau (r_ap < 0) {\n        arus::baris("GAGAL kunci aplikasi")\n        balik 1\n    }\n    r_fin_b := tls13_bangun_finished_dari_rahasia(c_hs, hash_fin, fin, arena)\n    r_stk := tls_rekaman_state_mulai(st_kirim_hs, c_kunci, c_iv)\n    total_fin := tls_rekaman_state_bungkus(st_kirim_hs, fin, 36, 22, rekaman_out, arena, 262144)\n    r_kirim_fin := tulis_semua(fd, rekaman_out, total_fin, kode_ars)\n    // Data aplikasi lewat gerbang sesi.\n    ap_c_kunci := ap_str + 96\n    ap_c_iv := ap_str + 128\n    ap_s_kunci := ap_str + 140\n    ap_s_iv := ap_str + 172\n    r_sta1 := tls_rekaman_state_mulai(st_kirim_ap, ap_c_kunci, ap_c_iv)\n    r_sta2 := tls_rekaman_state_mulai(st_terima_ap, ap_s_kunci, ap_s_iv)\n    hxisi := isi_hex(isi_app, "48414c4f2d5655450a")\n    total_app := tls13_bungkus_data_aplikasi(sesi, st_kirim_ap, isi_app, 9, rekaman_out, arena, 262144)\n    kalau (total_app < 0) {\n        arus::baris("GAGAL bungkus data aplikasi")\n        balik 1\n    }\n    r_kirim_app := tulis_semua(fd, rekaman_out, total_app, kode_ars)\n    // Terima balasan; lewati handshake pasca (NewSessionTicket),\n    // alert adalah fatal.\n    dapat := 0\n    putaran2 := 0\n    selama (dapat == 0 dan putaran2 < 16) {\n        putaran2 = putaran2 + 1\n        total2 := baca_rekaman(fd, rekaman, kode_ars)\n        kalau (total2 < 0) {\n            arus::baris("GAGAL baca balasan")\n            balik 1\n        }\n        buka2 := tls13_buka_rekaman_terautentikasi(sesi, st_terima_ap, rekaman, total2, hasil_app, arena, 262144, tipe_out)\n        kalau (buka2 < 0) {\n            arus::baris("GAGAL buka balasan")\n            balik 1\n        }\n        tipe_dalam := mem::baca_u64(tipe_out, 0)\n        kalau (tipe_dalam == 21) {\n            arus::baris("GAGAL alert server")\n            balik 1\n        }\n        kalau (tipe_dalam == 23) {\n            dapat = buka2\n        }\n    }\n    // balasan wajib "OK:HALO-VUE\\n" (12 byte)\n    hxharap := isi_hex(isi_app, "4f4b3a48414c4f2d5655450a")\n    cocok := 1\n    kalau (dapat != 12) {\n        cocok = 0\n    }\n    ci2 := 0\n    selama (ci2 < 12) {\n        ba := mem::baca_u8(hasil_app, ci2)\n        bb2 := mem::baca_u8(isi_app, ci2)\n        kalau (ba != bb2) {\n            cocok = 0\n        }\n        ci2 = ci2 + 1\n    }\n    kalau (cocok == 0) {\n        arus::baris("GAGAL isi balasan")\n        arus::baris(dapat)\n        balik 1\n    }\n    arus::baris("__MARKER__")\n    rc_tutup2 := sys::panggil1(nr_close, fd)\n    z_sesi := tls13_sesi_tutup(sesi)\n    f1 := mem::bebas(buf, 524288)\n    f2 := mem::bebas(arena, 262144)\n    balik 0\n}\n'
# ---------- interoperabilitas server TLS asli ----------
def pem(label, der):
    b64 = base64.b64encode(der).decode()
    lines = [b64[i:i + 64] for i in range(0, len(b64), 64)]
    return f"-----BEGIN {label}-----\n" + "\n".join(lines) + f"\n-----END {label}-----\n"

def gen_client_program(anchor_der, port, host, harap_sukses, marker):
    kode_ars = 1 if platform.machine() in ("aarch64", "arm64") else 0
    anchor_lines = "\n".join(hex_lines("anchor", anchor_der))
    body = KLIEN_TEMPLATE
    body = body.replace("__KODE_ARS__", str(kode_ars))
    body = body.replace("__HOST_HEX__", host.encode().hex())
    body = body.replace("__HOST_LEN__", str(len(host.encode())))
    body = body.replace("__ANCHOR_LINES__", anchor_lines)
    body = body.replace("__ANCHOR_LEN__", str(len(anchor_der)))
    body = body.replace("__PORT__", str(port))
    body = body.replace("__PORT_HI__", str(port >> 8))
    body = body.replace("__PORT_LO__", str(port & 0xff))
    body = body.replace("__NOW__", str(int(time.time())))
    body = body.replace("__HARAP_SUKSES__", "1" if harap_sukses else "0")
    body = body.replace("__MARKER__", marker)
    lines = imports_vu()
    lines.append(HEX_HELPER)
    lines.append(body)
    return "\n".join(lines) + "\n"

def run_interop_case(nama, chain_pem, key_pem, anchor_der, host,
                     harap_sukses, marker, compile_and_run):
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_3
    ctx.maximum_version = ssl.TLSVersion.TLSv1_3
    tmp = ROOT / "sementara"
    cert_file = tmp / "interop_cert.pem"
    key_file = tmp / "interop_key.pem"
    cert_file.write_text(chain_pem)
    key_file.write_text(key_pem)
    ctx.load_cert_chain(str(cert_file), str(key_file))
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("127.0.0.1", 0))
    srv.listen(1)
    srv.settimeout(30)
    port = srv.getsockname()[1]
    hasil = {}

    def serve():
        try:
            conn, _ = srv.accept()
            conn.settimeout(30)
            with ctx.wrap_socket(conn, server_side=True) as tls:
                hasil["versi"] = tls.version()
                hasil["cipher"] = tls.cipher()
                data = tls.recv(1024)
                hasil["data"] = data
                if data:
                    tls.sendall(b"OK:" + data)
        except Exception as e:  # penolakan klien memang diharapkan di kasus negatif
            hasil["galat"] = repr(e)
        finally:
            srv.close()

    t = threading.Thread(target=serve, daemon=True)
    t.start()
    program = gen_client_program(anchor_der, port, host, harap_sukses, marker)
    rc = compile_and_run(program, marker, nama)
    t.join(timeout=35)
    cert_file.unlink(missing_ok=True)
    key_file.unlink(missing_ok=True)
    print(f"interop {nama}: server={hasil}")
    if rc != 0:
        return rc
    if harap_sukses:
        if hasil.get("data") != b"HALO-VUE\n":
            print(f"GAGAL interop {nama}: server tidak menerima data aplikasi",
                  file=sys.stderr)
            return 1
        if hasil.get("versi") != "TLSv1.3":
            print(f"GAGAL interop {nama}: versi {hasil.get('versi')}",
                  file=sys.stderr)
            return 1
    else:
        if hasil.get("data"):
            print(f"GAGAL interop {nama}: data aplikasi bocor sebelum autentikasi",
                  file=sys.stderr)
            return 1
    print(f"OK interop {nama}")
    return 0


def openssl_pki(nama, jenis):
    """Buat CA + leaf dengan openssl CLI; balik (chain_pem, key_pem, anchor_der)."""
    tmp = ROOT / "sementara"
    ca_key = tmp / f"ossl_{nama}_ca_key.pem"
    ca_crt = tmp / f"ossl_{nama}_ca.pem"
    leaf_key = tmp / f"ossl_{nama}_leaf_key.pem"
    leaf_csr = tmp / f"ossl_{nama}_leaf.csr"
    leaf_crt = tmp / f"ossl_{nama}_leaf.pem"
    ca_der = tmp / f"ossl_{nama}_ca.der"
    def jalankan(cmd):
        proc = subprocess.run(cmd, cwd=ROOT, text=True,
                              capture_output=True, timeout=120)
        if proc.returncode != 0:
            raise RuntimeError(f"openssl {' '.join(cmd)}: {proc.stderr}")
    if jenis == "rsa":
        ca_newkey = ["rsa:2048"]
        leaf_newkey = ["rsa:2048"]
    elif jenis == "ec":
        ca_newkey = ["ec", "-pkeyopt", "ec_paramgen_curve:P-256"]
        leaf_newkey = ["ec", "-pkeyopt", "ec_paramgen_curve:P-256"]
    else:
        jalankan(["openssl", "genpkey", "-algorithm", "ED25519",
                  "-out", str(ca_key)])
        jalankan(["openssl", "genpkey", "-algorithm", "ED25519",
                  "-out", str(leaf_key)])
        ca_newkey = None
        leaf_newkey = None
    ca_ext = ["-addext", "basicConstraints=critical,CA:TRUE",
              "-addext", "keyUsage=critical,keyCertSign,cRLSign"]
    if ca_newkey:
        jalankan(["openssl", "req", "-x509", "-newkey"] + ca_newkey +
                 ["-nodes", "-keyout", str(ca_key), "-out", str(ca_crt),
                  "-days", "3650", "-subj", f"/CN=OpenSSL Uji CA {nama}"] +
                 ca_ext)
    else:
        jalankan(["openssl", "req", "-x509", "-new", "-key", str(ca_key),
                  "-out", str(ca_crt), "-days", "3650",
                  "-subj", f"/CN=OpenSSL Uji CA {nama}"] + ca_ext)
    if leaf_newkey:
        jalankan(["openssl", "req", "-newkey"] + leaf_newkey +
                 ["-nodes", "-keyout", str(leaf_key), "-out",
                  str(leaf_csr), "-subj", "/CN=localhost"])
    else:
        jalankan(["openssl", "req", "-new", "-key", str(leaf_key),
                  "-out", str(leaf_csr), "-subj", "/CN=localhost"])
    ext_file = tmp / f"ossl_{nama}_leaf_ext.cnf"
    ext_file.write_text(
        "basicConstraints=critical,CA:FALSE\n"
        "keyUsage=critical,digitalSignature\n"
        "extendedKeyUsage=serverAuth\n"
        "subjectAltName=DNS:localhost,IP:127.0.0.1\n")
    jalankan(["openssl", "x509", "-req", "-in", str(leaf_csr),
              "-CA", str(ca_crt), "-CAkey", str(ca_key),
              "-CAcreateserial", "-out", str(leaf_crt), "-days", "3650",
              "-extfile", str(ext_file)])
    ext_file.unlink(missing_ok=True)
    jalankan(["openssl", "x509", "-in", str(ca_crt), "-outform", "DER",
              "-out", str(ca_der)])
    chain_pem = leaf_crt.read_text() + ca_crt.read_text()
    key_pem = leaf_key.read_text()
    anchor_der = ca_der.read_bytes()
    for f in (ca_key, ca_crt, leaf_key, leaf_csr, leaf_crt, ca_der):
        f.unlink(missing_ok=True)
    return chain_pem, key_pem, anchor_der

# ---------- harness utama (Perify di mana-mana) ----------
def run(cmd):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    return subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True,
                          timeout=600)

def fail(stage, proc=None):
    print(f"GAGAL tahap {stage}", file=sys.stderr)
    if proc is not None:
        print(proc.stdout, file=sys.stderr)
        print(proc.stderr, file=sys.stderr)
        print(f"exit={proc.returncode}", file=sys.stderr)
    return 1

def arch_suffix():
    return "arm64" if platform.machine() in ("aarch64", "arm64") else "x86_64"

def resolve_text(text, base):
    """Resolver masukan "..." seperti Berries, dari teks program uji."""
    done, stack, out = set(), [], []

    def visit(path):
        rp = path.resolve()
        if ROOT not in rp.parents and rp != ROOT:
            raise SystemExit(f"jalur di luar root proyek: {path}")
        if rp in stack:
            raise SystemExit(f"ketergantungan melingkar: {rp}")
        if rp in done:
            return
        stack.append(rp)
        for line in rp.read_text().splitlines():
            m = re.match(r'\s*masukan\s+"([^"]+)"', line)
            if m:
                visit(rp.parent / m.group(1))
            else:
                out.append(line)
        stack.pop()
        done.add(rp)
        out.append("")

    for line in text.splitlines():
        m = re.match(r'\s*masukan\s+"([^"]+)"', line)
        if m:
            visit(base / m.group(1))
        else:
            out.append(line)
    text2 = "\n".join(out) + "\n"
    fns = re.findall(r"^\s*(?:f|fungsi)\s+([A-Za-z0-9_]+)\s*\(", text2, re.M)
    dups = sorted({f for f in fns if fns.count(f) > 1})
    if dups:
        raise SystemExit(f"nama fungsi ganda: {dups}")
    return text2

def static_invariants():
    x509 = (ROOT / "stdlib/jaringan/x509_verifikasi.vu").read_text()
    sesi = (ROOT / "stdlib/jaringan/sesi_tls13.vu").read_text()
    checks = {
        "gerbang x509 ada": "tls13_sesi_autentikasi_server_x509" in sesi,
        "api lama fail-closed": "API LAMA TANPA KEPERCAYAAN (fail-closed)" in sesi,
        "anchor eksplisit": "trust anchor eksplisit" in x509,
        "eku serverAuth": "serverAuth" in x509,
        "pathlen": "pathlen" in x509,
        "cv kriptografis": "CertificateVerify kriptografis" in x509,
        "tanpa bypass": "bypass" not in x509.lower().replace("tanpa bypass", ""),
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
    print("OK Perify native tiap berkas TLS/X.509")
    if not static_invariants():
        return 1

    tmp = ROOT / "sementara"
    tmp.mkdir(exist_ok=True)
    masukan = tmp / "v5_masukan.vu"
    keluaran = tmp / "v5_keluaran.elf"

    def compile_and_run(program, marker, nama):
        masukan.write_text(resolve_text(program, ROOT / "uji" / "tls"))
        proc = run([str(perify), "sementara/v5_masukan.vu"])
        if proc.returncode != 0:
            return fail(f"perify-v3 gabungan {nama}", proc)
        print(f"OK Perify native hasil gabungan {nama}")
        if keluaran.exists():
            keluaran.unlink()
        proc = run([str(compiler)])
        if proc.returncode != 0 or not keluaran.is_file():
            return fail(f"kompilasi {nama}", proc)
        keluaran.chmod(0o700)
        proc = subprocess.run(["./sementara/v5_keluaran.elf"], cwd=ROOT,
                              text=True, capture_output=True, timeout=300)
        print(proc.stdout)
        if proc.stderr:
            print(proc.stderr, file=sys.stderr)
        lines = proc.stdout.splitlines()
        if proc.returncode != 0 or marker not in lines or \
                any(ln == "GAGAL" or ln.startswith("GAGAL ") for ln in lines):
            return fail(f"eksekusi {nama}", proc)
        print(f"OK eksekusi {nama}")
        return 0

    p = build_pki()
    cases = build_cases(p)
    print(f"kasus vektor: {len(cases)} "
          f"({sum(1 for c in cases if c[6])} positif, "
          f"{sum(1 for c in cases if not c[6])} negatif)")
    try:
        rc = compile_and_run(gen_unit_program(cases),
                             "X509_AUTENTIKASI_OK", "vektor-x509")
        if rc != 0:
            return rc
        # Verifikasi silang rantai dasar dengan openssl bila tersedia.
        cert_file = tmp / "cek_leaf.pem"
        chain_file = tmp / "cek_chain.pem"
        cert_file.write_text(pem("CERTIFICATE", p["leaf_rsa"]))
        chain_file.write_text(pem("CERTIFICATE", p["inter"]) +
                              pem("CERTIFICATE", p["root"]))
        proc = subprocess.run(
            ["openssl", "verify", "-CAfile", str(chain_file),
             "-untrusted", str(chain_file), "-verify_hostname", "localhost",
             str(cert_file)],
            cwd=ROOT, text=True, capture_output=True, timeout=60)
        print("openssl verify:", proc.stdout.strip(), proc.stderr.strip())
        cert_file.unlink(missing_ok=True)
        chain_file.unlink(missing_ok=True)
        if proc.returncode != 0:
            return fail("openssl-verify-silang", proc)
        # Interoperabilitas server TLS 1.3 asli per jenis kunci leaf.
        interop = [
            ("rsa-pss", pem("CERTIFICATE", p["leaf_rsa"]) +
             pem("CERTIFICATE", p["inter"]),
             pem("PRIVATE KEY", rsa_pkcs8(RSA_LEAF)), p["root"],
             "localhost", True, "INTEROP_RSA_PSS_OK"),
            ("ecdsa-p256", pem("CERTIFICATE", p["leaf_ec"]) +
             pem("CERTIFICATE", p["ec_ca"]),
             pem("PRIVATE KEY", ec_pkcs8(EC_LEAF)), p["ec_ca"],
             "localhost", True, "INTEROP_ECDSA_OK"),
            ("ed25519", pem("CERTIFICATE", p["leaf_ed"]) +
             pem("CERTIFICATE", p["ed_ca"]),
             pem("PRIVATE KEY", ed_pkcs8(ED_LEAF)), p["ed_ca"],
             "localhost", True, "INTEROP_ED25519_OK"),
            ("anchor-salah", pem("CERTIFICATE", p["leaf_rsa"]) +
             pem("CERTIFICATE", p["inter"]),
             pem("PRIVATE KEY", rsa_pkcs8(RSA_LEAF)), p["untrusted_root"],
             "localhost", False, "INTEROP_ANCHOR_SALAH_DITOLAK"),
            ("host-salah", pem("CERTIFICATE", p["leaf_rsa"]) +
             pem("CERTIFICATE", p["inter"]),
             pem("PRIVATE KEY", rsa_pkcs8(RSA_LEAF)), p["root"],
             "jahat.contoh.id", False, "INTEROP_HOST_SALAH_DITOLAK"),
        ]
        for jenis in ("rsa", "ec", "ed"):
            chain_pem, key_pem, anchor_der = openssl_pki(jenis, jenis)
            interop.append((f"openssl-{jenis}", chain_pem, key_pem,
                            anchor_der, "localhost", True,
                            f"INTEROP_OPENSSL_{jenis.upper()}_OK"))
        for nama, chain_pem, key_pem, anchor, host, ok, marker in interop:
            rc = run_interop_case(nama, chain_pem, key_pem, anchor, host,
                                  ok, marker, compile_and_run)
            if rc != 0:
                return rc
    finally:
        masukan.unlink(missing_ok=True)
        keluaran.unlink(missing_ok=True)
    print("X509_UJI_LULUS")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
