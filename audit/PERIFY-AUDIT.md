# Perify Audit

Perify tetap di semua alur Berries. Pipeline APK 3.2.3 menambah
validasi semantik `.so` sesudah generate untuk kedua ABI: ukuran,
magic ELF, ELF64 LE, ET_DYN, mesin 183/62, ekspor
NativeActivity/renderer/sentuh/counter/backend/sidik, dependensi
libandroid/liblog, SONAME, section relokasi/dynsym/GOT, simbol
window/looper, dan penolakan dependensi EGL/GLES/Vulkan yang belum
terikat. Cache APK memasukkan sidik graf sumber, `sumber` utama
eksplisit, app.conf, sertifikat, alat toolchain, dan app_warna.
Akar `br bangun`: 54 berkas, 249 kasus VDK + 53 inti, offline,
skor Perify 100/100.
