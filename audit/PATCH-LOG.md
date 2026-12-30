# Patch Log 3.2.3

- Tulis ulang `vue-so-dinamis.vu`: parser konfigurasi ketat,
  program abstrak tunggal, perakit ARM64+x86_64, ELF ET_DYN
  relokasi GOT, renderer CPU Berry Cair, lifecycle/looper.
- Pipeline APK menyalin `utama.vu`, cache sumber eksplisit,
  Perify semantik `.so` kedua ABI.
- AXML configChanges/hasCode/extract/UTF-16/angka ketat/default netral.
- APK pack extra field alignment `0xd935`.
- Template VDK warna Berry Cair gelap, konfigurasi judul/tombol/
  counter, jalur dinamis tanpa `vue16.vu`; hapus stub `vue-so.vu`.
- Kontrak native Android nyata menggantikan fungsi `*_siap` palsu.
- ID backend grafis seragam 1 CPU, 2 GLES, 3 Vulkan.
- Versi 3.2.3 di CLI, berries.vue, README, CHANGELOG, install.sh;
  biner br x86_64 dan ARM64 dibangun ulang dari `.vu`.
- Regresi `tes_android_renderer_3_2_3.vu`.
