# Test Results 3.2.3

- Generator dikompilasi compiler Vue x86_64: `VDK_SO_OK`,
  backend CPU, judul Vue-Lang Native Test, sidik 533889227,
  warna latar/aksen/kartu terbaca dari app_warna.
- x86_64 native stub NDK: render 720x1280, tombol
  `[80,968,560,116]`, sentuh tombol counter 0 ke 1, sentuh luar
  tetap 1, piksel beda counter 547, lifecycle present dan looper.
- ARM64 Unicorn: backend 1, versi 30203, warna/sidik sama,
  render 360x640 sha256 framebuffer
  `95ad5505d22866a6dc751eb6dceae3fd7e18b9b909b206d9b3aa9de1007554af`,
  render 720x1280
  `9719e44c3bf1423c63b4c67a8becace3ddffdcbeb18cdbb3f9e1e6ae7207e3e0`;
  keduanya identik dengan x86_64. Tata tombol dan sentuh sama.
- ARM64 lifecycle Unicorn: 12 callback terpasang, window present
  lock/post, attach looper, sentuh looper counter 0 ke 1 + redraw.
- Dua sumber pengguna berbeda menghasilkan sidik, judul, warna,
  counter awal/langkah berbeda; komentar/string palsu tidak diambil;
  ekspresi warna literal dievaluasi.
- Regresi `.vu`: `TES_ANDROID_RENDERER_3_2_3_OK`.
- VueSmokeTest `br bangun`: APK signed, Perify semantik `.so`
  paritas ARM64+x86_64, sha256 APK dicatat di laporan perbaikan.
- Akar `br bangun`: 54 berkas, 249 kasus VDK + 53 inti, offline,
  skor Perify 100/100.
- Batas: perangkat fisik/Termux ARM64 asli belum diuji; GLES/Vulkan
  belum terikat; backend CPU.
