# bin/

Biner native Vue-Lang untuk `x86_64` dan `arm64`. Pasang lewat
`sh install.sh` dari akar paket, atau jalankan biner berlabel
arsitektur mesinmu langsung, contoh `./bin/br-x86_64 versi` di
x86_64 dan `./bin/br-arm64 versi` di ARM64/Termux.

- `br-{x86_64,arm64}` dan `br-cli-{x86_64,arm64}` — CLI Berries.
- `br` — salinan pendamping ARM64 tanpa label; di mesin x86_64
  pakai `br-x86_64`, jangan `br`.
- `vue-elf64-{x86_64,arm64}` — compiler ELF64 murni `.vu`.
- `perify-v4-{x86_64,arm64}` — pemeriksa keamanan Perify.
- `br-cache-{x86_64,arm64}` — alat cache Berries.
- `br-diagnostik-{x86_64,arm64}` — alat diagnostik Berries.
- `uji-jalankan-{x86_64,arm64}` — runner uji.
- `perify-audit-x86_64` — audit Perify, baru ada x86_64.
- Berkas `*.source.sha256` — sidik sumber `.vu` biner pasangannya.
