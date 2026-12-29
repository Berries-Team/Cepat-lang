# Batch UI/Android/native grafis

Salinan kerja dari vue-lang-milestone. Pristine tidak diubah dan tidak ada publish.
Filosofi tetap bahasa sistem tepercaya penuh, self-hosting 0GC tanpa LLVM.
Tidak ada sandbox baru dan tidak ada penghapusan sys, mem, atau shell.
CLI Berries tidak diubah. Test regresi menjalankan Perify guard lebih dulu.

## Diperbaiki

- Kanvas gambar: dimensi dan total piksel dibatasi sebelum alokasi, invariant
  header dan buffer divalidasi di titik pakai, geometri kotak dibatasi domain
  layar, buffer piksel dinolkan, field dinolkan sebelum free.
- Runtime: invariant app ketat termasuk kapasitas, dimensi, ukuran total, dan
  offset daftar internal. Resource menolak canvas tidak valid, memakai ulang
  slot bebas, dan menolkan entri setelah lepas.
- Native render: app divalidasi sebelum dereference, geometri perintah
  dibatasi, clip diiris dengan kanvas, rect dan lingkaran diiris clip, gambar
  hanya membaca piksel yang terlihat, dan piksel gambar disalin ke buffer milik
  sendiri sehingga pointer pemanggil tidak pernah dibebaskan API.
- Layout dan komponen: setter dibatasi 4096, record disanitasi sebelum hitung,
  hasil akhir di-clamp, slot komponen dipakai ulang direset penuh, dan
  viewport me-resize kanvas sungguhan agar present tidak membaca buffer lama.
- Surface Android: invariant dimensi, buffer, dpi, dan format. Invalidate
  diiris ke surface, render memakai dimensi kanvas nyata, konversi dp dan px
  jenuh, sentuhan di-clamp, resize mengalokasi baru sebelum membebaskan lama.
- Izin Android: permission_set tidak lagi dapat memberi izin sendiri dan
  mengembalikan blocked. Capability storage, notifikasi, dan sensor jujur 0.
  Sensor tidak tersedia tanpa bridge. api_level divalidasi 21 sampai 100.
  Izin simpan lama memakai maxSdkVersion 28 dan format conf menolak injeksi.
- Widget dan navigasi: ukuran dan setter dibatasi, input hanya untuk widget
  terlihat dan aktif secara efektif, teks dan hit-test aman overflow, destroy
  subtree tuntas sampai batas kapasitas, modal mengunci navigasi, outside
  click hanya menutup non-modal, duplikat overlay dan field form ditolak.
- Native grafis: helper baca dan tulis offset hanya untuk field dikenal dan
  menolak field pointer, invariant framebuffer CPU divalidasi, surface CPU
  mengalokasi baru sebelum membebaskan lama, antrean render memvalidasi
  invariant dan opcode, jalur null EGL diperbaiki, dan mask simbol serta
  status linker fallback jujur belum terverifikasi.
- Gate grafis diberi catatan metadata rencana dan bukan verifikasi artefak.
  Verifikasi artefak tetap lewat Perify pada alur Berries.
- Helper UI stdlib dan accessibility: domain di-clamp, div-zero dan overflow
  perkalian serta penjumlahan ditangani, invariant accessibility divalidasi.

## Test

- uji/batch-ui/jalankan.sh menjalankan Perify guard penuh lalu regresi
  uji/batch-ui/tes_batch_ui_keamanan.vu dengan modul asli. Hasil OK.
- Test lama lolos: vdk_core_runtime, vdk_android_services,
  vdk_android_surface, vdk_widget, vdk_app_nav, vdk_vgraphics_phase_b,
  vdk_phase_c_pipeline, vdk_phase_l_fallback, vdk_graphics_backend.
- Fixture lama yang mengharapkan izin palsu, mask palsu, dan outside click
  modal diperbarui ke perilaku jujur.

## Sisa dan blocker

- Handle mentah tetap didereference untuk membaca magic dan invariant karena
  belum ada registry handle id dan generasi. Buffer palsu yang meniru seluruh
  invariant masih dapat dipercaya dan double-destroy setelah memori dipakai
  ulang belum dapat dibuktikan aman tanpa registry.
- vdk_app_resource_miliki tetap API kepemilikan pointer eksplisit untuk
  pemanggil tepercaya. Jalur gambar sudah menyalin piksel, tetapi pemanggil
  resource umum masih wajib menyerahkan awal alokasi miliknya sendiri.
- vg_cpu_tulis_piksel tidak menerima tinggi atau ukuran framebuffer sehingga
  hanya dibatasi domain. Pemanggil sebaiknya memakai jalur ctx.
- Gate grafis masih metadata rencana. Parse ELF dan APK nyata belum dibuat.
- Bridge JNI Android nyata belum ada, jadi izin, storage, notifikasi, dan
  sensor sengaja blocked sampai callback sistem tersedia.
