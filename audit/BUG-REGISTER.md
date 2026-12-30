# Bug Register 3.2.3

Status semua bug di bawah: **diperbaiki** kecuali batas yang disebut eksplisit pada patch/verifikasi.

## BUG-01 — Kritis

- File: `br-pipeline.vu/vue-so-dinamis.vu`
- Function: `bebas_bangun_apk_target`
- Evidence: utama.vu dibuang, shell template masuk APK
- Root cause: sumber tidak disalin ke generator
- Impact: aplikasi pengguna tidak berjalan
- Repro: bangun VueSmokeTest, periksa .so
- Patch: salin utama+app_warna, urai konfigurasi+sidik
- Regression: dua sumber beda menghasilkan sidik/judul/warna beda
- Verification: uji sumber A/B lolos
- Status: diperbaiki

## BUG-02 — Kritis

- File: `vue-so-dinamis.vu lama`
- Function: `present template`
- Evidence: konstanta cokelat 0xFF1E3A5F + strip 40 baris
- Root cause: placeholder blob hex
- Impact: layar cokelat polos
- Repro: screenshot VueSmokeTest
- Patch: renderer CPU Berry Cair nyata, konversi warna benar
- Regression: render PNG counter 0/1
- Verification: framebuffer identik ARM64/x86_64
- Status: diperbaiki

## BUG-03 — Kritis

- File: `vue-so-dinamis.vu lama`
- Function: `drawer`
- Evidence: drawer + app_warna dead code
- Root cause: tidak didaftarkan/dipanggil
- Impact: warna tidak berpengaruh
- Repro: ubah app_warna
- Patch: warna/judul/tombol/counter dari sumber dipakai renderer
- Regression: ekspresi warna + komentar palsu
- Verification: uji sumber lolos
- Status: diperbaiki

## BUG-04 — Kritis

- File: `vue-so-dinamis.vu lama`
- Function: `x86_64 onCreate`
- Evidence: 1 byte ret, 0 deps/relokasi
- Root cause: stub x86_64
- Impact: tidak jalan di x86_64
- Repro: readelf x86_64
- Patch: satu program abstrak dirakit dua backend
- Regression: differential framebuffer
- Verification: identik 360x640 dan 720x1280
- Status: diperbaiki

## BUG-05 — Tinggi

- File: `runtime lama`
- Function: `input queue`
- Evidence: tidak ada event loop
- Root cause: hanya drain callback
- Impact: sentuh saat diam hilang
- Repro: sentuh tombol
- Patch: ALooper attach + callback drain maks 32
- Regression: lifecycle ARM64 unicorn
- Verification: counter 0 ke 1 + redraw
- Status: diperbaiki

## BUG-06 — Tinggi

- File: `native/grafis`
- Function: `VGraphics`
- Evidence: GLES/Vulkan tidak terhubung, vg_present counter
- Root cause: native_lib_bound=0
- Impact: klaim backend palsu
- Repro: readelf DT_NEEDED
- Patch: backend CPU jujur, ID seragam, Perify tolak deps grafis belum terikat
- Regression: cek tidak ada libEGL/GLES/Vulkan
- Verification: lolos
- Status: diperbaiki

## BUG-07 — Sedang

- File: `generator ELF lama`
- Function: `section header`
- Evidence: section ARM64 basi
- Root cause: ukuran/offset tidak sinkron
- Impact: readelf korup
- Repro: readelf -S
- Patch: penulis ELF section sinkron, hash nbucket 17
- Regression: readelf kedua ABI
- Verification: 11 section sinkron
- Status: diperbaiki

## BUG-08 — Sedang

- File: `lifecycle lama`
- Function: `window`
- Evidence: spin + tanpa acquire/release
- Root cause: kepemilikan jendela tidak jelas
- Impact: suspected UAF
- Repro: window destroyed
- Patch: acquire/release, guard jeda/hancur/menggambar
- Regression: lifecycle unicorn
- Verification: present + cleanup teramati
- Status: diperbaiki

## BUG-09 — Sedang

- File: `present lama`
- Function: `geometry`
- Evidence: setBuffersGeometry tiap frame, validasi kurang
- Root cause: present placeholder
- Impact: stride/format salah
- Repro: present
- Patch: geometry sekali per jendela, validasi buffer
- Regression: lifecycle present
- Verification: lock/post 1/1 lalu 2/2 sesudah sentuh
- Status: diperbaiki

## BUG-10 — Sedang

- File: `vue-axml-dyn.vu`
- Function: `manifest`
- Evidence: hardcoded hasCode/extract, default identitas bocor, tanpa configChanges
- Root cause: encoder lama
- Impact: manifest salah
- Repro: parse AXML
- Patch: baca app.conf, default netral, configChanges 16288
- Regression: parse AXML smoke
- Verification: package/label/SDK/configChanges benar
- Status: diperbaiki

## BUG-11 — Sedang

- File: `vue-apk-pack.vu`
- Function: `ZIP extra`
- Evidence: padding nol mentah
- Root cause: alignment tanpa header extra
- Impact: tool ketat menolak
- Repro: zipfile extra
- Patch: extra field 0xd935 sah, align 16 KiB
- Regression: cek offset data .so
- Verification: 16384 dan 81920
- Status: diperbaiki

## BUG-12 — Sedang

- File: `renderer lama`
- Function: `warna`
- Evidence: AARRGGBB ditulis mentah ke RGBA8888
- Root cause: konversi kanal hilang
- Impact: merah/biru tertukar
- Repro: render warna aksen
- Patch: paket 0xFF000000|B<<16|G<<8|R
- Regression: tes regresi warna
- Verification: lolos
- Status: diperbaiki

## BUG-13 — Rendah

- File: `parser warna lama`
- Function: `ambil_nilai_fungsi`
- Evidence: substring rapuh, non-literal default diam-diam
- Root cause: parser longgar
- Impact: salah ambil konfigurasi
- Repro: komentar/string nama fungsi
- Patch: kosongkan komentar/string, recursive descent, gagal tertutup
- Regression: uji sumber komentar palsu
- Verification: judul benar
- Status: diperbaiki

## BUG-14 — Rendah

- File: `generator ELF lama`
- Function: `simbol/hash`
- Evidence: ukuran simbol bohong, hash nbucket 1
- Root cause: metadata template
- Impact: dynsym tidak akurat
- Repro: readelf -s
- Patch: ukuran dari label awal/akhir, hash 17 rantai benar
- Regression: readelf simbol
- Verification: ukuran nyata kedua ABI
- Status: diperbaiki

## BUG-15 — Rendah

- File: `native/grafis/inti`
- Function: `backend ID`
- Evidence: ID bertabrakan antar modul
- Root cause: konvensi beda
- Impact: backend salah tafsir
- Repro: grep ID
- Patch: 1 CPU 2 GLES 3 Vulkan seragam
- Regression: tes regresi backend
- Verification: lolos
- Status: diperbaiki

## BUG-16 — Rendah

- File: `berries-vu/sumber/utama.vu`
- Function: `VDK bangun`
- Evidence: syarat vue16.vu basi, jatuh ke stub
- Root cause: jalur lama tidak diperbarui
- Impact: APK template
- Repro: br vdk --bangun
- Patch: selalu vue-so-dinamis + salin utama/app_warna, hapus vue-so.vu
- Regression: grep jalur lama
- Verification: tidak ada vue16/vue-so stub
- Status: diperbaiki

## BUG-17 — Rendah

- File: `vue-axml-dyn.vu`
- Function: `string/angka`
- Evidence: UTF-16 ASCII saja, angka longgar
- Root cause: encoder sederhana
- Impact: label non-ASCII rusak
- Repro: label UTF-8
- Patch: decode UTF-8 ke UTF-16 surrogate, angka ketat
- Regression: parse AXML
- Verification: string pool 30 benar
- Status: diperbaiki

## BUG-18 — Sedang

- File: `Perify pipeline`
- Function: `validasi .so`
- Evidence: hanya magic/arch
- Root cause: stub lolos 100/100
- Impact: APK palsu lolos
- Repro: stub x86_64 lama
- Patch: validasi semantik ET_DYN/mesin/ekspor/deps/relokasi/backend
- Regression: pipeline smoke
- Verification: Perify semantik lolos kedua ABI
- Status: diperbaiki
