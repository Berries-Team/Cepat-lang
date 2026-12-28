# VDK 2.0 - Fase 6: Native UI & Android Surface Integration

## 1. Ringkasan Eksekutif

Fase 6 menambahkan lapisan **Android Surface, Rendering Pipeline Adapter, Input Adapter, Frame Scheduler, dan Window/Display** di atas VDK 2.0 Fase 1–5 menggunakan pure Vue! (`.vu`) dengan konvensi penamaan **`vue1..vueN`**, tanpa GC, tanpa Java/Kotlin sebagai framework utama, dan tanpa menghapus API lama.

- **Jalur rendering aktif (Host Test Surface):**
  `Vue Application -> VDK Runtime -> Component Tree -> Layout Engine -> Event Dispatcher -> Berry Renderer (vdk_app_render) -> Surface Framebuffer (RGBA_8888 / BGRA_8888 / RGB_565)`.
- **Jalur input aktif (Host Test Surface):**
  `vdk_sfc_touch / key / text -> Inset & Density Adapter -> vdk_input_* -> Hit Test -> vdk_event_dispatch -> vdk_event_on_state_add -> State Runtime -> Dirty Scheduler -> Surface Invalidation -> Frame Render`.
- **Kejujuran platform:** Presentasi langsung ke `ANativeWindow` perangkat Android, `InputMethodManager`, dan GPU (`Vulkan`/`GLES`) belum diklaim **`ANDROID VERIFIED`** karena toolchain NDK/JNI/ICD tidak tersedia di VM.

## 2. File Baru (Konvensi `vue1..vueN`)

- `vue1/vue3/vue3/vue1/vue12.vu` — modul Fase 6 (`vdk_sfc_*`), header buffer terbatas `256` byte ditambah framebuffer `w * h * 8` yang dibebaskan secara idempoten dengan `mem::bebas`.
- `vue7/vue1/vue3.vu` — suite pengujian dan aplikasi counter end-to-end (`VDK-SFC-01` sampai `VDK-SFC-11`).
- `vue7/vue3.sh` — runner pengujian berulang lintas arsitektur (`x86_64` via `vue5/vue11`, `ARM64` via `vue5/vue10`).
- `VDK-2.0-FASE-6-AUDIT.md` — laporan audit pra-implementasi.
- `VDK-2.0-FASE-6-NATIVE-UI-SURFACE.md` — laporan akhir Fase 6.

## 3. Ringkasan API Baru (`vdk_sfc_*`)

- **Surface & Lifecycle:** `vdk_sfc_init(app, w, h, dpi)`, `vdk_sfc_destroy(sfc)`, `vdk_sfc_ready(sfc)`, `vdk_sfc_backend(sfc)`, `vdk_sfc_state(sfc)`, `vdk_sfc_pause(sfc)`, `vdk_sfc_resume(sfc)`, `vdk_sfc_last_error(sfc)`.
- **Window & Display:** `vdk_sfc_resize(sfc, new_w, new_h, new_dpi)`, `vdk_sfc_set_insets(sfc, l, t, r, b)`, `vdk_sfc_width`, `vdk_sfc_height`, `vdk_sfc_density`, `vdk_sfc_orientation`, `vdk_sfc_dp_to_px`, `vdk_sfc_px_to_dp`.
- **Rendering & Format:** `vdk_sfc_set_format(sfc, fmt)`, `vdk_sfc_format(sfc)`, `vdk_sfc_render_frame(sfc)`, `vdk_sfc_pixel_at(sfc, x, y)`, `vdk_sfc_gpu_available(sfc, kind)`.
- **Frame Scheduler:** `vdk_sfc_invalidate(sfc, dx, dy, dw, dh)`, `vdk_sfc_is_dirty(sfc)`, `vdk_sfc_frame_count`, `vdk_sfc_coalesced_count`, `vdk_sfc_canceled_count`, `vdk_sfc_reuse_count`.
- **Input Adapter:** `vdk_sfc_touch(sfc, phase, pointer_id, raw_x, raw_y, pressure)`, `vdk_sfc_key(sfc, phase, keycode)`, `vdk_sfc_text(sfc, codepoint)`, `vdk_sfc_input_count`, `vdk_sfc_active_touches`.

## 4. Matriks Status Fitur

| Komponen | IMPLEMENTED | TESTED (`x86_64` Host) | ANDROID VERIFIED | PARTIAL / BLOCKED |
|---|---|---|---|---|
| Surface Init, Lifecycle, Pause/Resume | Ya | Ya (`VDK-SFC-01..02`) | Belum | `ANativeWindow` NDK bridge: **BLOCKED** |
| Resize, Buffer Reuse & Orientasi | Ya | Ya (`VDK-SFC-03`) | Belum | Menunggu uji perangkat nyata |
| Pixel Format (`RGBA_8888`, `BGRA_8888`, `RGB_565`) | Ya | Ya (`VDK-SFC-04`) | Belum | Presentasi hardware: **BLOCKED** |
| Insets & Density Scaling (`dp`/`px`) | Ya | Ya (`VDK-SFC-05`) | Belum | Insets OS nyata: **BLOCKED** |
| Frame Scheduler, Coalescing & Tanpa Busy Loop | Ya | Ya (`VDK-SFC-06`) | Belum | Integrasi `AChoreographer`: **BLOCKED** |
| End-to-End Touch -> State Counter -> Render | Ya | Ya (`VDK-SFC-07`) | Belum | Touch OS nyata: **BLOCKED** |
| Multi-Touch & Cancel | Ya | Ya (`VDK-SFC-08`) | Belum | Touch OS nyata: **BLOCKED** |
| Keyboard & Text Input Adapter | Ya | Ya (`VDK-SFC-09`) | Belum | `InputMethodManager` IME: **BLOCKED** |
| Destroy Safety & Repeated Init | Ya | Ya (`VDK-SFC-10..11`) | Belum | Siap diuji di ARM64 Termux |
| GPU Backend (`Vulkan` / `GLES`) | Tidak | Tidak | Tidak | **BLOCKED** (tidak ada toolchain/ICD) |

## 5. Hasil Pengujian & Benchmark

| Platform | Perintah | Hasil | Waktu |
|---|---|---|---|
| Linux `x86_64` | `sh vue7/vue3.sh` | `ELF_X86_64:ok · 11/11 OK · EXIT=0` | `67.3 ms` |
| Linux `x86_64` | `sh vue7/vue1.sh` | `ELF_X86_64:ok · 8/8 OK` | — |
| Linux `x86_64` | `sh vue7/vue2.sh` | `ELF_X86_64:ok · 31/31 OK` | — |
| Linux `x86_64` | `./vue5/vue1 uji` | `ringkas:48:0:48` | — |
| Android/Termux `ARM64` | `sh vue7/vue3.sh` | **Menunggu eksekusi pengguna di Termux** | — |
| Perangkat Android nyata | `ANativeWindow` + touch | **BLOCKED** (belum ada bridge NDK/JNI) | — |

Audit statis ARM64 pada `vue1/vue3/vue3/vue1/vue12.vu` dan `vue7/vue1/vue3.vu`: **`AUDIT_ARM64_FASE6_OK`** (nol `=` di komentar `//`, nol `mem::` berdiri sendiri, semua `mem::bebas` 2 argumen, semua fungsi <= 8 parameter).

## 6. Batasan & Masalah Tersisa

- `vdk_native_frame_from_layout` (jalur command buffer Fase 4) memicu segfault saat dipanggil langsung dari `vdk_sfc_render_frame` ketika ada komponen aktif; saat ini `vdk_sfc_render_frame` menggunakan software **Berry Renderer (`vdk_app_render`)** yang stabil dan lolos penuh.
- Pengukuran CPU/FPS nyata pada layar Android belum dapat dilakukan karena belum ada presentasi `ANativeWindow`.
- Fase 7 belum dimulai sesuai instruksi.
