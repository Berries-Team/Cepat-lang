#!/usr/bin/env python3
import os, sys, struct, time, random
from unicorn import *
from unicorn.arm64_const import *

def main():
    elf_path, cwd = sys.argv[1], sys.argv[2]
    argv = sys.argv[3:]
    data = open(elf_path,'rb').read()
    assert data[:4]==b'\x7fELF'
    entry = struct.unpack('<Q', data[24:32])[0]
    phoff = struct.unpack('<Q', data[32:40])[0]
    phentsize, phnum = struct.unpack('<HH', data[54:58])
    mu = Uc(UC_ARCH_ARM64, UC_MODE_LITTLE_ENDIAN)
    for i in range(phnum):
        off = phoff + i*phentsize
        p_type, p_flags = struct.unpack('<II', data[off:off+8])
        p_offset, p_vaddr, p_paddr, p_filesz, p_memsz = struct.unpack('<QQQQQ', data[off+8:off+48])
        if p_type != 1: continue
        base = p_vaddr & ~0xfff
        size = ((p_vaddr + p_memsz + 0xfff) & ~0xfff) - base
        mu.mem_map(base, size, UC_PROT_ALL)
        mu.mem_write(p_vaddr, data[p_offset:p_offset+p_filesz])
    STACK = 0x7f0000000000
    mu.mem_map(STACK, 0x1000000, UC_PROT_ALL)
    sp = STACK + 0x1000000 - 0x10000
    # argv strings
    ptrs = []
    cur = sp
    for a in argv:
        b = a.encode() + b'\0'
        cur -= len(b); cur &= ~7
        mu.mem_write(cur, b); ptrs.append(cur)
    sp = cur - 16*(len(ptrs)+2)
    sp &= ~15
    mu.mem_write(sp, struct.pack('<Q', len(ptrs)))
    for i,p in enumerate(ptrs):
        mu.mem_write(sp+8+i*8, struct.pack('<Q', p))
    mu.mem_write(sp+8+len(ptrs)*8, struct.pack('<Q', 0))
    mu.reg_write(UC_ARM64_REG_SP, sp)
    # Arena mmap setia: setiap mmap alamat berbeda & ter-nol-kan,
    # munmap dicatat dan isinya diracuni 0xAA untuk menangkap UAF.
    ARENA = 0x100000000
    arena_next = [ARENA]
    arena_mapped_end = [ARENA]
    mappings = {}
    free_blocks = {}  # panjang bulat -> daftar alamat bebas (seperti kernel)
    syscall_count = {222: 0, 215: 0}
    def arena_ensure(end):
        if end > arena_mapped_end[0]:
            new_end = (end + 0xfffffff) & ~0xfffffff
            mu.mem_map(arena_mapped_end[0], new_end - arena_mapped_end[0], UC_PROT_ALL)
            arena_mapped_end[0] = new_end
    out = bytearray(); err = bytearray(); exitcode = [0]
    fds = {}
    def cstr(addr, maxlen=8192):
        outb = bytearray()
        while len(outb) < maxlen:
            chunk = bytes(mu.mem_read(addr+len(outb), 256))
            end = chunk.find(b'\0')
            if end >= 0:
                outb.extend(chunk[:end]); break
            outb.extend(chunk)
        return bytes(outb)
    def resolve(path):
        p = path.decode('utf-8','surrogateescape')
        if p.startswith('/proc/self/cmdline'):
            return None
        if os.path.isabs(p): return p
        return os.path.join(cwd, p)
    def hook(mu_, intno, _):
        nr = mu_.reg_read(UC_ARM64_REG_X8)
        a = [mu_.reg_read(r) for r in range(UC_ARM64_REG_X0, UC_ARM64_REG_X0+6)]
        def s64(v): return v-2**64 if v>=2**63 else v
        ret = -38
        try:
            if nr == 93 or nr == 94:  # exit
                exitcode[0] = s64(a[0]) & 0xff
                mu_.emu_stop(); return
            elif nr == 64:  # write
                buf = bytes(mu_.mem_read(a[1], a[2]))
                if a[0] == 1: out.extend(buf)
                elif a[0] == 2: err.extend(buf)
                elif a[0] in fds: os.write(fds[a[0]], buf)
                ret = a[2]
            elif nr == 63:  # read
                if a[0] == 0: chunk = b''
                elif a[0] in fds: chunk = os.read(fds[a[0]], a[2])
                else: chunk = b''
                if chunk: mu_.mem_write(a[1], chunk)
                ret = len(chunk)
            elif nr == 56:  # openat
                path = cstr(a[1])
                if path.startswith(b'/proc/self/cmdline'):
                    fd = 100+len(fds)
                    tmp = os.path.join(cwd, '.arm_cmdline')
                    open(tmp,'wb').write(b'\0'.join(x.encode() for x in argv)+b'\0')
                    fds[fd] = os.open(tmp, os.O_RDONLY); ret = fd
                elif path.startswith(b'/proc/self/environ'):
                    fd = 100+len(fds)
                    tmp = os.path.join(cwd, '.arm_environ')
                    home = os.environ.get('ARM_HOME', cwd)
                    open(tmp,'wb').write(b'HOME='+home.encode()+b'\0')
                    fds[fd] = os.open(tmp, os.O_RDONLY); ret = fd
                else:
                    rp = resolve(path)
                    flags = a[2]
                    # linux aarch64 flags same as x86 mostly
                    try:
                        fd_os = os.open(rp, flags, a[3] if len(a)>3 else 0o644)
                        fd = 100+len(fds); fds[fd]=fd_os; ret = fd
                    except OSError as e:
                        ret = -e.errno
            elif nr == 57:  # close
                if a[0] in fds:
                    os.close(fds.pop(a[0])); ret = 0
                else: ret = 0
            elif nr == 62:  # lseek
                if a[0] in fds: ret = os.lseek(fds[a[0]], s64(a[1]), a[2])
                else: ret = -9
            elif nr == 222:  # mmap
                syscall_count[222] += 1
                length = a[1]
                if length == 0 or length >= 2**63:
                    ret = -22
                else:
                    # Petakan jendela terbatas untuk mmap raksasa (heap 4GiB);
                    # bump pemakai nyata jauh di bawah jendela ini.
                    rounded = (length + 0xfff) & ~0xfff
                    if free_blocks.get(rounded):
                        addr = free_blocks[rounded].pop()
                        mu_.mem_write(addr, bytes(min(rounded, 0x100000)))
                    else:
                        window = min(length, 0x40000000)
                        addr = (arena_next[0] + 0xfff) & ~0xfff
                        arena_ensure(addr + window)
                        arena_next[0] = addr + rounded
                        if arena_next[0] > arena_mapped_end[0]:
                            arena_next[0] = arena_mapped_end[0]
                    mappings[addr] = length
                    ret = addr
            elif nr == 215:  # munmap
                syscall_count[215] += 1
                if a[0] == 0 and a[1] > 0:
                    ret = 0  # munmap NULL sah di Linux
                elif a[0] in mappings and a[1] > 0:
                    del mappings[a[0]]
                    rounded = (a[1] + 0xfff) & ~0xfff
                    free_blocks.setdefault(rounded, []).append(a[0])
                    try:
                        mu_.mem_write(a[0], b'\xaa' * 64)
                    except Exception:
                        pass
                    ret = 0
                else:
                    ret = -22
            elif nr == 226:  # mprotect
                ret = 0
            elif nr == 278:  # getrandom
                chunk = os.urandom(a[1]); mu_.mem_write(a[0], chunk); ret = a[1]
            elif nr == 113:  # clock_gettime
                ns = time.time_ns()
                mu_.mem_write(a[1], struct.pack('<qq', ns//10**9, ns%10**9)); ret = 0
            elif nr == 101:  # nanosleep
                ret = 0
            elif nr == 172:  # getpid
                ret = 4242
            elif nr == 80:  # fstat
                if a[0] in fds:
                    st = os.fstat(fds[a[0]])
                    buf = bytearray(128)
                    struct.pack_into('<q', buf, 48, st.st_size)
                    struct.pack_into('<I', buf, 16, st.st_mode)
                    mu_.mem_write(a[1], bytes(buf)); ret = 0
                else: ret = -9
            elif nr == 79:  # newfstatat
                path = cstr(a[1]); rp = resolve(path)
                try:
                    st = os.stat(rp)
                    buf = bytearray(128)
                    struct.pack_into('<q', buf, 48, st.st_size)
                    struct.pack_into('<I', buf, 16, st.st_mode)
                    mu_.mem_write(a[2], bytes(buf)); ret = 0
                except OSError as e: ret = -e.errno
            elif nr == 48:  # faccessat
                path = cstr(a[1]); rp = resolve(path)
                ret = 0 if os.path.exists(rp) else -2
            elif nr == 34:  # mkdirat
                path = cstr(a[1]); rp = resolve(path)
                try: os.mkdir(rp, a[2] or 0o755); ret = 0
                except OSError as e: ret = -e.errno if e.errno!=17 else -17
            elif nr == 35:  # unlinkat
                path = cstr(a[1]); rp = resolve(path)
                try:
                    if a[2] & 0x200: os.rmdir(rp)
                    else: os.unlink(rp)
                    ret = 0
                except OSError as e: ret = -e.errno
            elif nr == 17:  # getcwd
                b = cwd.encode()+b'\0'; mu_.mem_write(a[0], b); ret = a[0]
            elif nr == 49:  # chdir
                ret = 0
            elif nr in (221, 220, 260, 129, 130, 261, 29, 25, 96, 167, 134, 135, 214, 233):
                # execve/clone/wait4/kill/sigaction/sigprocmask/prlimit/ioctl/fcntl/set_tid_address/rt_sigaction...
                ret = 0 if nr != 260 else -10
            else:
                err.extend(f'[armrun] syscall {nr} tak dikenal\n'.encode())
                ret = -38
        except Exception as e:
            err.extend(f'[armrun] syscall {nr} error {e}\n'.encode())
            ret = -5
        mu_.reg_write(UC_ARM64_REG_X0, ret & (2**64-1))
    mu.hook_add(UC_HOOK_INTR, hook)
    try:
        mu.emu_start(entry, 0, count=20000000000)
    except UcError as e:
        pc = mu.reg_read(UC_ARM64_REG_PC)
        regs=[mu.reg_read(r) for r in range(UC_ARM64_REG_X0,UC_ARM64_REG_X28+1)]
        err.extend(f'[armrun] UcError {e} pc={pc:#x} regs={[hex(r) for r in regs]}\n'.encode())
        exitcode[0] = 139
    if os.environ.get('ARM_STATS'):
        err.extend(f'[armrun] mmap={syscall_count[222]} munmap={syscall_count[215]} mappings_sisa={len(mappings)}\n'.encode())
    sys.stdout.buffer.write(out)
    sys.stderr.buffer.write(err)
    sys.exit(exitcode[0])

if __name__ == '__main__':
    main()
