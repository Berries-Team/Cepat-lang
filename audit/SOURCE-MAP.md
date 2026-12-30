# Source Map 3.2.3

| Berkas | Peran |
|---|---|
| `arsitek-vu/vue-so-dinamis.vu` | Generator `.vu` tunggal: urai konfigurasi pengguna, definisi program abstrak renderer/lifecycle, perakit ARM64+x86_64, penulis ELF ET_DYN |
| `arsitek-vu/br-pipeline.vu` | Pipeline `br bangun` jenis apk: Perify graf, salin `utama.vu`+`app_warna.vu`, validasi semantik `.so`, cache |
| `arsitek-vu/vue-axml-dyn.vu` | Manifest biner dari `app.conf`, UTF-8 ke UTF-16, configChanges |
| `arsitek-vu/vue-apk-pack.vu` | ZIP stored APK, alignment 16 KiB, extra field `0xd935` |
| `arsitek-vu/vue-apk-sign-dyn.vu` | Penandatangan APK Signature Scheme v2 |
| `berries-vu/sumber/utama.vu` | Template proyek VDK dan jalur bangun lama |
| `arsitek-vu/native/android/*/mod.vu` | Kontrak NDK nyata: offset callback, sentuh, format, configChanges, Berry Cair |
| `arsitek-vu/native/grafis/inti/mod.vu` | ID backend seragam 1 CPU, 2 GLES, 3 Vulkan |
| `uji/compiler/tes_android_renderer_3_2_3.vu` | Regresi kontrak renderer |
| `arsitek-vu/br-cli.vu` | CLI Berries 3.2.3, bentuk perintah dipertahankan |

Template stub lama `arsitek-vu/vue-so.vu` dihapus; tidak ada jalur
generator placeholder tersisa.
