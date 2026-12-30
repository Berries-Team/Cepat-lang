# VGraphics Audit

Backend aktif APK 3.2.3 adalah **CPU (id 1)**. Renderer Berry Cair
framebuffer nyata menggambar gradasi, cahaya radial, kartu kaca
sudut bulat SDF, rim kiri-atas, bayangan, pil melayang, teks font
goresan sendiri, status, counter, dan tombol pil.

GLES (id 2) dan Vulkan (id 3) belum terikat ke `libvueapp.so`:
tidak ada `libEGL/libGLESv2/libvulkan` pada DT_NEEDED dan layar
menulis `Backend: CPU`. Modul grafis lama yang mengakui
`native_lib_bound=0` tidak dinaikkan klaimnya. ID backend diseragamkan
1 CPU, 2 GLES, 3 Vulkan di semua modul inti.
