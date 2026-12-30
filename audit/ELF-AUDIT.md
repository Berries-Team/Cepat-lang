# ELF Audit — Paritas ABI

| Aspek | ARM64 | x86_64 |
|---|---|---|
| Kelas | ELF64 LE ET_DYN | ELF64 LE ET_DYN |
| Mesin | AArch64 (183) | x86-64 (62) |
| Ukuran berkas | 50464 | 50464 |
| Program header | 4 | 4 |
| Section header | 11 sinkron | 11 sinkron |
| DT_NEEDED | libandroid.so, liblog.so | sama |
| SONAME | libvueapp.so | sama |
| Relokasi | 16 R_AARCH64_GLOB_DAT | 16 R_X86_64_GLOB_DAT |
| GOT | 0xc0d0..0xc148 | sama |
| Ekspor | 12 simbol sama | 12 simbol sama |
| onCreate | 0x90f4, 656 byte | 0x7e63, 504 byte |
| vue_render_frame | 0x4f14, 12140 byte | 0x4851, 10195 byte |

Ekspor: `ANativeActivity_onCreate`, `vue_backend`, `vue_counter`,
`vue_ping`, `vue_render_frame`, `vue_sentuh`, `vue_sidik_sumber`,
`vue_tata_tombol`, `vue_versi` (30203), `warna_aksen`,
`warna_kartu`, `warna_latar`. Impor 16 simbol NDK sama persis.
Section `.hash/.dynsym/.dynstr/.rela.dyn/.text/.rodata/.got/.data/
.dynamic/.shstrtab` sinkron dengan PT_DYNAMIC; `.hash` SysV
nbucket 17. Tidak ada DT_NEEDED EGL/GLES/Vulkan.
