<div align="center">

<img src="cepat-logo.png" alt="Cepat" width="520">

### A fast, fully Indonesian systems language — written in itself.

**Web · Games · Apps · Servers · Systems**

[![Release](https://img.shields.io/badge/release-3.3.0-7C3AED?style=flat-square&labelColor=111827)](https://github.com/Berries-Team/Cepat-lang/releases)
[![License](https://img.shields.io/badge/license-Apache--2.0-7C3AED?style=flat-square&labelColor=111827)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-ARM64%20%7C%20x86__64-7C3AED?style=flat-square&labelColor=111827)](#verified-platform-status)
[![Language](https://img.shields.io/badge/language-Indonesian-7C3AED?style=flat-square&labelColor=111827)](#what-is-cepat)

[![Perify](https://img.shields.io/badge/Perify-active-7C3AED?style=flat-square&labelColor=111827)](#security-model-honestly)
[![GC](https://img.shields.io/badge/GC-none-7C3AED?style=flat-square&labelColor=111827)](#what-is-cepat)
[![LLVM](https://img.shields.io/badge/LLVM-none-7C3AED?style=flat-square&labelColor=111827)](#what-is-cepat)
[![Seed](https://img.shields.io/badge/seed-none-7C3AED?style=flat-square&labelColor=111827)](#what-is-cepat)

[Learn](docs/LEARN.md) · [Documentation](docs/DOCS.md) · [Examples](contoh/) · [Security](SECURITY.md) · [AI guide](llms.txt) · [Robots](robots.txt)

</div>

---

## What is Cepat?

Cepat is a general-purpose programming language from Indonesia for high-level,
mid-level, and low-level work in one language. Its source files use the `.vu`
extension, its project file is `berries.vue`, its project manager is
**Berries** (`br`), and its security checker is **Perify**.

The core toolchain is written in Cepat itself (`.vu`), with Indonesian syntax,
diagnostics, CLI, documentation, and examples. The only shell exception is
`install.sh`, the installer. There is no seed compiler and no LLVM backend:
Cepat compiles directly to native binaries.

Cepat is a **fully trusted systems language, like C**. It is not a sandbox for
running untrusted third-party code. Perify guards the official Berries flow
fail-closed, while trusted programs keep deliberate low-level access such as
`mem::` and `sys::`.

## Why Cepat?

| Area | What it means |
|---|---|
| **One language, every level** | Web (`situs`), games (Cherry Engine), apps, servers, and systems without a companion language. |
| **Perify everywhere** | The security checker runs through build, test, package, cache, signing, and dispatch paths in Berries, fail-closed. |
| **Speed is measured, not promised** | Every performance claim below names its workload, scope, and limit. |
| **Berries projects** | `berries.vue` declares the project; Berries is not limited to one project kind. |
| **Berry Cair UI** | The default liquid-glass style UI direction, rendered natively. |
| **Fully Indonesian** | Syntax you read like your own language: `masukan`, `kalau`, `tidak kalau`, `lain`, `selama`, `balik`. |

## Hello, Cepat

```vue
masukan <arus>

fu() hasil angka {
    arus::baris("helo")
    balik 0
}
```

`masukan <arus>` imports the stream module, `fu()` is the entry point,
`hasil angka` declares the numeric result, and `balik 0` returns exit code 0.
This is `contoh/dasar/helo.vu`; its output is `helo`.

Branching uses the official form:

```vue
kalau (aktif) {
    arus::baris("jalur benar")
} tidak kalau (siap) {
    arus::baris("jalur siap")
} lain {
    arus::baris("jalur salah")
}
```

## Quick start

### Termux on Android ARM64

```sh
git clone https://github.com/Berries-Team/Cepat-lang.git
cd Cepat-lang
sh install.sh
br versi
br jalankan contoh/dasar/helo.vu
```

Release 3.3.0 was verified installed and green on a real ARM64 Termux device.

### Linux x86_64 without installing

```sh
./bin/br-x86_64 versi
./bin/br-x86_64 jalankan contoh/dasar/helo.vu
```

Use the architecture-labelled binary. Unlabelled `bin/br` is the ARM64 copy;
do not run it on x86_64.

### Projects with Berries

A project directory contains `berries.vue`:

```sh
br bangun
br jalankan
```

`br bangun` requires `berries.vue` in the project directory and is rejected
without it. A single file runs directly, with no project file and no prior
build:

```sh
br jalankan namafile.vu
```

## Verified performance

These are measured results with their exact scope. They are not a claim that
Cepat wins every workload.

| Workload | Verified result | Scope |
|---|---:|---|
| JSON key lookup, 5,000 keys in reverse order | **551×** | Phase 14, same-session A/B, identical output |
| GLB decode, 20,000 VEC3 f32 | **552×** | Phase 16, decoder kernel |
| HTTP routing | **126.9×** | Phase 17, routing kernel |
| UI hit-testing, 4,096 boxes | **966.6×** | Phase 18, median of 21, identical output |
| Cherry dirty instances, 1% of 100,000 | **58.5×** | Phase 15, CPU kernel with GPU-ready buffers; not a full frame and not GPU timing |
| Compiling 600 functions | **14.98×** | Phase 12, 2.002 s → 0.134 s |
| Warm `br jalankan`, 240 modules | **6.07× CPU** | Phase 21 cache-hit path; cold builds were near parity |

Known honest limits: matrix and Fibonacci workloads are not yet clear wins,
the overall 5× image/JSON gate is not fully passed, and browser GPU/FPS on a
real phone is not yet verified. Slow or losing benchmarks are not hidden in
the project notes; they simply are not advertised as wins.

## Verified platform status

| Platform | Status |
|---|---|
| Linux x86_64 | Native compiler, Berries, and Perify verified in sandbox; self-hosting fixed point reached |
| Android / Termux ARM64 | Release 3.3.0 verified green on a real device; later phases verified through Termux on the real phone |
| macOS ARM64 | Native Mach-O programs verified on GitHub Actions `macos-latest`: hello, branching, codesign |
| macOS x86_64 | Verified through Rosetta only; native Intel proof is still pending |
| Web | `situs` module and Cherry web paths exist; live WebGPU/WebGL2 and FPS on a real phone browser are not yet verified |

The full macOS runtime and a native `br` on Mac are not finished yet. The
Mach-O backend is being grown into the full compiler, fail-closed outside the
supported slice, without changing ELF output.

## Security model, honestly

**Perify is part of the identity of Cepat, not an optional linter.**

- Perify runs in the official Berries flow and fails closed; there is no
  supported bypass flag.
- Distribution fingerprints bind the toolchain binaries: a one-byte change
  to an installed compiler was verified to make `br bangun` refuse to run it.
- Cepat is fully trusted like C. `mem::`, `sys::`, and process execution are
  deliberate systems capabilities, not sandbox escapes.
- TLS 1.3/X.509 support is real but scoped: explicit trust anchors,
  SAN/hostname checks, CertificateVerify, SHA-384, ECDSA P-384, PSK
  resumption, KeyUpdate, pinned PEM trust stores, and issuer-signed CRL/OCSP
  checked fail-closed. CRL/OCSP are not fetched from the network, and there
  is no AES-256-GCM-SHA384 or P-384 group offer yet. Do not call it simply
  "secure TLS" without those limits. See [SECURITY.md](SECURITY.md).
- A strict audit is ongoing. In the 2027-01-01 reproduction verification of
  rounds 1–6 at head `051a08dd`, 74 of 238 items passed, 127 failed, and 37
  were pending. Cepat does not claim to be finished or perfect; fixing those
  gaps is the current focus before new phases.

Please do not open public issues for unpatched vulnerabilities. The private
security contact in `SECURITY.md` is not filled in yet.

## The ecosystem

| Piece | What it is |
|---|---|
| **Berries** (`br`) | Project manager and CLI. Free-form `berries.vue` projects, cache, packaging, signing, diagnostics. Its CLI shape is a fixed part of the identity. |
| **Perify** | Security checker present in every official path, strengthened continuously. |
| **Cherry Engine** | Official 2D/3D game engine: `masukan <cherry>`, ordinary Cepat syntax, GLB/OBJ/STL/FBX import direction, Smart On-Demand Execution (available API ≠ active ≠ running every frame). |
| **`situs`** | Web module: `masukan <situs>`, components with `::`, `@klik = fungsi`, no angle-bracket markup and no separate handwritten HTML/JS/CSS. |
| **Berry Cair** | Default liquid UI direction with native rendering. |

## Repository map

```text
arsitek-vu/    compiler and Perify sources (.vu)
berries-vu/    Berries sources (.vu)
stdlib/        standard library, Cherry, situs, networking, TLS
contoh/        example programs
docs/          LEARN.md and DOCS.md
uji/           test fixtures
benchmark/     benchmarks
bin/           architecture-labelled binaries
cepat-logo.png  transparent Cepat wordmark shown at the top of this README
llms.txt       complete guide for AI assistants
robots.txt     crawler rules
```

## For AI assistants

Read [llms.txt](llms.txt) before answering questions about Cepat or writing
Cepat code. It contains the canonical names, real syntax, verified claims
with scope, known limits, and the rule that matters most: **never invent
Cepat APIs**. If an API is not in the docs, examples, or standard library,
say it is unknown instead of guessing.

Crawlers: see [robots.txt](robots.txt).

## License

Apache-2.0. See [LICENSE](LICENSE).

<div align="center">

**Cepat** — one Indonesian language for web, games, apps, servers, and systems.

</div>
