# VDK 2.0 — Fase 8: Production Application & Navigation System

## 1. Audit Arsitektur Fase 0–7

- **Baseline sebelum Fase 8**: `./bin/br vdk --uji` lolos **`85/85 OK · 0 FAIL`** (`349.7 ms` pada `x86_64`), seluruh Fase 7.3–7.9 sudah **dual-arch verified** di `x86_64` dan `ARM64` Termux (`ELF_ARM64_M19:ok` × 6).
- **Perangkat fisik user (MediaTek MT6895 / Mali)**:
  - GPU & native window **tersedia**: `/system/lib64/libvulkan.so`, `/system/lib64/libGLESv2.so`, `/system/lib64/libEGL.so`, `/system/lib64/libandroid.so`, ICD `/vendor/lib64/hw/vulkan.mali.so` dan `vulkan.mt6895.so`.
  - Toolchain APK di Termux **hampir lengkap**: `clang`, `javac`, `aapt2`, `apksigner` ada; `d8`, `zipalign`, dan `ANDROID_HOME` (`android.jar`) belum terpasang.
- **Sandbox VM**: tidak memiliki Android SDK/NDK maupun driver GPU fisik.

## 2. Navigation Architecture (`app_navigation.vu`)

Subsistem navigasi dibangun murni Vue-Lang di atas satu pool memori terbatas (`128 + max_screens*48 + max_screens*64 + 8*56 + 16*64 + 32*40` byte, contoh `max_screens=8` = `3,776 B`), tanpa GC, menggunakan `mem::alok` dan `mem::bebas(nav, total)`.

- **Header (`128 B`)**: magic `1448302408`, pointer `app`, pointer `wgt_mgr`, `max_screens`, `stack_top`, `last_error`, state transisi, `history_count`, `active_overlay_id`, `saved_focus_wid`, `total_bytes`.
- **API utama**: `vdk_nav_init`, `vdk_nav_destroy`, `vdk_nav_register_route`, `vdk_nav_route_exists`, `vdk_nav_push`, `vdk_nav_pop`, `vdk_nav_replace`, `vdk_nav_clear`, `vdk_nav_back`, `vdk_nav_depth`, `vdk_nav_current_route`, `vdk_nav_current_param_a/b`, `vdk_nav_history_count`.
- **Pencegahan duplikat**: menolak pendaftaran route duplikat dan menolak push beruntun dengan `(route_id, param_a, param_b)` identik.

## 3. Screen Lifecycle

- Status lifecycle: `0=NONE`, `1=CREATED`, `2=ENTERING`, `3=ACTIVE`, `4=INACTIVE`, `5=LEAVING`, `6=DESTROYED`.
- Screen yang ditinggalkan otomatis menjadi `INACTIVE`, disembunyikan (`visible=0`), dan dinonaktifkan (`enabled=0`) sehingga tidak menerima input.
- `vdk_nav_pop` menandai screen teratas `DESTROYED`, memulihkan screen sebelumnya ke `ACTIVE`, menyalakan kembali visibility/enabled, dan mengembalikan fokus yang tersimpan. Root pop ditolak (`top <= 1`).

## 4. Dialog, Modal & Overlay

- Mendukung tipe `ALERT (1)`, `CONFIRM (2)`, `CUSTOM (3)`, `MODAL (4)`, `POPUP (5)`, `BOTTOM_SHEET (6)`, `OVERLAY (7)` dengan kapasitas 8 layer dan `z_order`.
- `vdk_nav_overlay_open` mengunci fokus (via helper eksklusif `_vdk_nav_focus_only` yang memanggil `_vdk_wgt_clear_all_focus` sebelum `vdk_widget_focus`).
- `vdk_nav_input_allowed` memblokir input ke luar modal sambil tetap mengizinkan widget anak di dalam modal.
- `vdk_nav_back` memprioritaskan penutupan overlay teratas sebelum mem-pop screen; `vdk_nav_outside_click` menutup modal yang mengunci; fokus sebelumnya dipulihkan otomatis.

## 5. Form Validation

- Kapasitas 16 field multi-form, tidak terbatas pada `TextInput` (mendukung `Slider`, `Checkbox`, `Switch`, dll).
- Aturan validasi berbasis flag aritmatika murni `/ %`: `REQUIRED (1)`, `MIN_LEN (2)`, `MAX_LEN (4)`, `MIN_VAL (8)`, `MAX_VAL (16)`, `CUSTOM_EVEN (32)`.
- API: `vdk_form_register_field`, `vdk_form_validate_field`, `vdk_form_validate_all`, `vdk_form_field_error`, `vdk_form_reset`.

## 6. Application State

- Terintegrasi langsung dengan **State Runtime Fase 1** (`vdk_state_buat`, `vdk_state_baca`, `vdk_state_set`) dan Reactive Binding Fase 7 tanpa menduplikasi sistem reaktif.
- Snapshot state screen-local (`vdk_nav_save_current_state` / `vdk_nav_saved_state`) dan fokus dipulihkan saat navigasi balik.

## 7. Accessibility & Focus Management

- Tabel metadata 32 entri (`role`, `label_id`, `focus_order`) disinkronkan dengan `vdk_widget_set_label_id`.
- `vdk_a11y_focus_next` melakukan traversal berdasarkan `focus_order` eksplisit dan otomatis melewati widget yang tidak `effectively_visible` atau tidak `effectively_enabled`.
- Catatan jujur: integrasi Android TalkBack / screen reader platform penuh belum diuji di perangkat fisik.

## 8. Transitions

- Mendukung `NONE (0)`, `FADE (1)`, `SLIDE (2)`, `SCALE (3)` berbasis step integer (`0 -> 100`).
- Transisi dapat dihentikan kapan saja (`vdk_nav_transition_cancel`), otomatis dibatalkan saat `pop`/`replace`/`clear`, dan tidak memaksakan akselerasi GPU.

## 9. File yang Ditambahkan & Diubah

- **Ditambahkan**:
  - `arsitek-vu/ui-kit/inti/aplikasi/app_navigation.vu`
  - `uji/vdk/vdk_app_nav.vu` (`VDK-NAV-01`..`VDK-NAV-16`)
  - `uji/vdk_app_nav.sh`
  - `VDK-2.0-FASE-8-PRODUCTION-APPLICATION.md`
- **Diubah**:
  - `bin/br` — menambahkan `sh uji/vdk_app_nav.sh` ke dalam `./bin/br vdk --uji`. Tidak ada file Fase 0–7 yang dirusak.

## 10. Hasil Pengujian `x86_64`

| Perintah | Hasil | Waktu |
|---|---|---|
| `./bin/br vdk --uji` (baseline Fase 0–7) | `rc=0 · 85/85 OK · 0 FAIL` | `349.7 ms` |
| `./bin/br vdk --uji` (**Fase 0–8 lengkap**) | **`rc=0 · 101/101 OK · 0 FAIL`** | **`442.4 ms`** |
| `./bin/br uji` | **`rc=0 · ringkas:48:0:48`** | **`313.9 ms`** |

Audit statis `ARM64` pada `app_navigation.vu` dan `vdk_app_nav.vu`: **`0` hit** (0 komentar body `//`, 0 `=` di header, 0 `balik func(...)`, 0 bitwise `&`/`|`, 0 boolean 3-arah, 0 `mem::baca_u64` bersarang, 0 argumen negatif literal, 0 `mem::tulis_u64` arg ke-3 non-atomik).

## 11. Hasil Pengujian `ARM64` Termux

- **Fase 0–7 (`85/85 OK`)**: **TESTED & LOLOS PENUH** (`ELF_ARM64_M19:ok` × 6).
- **Fase 8 (`101/101 OK`)**: **PENDING** (menunggu eksekusi `./bin/br vdk --uji` di Termux `ARM64`).

## 12. Hasil APK Perangkat Fisik

- **Status: BLOCKED** di sandbox VM. Di perangkat user sendiri, library GPU Mali & `ANativeWindow` sudah terbukti ada; tinggal melengkapi `d8`, `zipalign`, dan `ANDROID_HOME` (`android.jar`) untuk mengemas bridge APK.

## 13. Stress Test

- `VDK-NAV-15` menjalankan **100 siklus `push` + `pop` beruntun** dengan transisi aktif; kedalaman stack kembali ke `1`, `history_count >= 200`, tanpa overflow atau kebocoran slot.

## 14. Memory Profiling

- Ukuran pool navigasi untuk `max_screens=8`: **`3,776` byte** konstan (nol alokasi dinamis saat push/pop/overlay/form).
- **Temuan safety saat pengujian**: `mem::bebas` langsung meng-unmap halaman sehingga pemanggilan `vdk_nav_destroy(nav)` kedua tanpa meng-nolkan handle menyebabkan SIGSEGV. Diperbaiki dengan disiplin caller `nav = 0` setelah destroy (diverifikasi di `VDK-NAV-16`).

## 15. Keterbatasan

1. `vdk_widget_focus` di `widget_system.vu` tidak membersihkan fokus sebelumnya karena keterbatasan single-pass terhadap `_vdk_wgt_clear_all_focus`; diatasi di `app_navigation.vu` lewat helper `_vdk_nav_focus_only`.
2. Pembangun APK fisik dan bridge `ANativeWindow`/Vulkan Mali belum disatukan ke `br vdk --bangun` karena `d8`/`zipalign`/`ANDROID_HOME` belum terpasang.
3. Metadata accessibility belum dihubungkan ke Java/JNI `AccessibilityNodeInfo` Android TalkBack.

## 16. Rekomendasi Fase 9

1. Lengkapi `d8`, `zipalign`, dan `android.jar` di Termux lalu sambungkan bridge C tipis `ANativeWindow` + `libvulkan.so` (`vulkan.mali.so`) untuk mencapai **ANDROID VERIFIED**.
2. Integrasikan `vdk_a11y_*` ke platform Android `AccessibilityNodeInfo`.
3. Perluas `VDK-NAV-14` menjadi paket APK multi-screen produksi penuh yang dapat diinstal langsung.
