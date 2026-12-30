# Dependency Graph

```text
berries.vue (jenis apk)
  -> br-pipeline: Perify graf sumber + direktori sumber
  -> sumber/utama.vu --------> sementara/vdk_app_utama.vu --+
  -> sumber/app_warna.vu ----> sementara/vdk_so_masukan.vu --+
  -> android/manifest/app.conf -> vue-axml-dyn -> AndroidManifest.xml
  -> vue-so-dinamis (.vu) -> libvue_arm64.so + libvue_x86_64.so
       -> DT_NEEDED libandroid.so, liblog.so
       -> GOT relokasi 16 simbol NDK
  -> vue-apk-pack -> APK unsigned (manifest + 2 ABI, align 16 KiB)
  -> vue-apk-sign-dyn + kunci debug lokal -> APK signed v2
  -> Perify semantik .so + cache sidik semua masukan
```

Tidak ada Java/Kotlin/WebView/HTML/CSS/framework dan tidak ada
dependensi EGL/GLES/Vulkan pada APK CPU 3.2.3.
