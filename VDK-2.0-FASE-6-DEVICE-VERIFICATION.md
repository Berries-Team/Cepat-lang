# VDK 2.0 — Fase 6 Completion: Verifikasi Perangkat Android

Laporan ini memisahkan status implementasi, pengujian host, pembangunan APK, instalasi perangkat, verifikasi fisik Android, dan hambatan teknis secara jujur. Tidak ada klaim Android Verified tanpa hasil perangkat fisik.

## 1. IMPLEMENTED

Perubahan utama dilakukan pada `arsitek-vu/vue-so-dinamis.vu` (`vue-so-dinamis.vu`) yang menghasilkan `hasil/libvue_arm64.so` (`32.768` byte, `ET_DYN=3`, `EM_AARCH64=183`, `DT_NEEDED=libandroid.so`, `DT_SONAME=libvueapp.so`, `.text sh_size=0x2000`):

- **A. Lifecycle dan Sinkronisasi Pointer `ANativeWindow`**
  - `ANativeActivity_onCreate` (`0x1000` -> `0x1780`): mereset slot state `PT_LOAD` RW (`0x4200..0x4260`), menetapkan warna latar awal `0xFF1E3A5F`, dan memasang `9` callback `ANativeActivityCallbacks` sesuai ABI `LP64`:
    - `onResume` (`0x08` -> `0x1900`)
    - `onPause` (`0x18` -> `0x1880`)
    - `onDestroy` (`0x28` -> `0x1980`)
    - `onNativeWindowCreated` (`0x38` -> `0x1a00`)
    - `onNativeWindowResized` (`0x40` -> `0x1a80`)
    - `onNativeWindowRedrawNeeded` (`0x48` -> `0x1a80`)
    - `onNativeWindowDestroyed` (`0x50` -> `0x1b00`)
    - `onInputQueueCreated` (`0x58` -> `0x1b80`)
    - `onInputQueueDestroyed` (`0x60` -> `0x1be0`)
  - `onNativeWindowDestroyed` men-nolkan `g_window` (`0x4208`) dengan `stlr` lalu menunggu secara terbatas (`4096` iterasi `yield`) hingga `g_render_busy` (`0x4218`) bernilai `0` agar tidak pernah mengakses `ANativeWindow*` setelah callback selesai dan tidak deadlock.
  - `onPause` menyetel `g_paused=1` (`0x4210`) dan menunggu render aktif selesai. `onResume` menyetel `g_paused=0`, menguras `AInputQueue`, dan merender ulang jika `g_window != 0`.
  - `onDestroy` menyetel `g_destroyed=1` dan `g_paused=1`, menghentikan `g_input_queue` (`0x4200`) terlebih dahulu, menunggu render aktif selesai secara terbatas, lalu mengosongkan `g_window`.

- **B. Real Touch Input (`vdk_poll_input_queue` @ `0x1c40`)**
  - Memakai simbol `libandroid.so` via GOT `0x4100..0x4140`: `AInputQueue_getEvent`, `AInputEvent_getType`, `AMotionEvent_getAction`, `AMotionEvent_getX`, `AMotionEvent_getY`, dan `AInputQueue_finishEvent`.
  - Batas iterasi `16` event per drain untuk mencegah ANR.
  - Penjaga pemrosesan ganda memakai slot `g_last_event_ptr` (`0x4260`).
  - Memvalidasi `AINPUT_EVENT_TYPE_MOTION == 2`, masking `action & 0xFF` (`ACTION_DOWN=0`, `ACTION_UP=1`, `ACTION_MOVE=2`, `ACTION_CANCEL=3`), konversi `float -> int` via `fcvtzs`, dan penjepitan koordinat ke `[0, 4095]`.
  - Selalu memanggil `AInputQueue_finishEvent` untuk setiap event yang berhasil diambil (`handled=1` untuk motion yang diproses, `handled=0` untuk lainnya).
  - Mengubah `g_touch_count` (`0x4220`) dan `g_bg_color` (`0x4240`) berdasarkan aksi sentuh (`DOWN=0xFF0E8090`, `MOVE=0xFF1E62B0`, `UP=0xFF1A7F5A`, `CANCEL=0xFFB46520`), lalu merender ulang secara tergabung (coalesced) ke Surface melalui `vdk_render_color_frame` (`0x1f00`).

- **C. Thread Safety**
  - Kepemilikan `ANativeWindow*` dipusatkan pada slot `g_window` (`0x4208`) dengan semantik `ldar`/`stlr`.
  - `vdk_render_color_frame` (`0x1f00`) memakai pengunci atomik non-blocking `g_render_busy` (`0x4218` via `ldaxr`/`stxr` dan pelepasan `stlr`) lalu memverifikasi ulang `g_window` sebelum memanggil `ANativeWindow_setBuffersGeometry` dan `ANativeWindow_lock`.
  - Tidak ada dua callback yang dapat merender bersamaan ke buffer yang sama.
  - `onInputQueueDestroyed` dan `onDestroy` memutus `g_input_queue` sebelum menghancurkan resource jendela.

## 2. HOST TESTED

Seluruh pengujian dijalankan pada host `x86_64` setelah pembaruan `arsitek-vu/vue-so-dinamis.vu`:

- `sh uji/vdk_android_surface.sh`: `ELF_X86_64:ok`, `11/11 OK` (`VDK-SFC-01..11`).
- `sh uji/vdk_android_services.sh`: `ELF_X86_64:ok`, `8/8 OK` (`VDK-SVC-01..08`).
- `sh uji/vdk_core_runtime.sh`: `ELF_X86_64:ok`, `31/31 OK`.
- `./vue5/vue1 uji`: `ringkas:48:0:48` (`0 detik`).
- Verifikasi ELF64 `hasil/libvue_arm64.so`: `e_type=3`, `e_machine=183`, trampoline `0x1000 = 0x140001e0` (`b 0x1780`), `.text sh_size=0x2000`, `12` blok kode ARM64 total `1.544` byte (`0x1000..0x205c`).

## 3. APK BUILT

Dibangun seluruhnya dengan toolchain Vue! murni (`arsitek-vu/vue-so-dinamis.vu` -> `arsitek-vu/vue-axml-dyn.vu` -> `arsitek-vu/vue-apk-pack.vu` -> `arsitek-vu/vue-apk-sign-dyn.vu`):

- **Berkas APK**: `VDK-2.0-Android-Test.apk` (`100.015` byte)
- **SHA-256**: `6de6d368172b288df370f68269a25feb5ef86928f216df321892e3fe76f6a90f`
- **Isi ZIP dan perataan halaman 16KB**:
  - `AndroidManifest.xml`: `1.844` byte, uncompressed, `data_off=52`
  - `lib/arm64-v8a/libvueapp.so`: `32.768` byte, uncompressed, `data_off=16384` (rata 16KB)
  - `lib/x86_64/libvueapp.so`: `32.768` byte, uncompressed, `data_off=65536` (rata 16KB)
- **Tanda tangan APK Signature Scheme v2**: `APK Sig Block 42` pada offset `98304`, ukuran blok `1.475` byte, ID `0x7109871a`, `pair_len=1443` (ditandatangani oleh `arsitek-vu/vue-apk-sign-dyn.vu` memakai kunci RSA-2048 uji sementara di `sementara/`).

## 4. APK INSTALLED

- **BELUM DIINSTAL** pada perangkat Android fisik karena host VM tidak terhubung ke perangkat Android / `adb`.

## 5. ANDROID VERIFIED

- **BELUM TERVERIFIKASI** pada perangkat Android fisik. Pembuktian layar nyata, sentuhan nyata (`ACTION_DOWN/MOVE/UP/CANCEL`), uji pause/resume, destroy/recreate Surface, `logcat`, CPU, dan RAM harus dijalankan langsung di perangkat ARM64:
  - Instal: `adb install -r VDK-2.0-Android-Test.apk` (atau pasang manual dari penyimpanan HP).
  - Cek crash / log: `adb logcat -d | grep -iE "vueapp|ANativeActivity|FATAL|SIGSEGV|SIGILL"`
  - Cek RAM: `adb shell dumpsys meminfo <package_name>`
  - Cek CPU & frame pacing: `adb shell dumpsys gfxinfo <package_name>`

## 6. BLOCKED

- **Perangkat Android fisik / `adb`**: tidak tersedia di host VM, sehingga langkah instalasi, uji sentuh fisik, `logcat`, dan benchmark CPU/RAM perangkat belum bisa dieksekusi di sini.
- **GPU (`Vulkan`/`GLES`)**: tetap `BLOCKED` karena tidak tersedia Android NDK, compiler `clang` target Android, atau ICD GPU. Rendering tetap memakai software renderer ke `ANativeWindow_Buffer`.
- **Verifikasi tanda tangan dengan `apksigner`**: tool `apksigner` tidak tersedia di host VM; verifikasi dilakukan secara struktural terhadap `APK Sig Block 42` dan ID `0x7109871a`.
