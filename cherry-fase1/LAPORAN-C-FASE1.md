# Bagian C — Cherry native Vulkan/GLES/CPU + APK satu sumber (Fase 1)

Kerja hanya di salinan `vue-lang-cherry-fase1-c` (baseline
`vue-lang-cherry-fase0` tidak diubah). Semua sumber baru `.vu` native,
tepat satu `install.sh` di seluruh pohon. Tidak push, tidak paket rilis.

## Berkas baru

- `cherry-fase1/c-native/sumber/cherry.vu` (454 baris) — runtime Cherry
  native: framebuffer CPU RGBA8888 + z-buffer, segitiga barycentric
  inkremental, kubus 3D 12 segitiga fixed-point (sin/cos Taylor skala
  10000, tanpa float/GC), render on-demand (bingkai hanya digambar bila
  kotor karena klik/sudut berubah), PPM + sidik FNV framebuffer,
  kontrak simbol GLES/Vulkan + probe ekspor ELF asli
  (`ffi_elf_cari_simbol`) + probe ICD/perangkat
  (`stdlib/ui/jalur_render.vu`) + cek tata letak VkApplicationInfo
  kedua ABI (`stdlib/vulkan/ffi_segitiga.vu`).
- `cherry-fase1/c-native/sumber/utama.vu` (79 baris) — SATU sumber
  desktop + APK: fungsi konfigurasi (judul/tombol/counter/warna) dibaca
  generator libvueapp.so, `fu()` jalur desktop (probe, segitiga+kubus,
  klik counter, benchmark), handler `tambah` untuk @klik.
- `cherry-fase1/c-native/sumber/app_warna.vu`, `berries.vue`
  (jenis apk, paket com.viana.cherry_native, grafis
  perangkat_lunak,gles,vulkan, arsitektur ganda).
- `cherry-fase1/c-native/contoh_blok.vu` — sintaks blok biasa Vue
  (`adegan::dasar`, `kamera::bebas`, `kubus::kaca`, `segitiga::dasar`,
  `tombol::bulat` + `@klik = tambah`, `cherry::mulai()`).
- `cherry-fase1/alat/cherry_desugar.vu` (167 baris) — desugar blok
  Cherry ke panggilan runtime; hasil `hasil/blok_out.vu` jalan
  (klik tambah, sidik 3526206141).

## Bukti CPU framebuffer (host x86_64)

`br jalankan cherry-fase1/c-native/sumber/utama.vu`:

- klik counter 1,2,3; bingkai pertama digambar=1; bingkai tanpa
  perubahan digambar=0 (on-demand terbukti).
- 13 segitiga (1 segitiga + 12 kubus), 103512 piksel tertulis,
  sidik framebuffer 4191477453 (stabil antar run).
- Screenshot `hasil/framebuffer.ppm` + `hasil/framebuffer.png`
  (640x360, segitiga gradasi + kubus ungu 3 muka + 3 kotak counter).
- Benchmark frame CPU penuh 640x360, 120 frame sudut berubah:
  5575–5675 us/frame (3 run, ±5,6 ms, ±178 fps) sesudah optimasi
  inkremental (sebelumnya 15,45 ms; sidik identik).
- Benchmark on-demand idle: 100000 panggilan, 0 digambar, 0–1 ms.

## Probe GLES/Vulkan jujur (host tanpa ICD)

- Vulkan: pustaka `/usr/lib/x86_64-linux-gnu/libvulkan.so.1` ada,
  6/6 simbol kontrak terbukti diekspor di ELF (vkCreateInstance,
  vkEnumeratePhysicalDevices, vkCreateDevice, vkCreateSwapchainKHR,
  vkQueueSubmit, vkDestroyInstance), tata letak VkApplicationInfo
  sah kedua ABI=1, TETAPI alasan=3 tanpa bukti perangkat/ICD —
  loader saja tidak cukup, tidak diklaim siap.
- GLES: EGL/GLES tidak ditemukan di jalur kandidat host, alasan=1.
- Jalur terpilih=1 CPU, render nyata CPU. Fungsi GPU tidak dipanggil:
  runtime static PIE belum punya dlopen/lompat penunjuk fungsi.

## APK NativeActivity satu sumber

`br bangun` di `cherry-fase1/c-native` (Perify profil ketat lolos):

- `hasil/cherry_native-signed.apk` 134052 B, sha256
  52453a4329a0a1246fc949408ce25ad72ac372ae047ba0dcab70733deb69aec2,
  APK Signature Scheme v2 block ada, signer debug lokal
  (jangan dipakai rilis produksi).
- Isi: AndroidManifest.xml 1916 B,
  lib/arm64-v8a/libvueapp.so 50464 B, lib/x86_64/libvueapp.so 50464 B.
- Perify semantik .so lolos paritas ARM64+x86_64 backend CPU
  (pesan br bangun). Ekspor kedua ABI identik 12 simbol:
  ANativeActivity_onCreate, vue_render_frame, vue_sentuh,
  vue_counter, vue_backend, vue_sidik_sumber, vue_ping, vue_versi,
  vue_tata_tombol, warna_latar, warna_aksen, warna_kartu.
  DT_NEEDED libandroid.so + liblog.so, SONAME libvueapp.so.
  Judul "Cherry Native" + tombol "Klik Cherry" dari sumber yang sama
  tertanam di kedua .so. Lifecycle/input/@klik counter dijalankan
  runtime NativeActivity (vue_sentuh/vue_counter).
- Perify audit 100/100 untuk utama.vu, cherry.vu, app_warna.vu
  (memori/keamanan/siklus/stack/blueprint semua 100).
- Desktop x86_64 ELF silang: `hasil/cherry-x86_64.elf` 51201 B.

## Batas jujur

- GPU fisik belum terbukti: host tanpa ICD Vulkan dan tanpa
  EGL/GLES; binding baru kontrak simbol + probe ekspor/ICD, belum
  panggilan vkCreateInstance/eglGetDisplay nyata (butuh dlopen/FFI
  penunjuk fungsi di runtime atau DT_NEEDED+GOT di generator .so,
  yang saat ini justru ditolak Perify semantik br bila ada string
  libGLES/libvulkan di .so CPU).
- Di dalam APK, .so masih renderer CPU Berry Cair + konfigurasi dari
  utama.vu; segitiga/kubus Cherry belum digambar oleh .so Android
  (terbukti di desktop CPU dari sumber yang sama). Belum diuji
  perangkat Android/Termux asli.
- Kompilasi silang desktop ARM64 gagal di host ini: butuh Unicorn
  VUE_UNICORN_PYTHON yang tidak tersedia. Paritas ARM64 terbukti
  lewat .so APK + tata letak ABI, bukan ELF desktop ARM64 jalan.
- Sintaks blok Cherry diterjemahkan alat desugar proyek, belum
  terintegrasi ke desugarer toolchain/binari br (masukan <cherry>
  belum dikenal compiler native; utama.vu memakai bentuk panggilan).
