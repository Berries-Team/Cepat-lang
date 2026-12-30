# APK Audit

VueSmokeTest `br bangun` menghasilkan APK signed berisi tepat:

- `AndroidManifest.xml` (1936 byte)
- `lib/arm64-v8a/libvueapp.so` (50464 byte, data offset 16384)
- `lib/x86_64/libvueapp.so` (50464 byte, data offset 81920)

Kedua `.so` stored dan sejajar 16 KiB. Extra field lokal adalah
field sah Android alignment `0xd935`, bukan padding nol mentah.
Manifest: package `com.berries.vuesmoketest`, label
`Vue Smoke Test`, versionCode 1, versionName 1.0.0, minSdk 26,
targetSdk 34, `android.app.NativeActivity`, exported true,
`android.app.lib_name=vueapp`, MAIN/LAUNCHER,
`configChanges=16288`, hasCode/extractNativeLibs dari `app.conf`.
Tanda tangan APK Signature Scheme v2 RSA-2048 SHA-256 dari signer
`.vu`; kunci debug lokal bukan untuk rilis produksi.
