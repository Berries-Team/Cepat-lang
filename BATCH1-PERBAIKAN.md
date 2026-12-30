# Batch 1 — Bug crash dan korupsi memori

Batch ini mempertahankan arah Vue-Lang sebagai bahasa sistem tepercaya penuh. Tidak ada sandbox baru dan tidak ada penghapusan `sys::`, `mem::`, atau `sistem::jalankan`.

## Diperbaiki

1. **Wild pointer ui-kit**
   - Header app diperluas dari 192 menjadi 256 byte.
   - Pointer native pool dipindah dari offset 188 yang tumpang tindih komponen pertama ke offset 192.
   - Mode direct-canvas tetap menjadi default (`pool = 0`) agar perilaku render lama tidak berubah.
   - Pool 4992 byte dialokasikan secara lazy saat `vdk_native_image_create` pertama, dinolkan, dan dibebaskan di `vdk_app_tutup`.
   - `vdk_native_frame_from_layout` dapat berjalan dalam mode direct.
   - Dimensi gambar dibatasi 4096x4096 dan total 4.194.304 piksel sebelum menghitung ukuran byte.

2. **Overflow kapasitas konstruktor**
   - Batas praktis ditambahkan pada peta hash, tumpukan angka, vektor dinamis, antrean cincin, peta bit, tumpukan arena, modal, navigasi, toast, papan klip, pengaturan lokal, jejak layar, dan accessibility.
   - Kapasitas ekstrem sekarang ditolak sebelum perkalian ukuran alokasi.

3. **Arena**
   - `ta_alok` memvalidasi kapasitas dan posisi header.
   - Ukuran dibandingkan dengan sisa kapasitas sebelum alignment, sehingga permintaan `INT64_MAX` tidak lagi membungkus menjadi alokasi kecil yang tampak berhasil.

4. **Peta hash**
   - Kapasitas invalid ditolak di operasi pasang/ambil.
   - Kunci `INT64_MIN` tidak lagi menghasilkan indeks negatif akibat negasi overflow.

5. **Encoder**
   - Hex, Base64, Base32, dan COBS menolak panjang ekstrem sebelum perhitungan keluaran overflow.
   - Fungsi panjang Base64/Base32 mengembalikan `-1` untuk input negatif atau terlalu besar; pemanggil internal memeriksa nilai itu.

6. **Endian dan TLV**
   - Cek `off + ukuran > len` diganti pola sisa kapasitas, sehingga offset dekat `INT64_MAX` tidak membungkus dan lolos.

7. **Regresi**
   - Ditambahkan `uji/batch1/tes_batch1_keamanan_memori.vu`.
   - Test sengaja tidak ditaruh langsung di `uji/*.vu` karena pipeline lama menyalin satu file test tanpa resolver modul; jalankan lewat resolver Berries.

## Batas yang dipilih

- Peta hash: 1.000.000 entri.
- Tumpukan/vektor/papan klip: 16.777.216 elemen/byte.
- UI/APK kecil: 65.536 entri.
- Arena/antrean cincin: 268.435.456 byte.
- Peta bit: 134.217.728 bit.
- Encoder: input maksimum 268.435.456 byte, decode hex/Base32 maksimum 536.870.912 byte.

Batas ini dapat dinaikkan nanti bila ada kebutuhan nyata, asalkan perhitungan ukurannya tetap checked.

## Verifikasi

- Audit statis diff dan keseimbangan kurung/kurawal file berubah.
- Pemeriksaan bahwa tidak ada lagi baca/tulis pool di offset 188.
- Biner dan skrip arsip tidak dijalankan dalam batch ini, jadi test regresi masih perlu dijalankan dengan toolchain Vue-Lang di lingkungan pengembang.
- Test lama banyak yang menyalin kode stdlib ke dalam file uji, sehingga test lama tidak otomatis menguji patch stdlib ini. Itu perlu dirapikan pada batch pengujian berikutnya.
