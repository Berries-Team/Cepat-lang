# Cherry fase 11 — rekursi, JSON/PNG, fluida SPH GPU, audio, GLB instance+PBR

Status: **integrasi fase 11 di pohon kerja, belum rilis**, versi
tetap 3.3.0. Lima hal baru di atas fase 10; angka kecepatan di
bawah adalah angka sesi fase 11 terhadap fase 10, bukan gerbang
5× dan bukan klaim GPU/HP asli (batas jujur di akhir).

## 1. Fib/rekursi 1,121×

Compiler kedua arsitektur dirampingkan prolognya:

- x86_64 (`arsitek-vu/elf-x86_64.vu`): kompaksi prolog ramping —
  byte mati NOP `rbp`, `sub rsp`, dan push callee tak terpakai
  benar-benar dihapus, bukan di-NOP, jadi tiap panggilan hemat
  3–4 uop NOP. Posisi call/relok fungsi kini digeser sebesar
  byte yang dihapus; entri di dalam prolog ditolak fail-closed.
  Canary tetap didorong dan diperiksa, lompatan internal relatif
  tidak berubah.
- ARM64 (`arsitek-vu/elf-arm64.vu`): pasangan callee x21–x26 yang
  slotnya tidak terpakai tidak disimpan/dipulihkan (`stp`/`ldp`
  menjadi NOP), muat canary `adrp`+`ldr` offset bukan
  `adrp`+`add`+`ldr`. Canary PAC/BTI dan pasangan x29/x30 tetap
  utuh fail-closed.
- Hasil sesi: fib/rekursi **1,121×** terhadap fase 10. Regresi
  `uji/tes_fase11_slice_a.vu` (fib20, daun, ramping teks relok,
  banyak lokal tumpukan).

## 2. JSON 1,070× + bug penulis beres, PNG 1,059×

- JSON (`stdlib/data/json_cepat.vu`): kunci pendek dipindai SWAR
  sebaris tanpa panggilan `jc_pindai_polos`; byte khusus pertama
  kutip berarti kunci polos selesai, selain itu jalur penuh lama.
  Bug penulis anggota 24–31 byte beres: anggota seperti
  `cache_total` yang dulu byte tengahnya hilang kini tertulis
  utuh (regresi anggota 25 dan 31 byte di
  `uji/tes_fase11_slice_a.vu`, plus kunci 1–10, escape unicode,
  anggota tepat 16 byte UTF-8).
- PNG (`stdlib/gambar/gambar_cepat.vu`): tabel Huffman literal
  10 bit (1024 entri), inflate salin pola periodik jarak di
  bawah 8 (delapan byte pertama dibangun sekali, lalu salin
  mundur kelipatan jarak fase sama), unfilter lebar.
- Hasil sesi: JSON **1,070×**, PNG **1,059×** terhadap fase 10.
  **Gerbang 5× gambar/JSON belum lulus** dan tidak diklaim;
  angka ini perbaikan bertahap, bukan lulus gerbang.

## 3. Fluida SPH GPU WebGPU hash-grid

Naik kelas dari fase 10 (medan tekanan analitik) menjadi SPH
tetangga sungguhan di jalur WebGPU:

- Hash-grid sel dengan kepala sel atomik (`atomicExchange`),
  kerapatan tetangga kernel poly6 (`hitungKerapatan`), tekanan
  spiky, viskositas tetangga, sublangkah CFL adaptif.
- Jumlah adaptif tier/anggaran frame graph sampai 100 ribu,
  toggle FLUIDA dan diagnostik `gpu fase10:`/`gpu fase11:` di
  lapisan tetap menampilkan jalur, jumlah, dan alasan apa adanya.
- Fallback WebGL2 analitik dan CPU sampel **bukan SPH** dan
  berlabel jujur begitu; SPH tetangga hanya di jalur WebGPU
  (native SPH fase 10 di `stdlib/cherry/fluida.vu` tidak berubah).
- Contoh `contoh/game_lengkap_cherry/` memakai fluida ini;
  `periksa-web.vu` memeriksa penanda host SPH hash-grid, atomik
  kepala sel, kerapatan tetangga, sublangkah CFL, dan label
  fallback bukan SPH.

**Batas: WGSL SPH ini belum terbukti di GPU asli.** Belum ada
bukti jalan di GPU/browser HP asli; FPS HP belum terukur. Klaim
GPU/FPS menunggu dibuka di browser HP.

## 4. Audio Cherry

Dua permukaan, sintaks biasa Vue full Indo, Smart On-Demand
(API tersedia ≠ konteks dibuat ≠ suara berbunyi):

- Native `stdlib/cherry/audio.vu`: sintesis deterministik titik
  tetap permille (hasil sama persis x86_64 dan ARM64, tanpa
  float native). Osilator sinus/kotak/segitiga/gergaji/derau
  benih, envelope ADSR, mixer banyak suara, pan stereo, gain
  master, nada Hz dan nada MIDI, WAV PCM16 tulis/baca ketat.
  API `aud_buat/bebas/envelope_atur/gain_atur/bersih/nada/
  nada_midi/sampel/stat/cek_jumlah/terpotong_jumlah/wav_teks/
  wav_tulis/wav_sah/wav_bidang/wav_sampel`. Perify fail-closed:
  laju 8000–48000, kanal 1–2, maks 960.000 frame, frekuensi
  tidak lewat setengah laju, amplitudo/tahan 0–1000 permille,
  pan −1000–1000, gain 0–2000; nada lewat maks frame ditolak
  utuh, tidak dirender sebagian. Ini mesin sintesis + berkas
  WAV, **bukan pemutar perangkat**; pemutaran urusan host
  pemanggil. Uji `uji/tes_cherry_audio_fase11.vu`.
- Browser blok `audio::dasar { aktif, volume, gelombang }` di
  dalam `adegan::dasar`, wajib `cherry::mulai`; volume 0–1000
  milli, gelombang hanya `sinus`/`segitiga`/`kotak`/`gergaji`,
  kombinasi dengan ecs/fisika/tulang/sinar adaptif/render3d
  ditolak Perify (jalur gambar terpisah). `audio::bunyi(hz, ms)`
  dan `audio::keadaan()` dari Vue; host WebAudio synth osilator
  + gain envelope + saring lolos rendah + kompresor, konteks
  hanya dibuat saat bunyi/toggle pertama (gestur), maks 16
  suara bersamaan, toggle AUDIO di lapisan, diagnostik
  `gpu fase11:` berlabel termasuk WebAudio tidak didukung.
- Kamus Inggris (`arsitek-vu/kamus-inggris.vu`, pola fase 6/10):
  `waveform` → `gelombang`, `audio tone` → `bunyi`,
  `audio state` → `keadaan`; `audio`, `volume` sama di kedua
  bahasa, `active` → `aktif` dan `basic` → `dasar` sudah ada.
  Jadi berkas `// vue-lang en` menulis blok `audio::basic`
  berisi `active = true`, `volume = 700`,
  `waveform = "segitiga"`, plus `audio::tone(440, 120)` dan
  `audio::state()`, dan ternormalisasi
  ke bentuk kanonis Indonesia yang sama persis. Nilai gelombang
  adalah teks literal dan tidak diterjemahkan kamus.

## 5. GLB instance + PBR (batch CHIB)

`stdlib/cherry/impor_model.vu` naik dari baca model dasar
menjadi batch instance PBR native:

- Node transform `translation`/`rotation`/`scale`/`matrix`,
  `EXT_mesh_gpu_instancing` translation/rotation/scale per
  instance, primitif per mesh dengan material/indeks/atribut/
  mode sendiri.
- Bahan PBR: baseColor, metallic, roughness, emissive, alpha
  mode, alpha cutoff, double-sided, indeks tekstur PBR.
  Pencarian faktor terikat objek materialnya — material tanpa
  faktor tidak mewarisi faktor material sebelumnya — dan larik
  angka sejenis seperti `nodes` di `scenes` tidak terbaca
  sebagai larik objek `nodes`.
- Batch terkemas teks biner **CHIB**: kepala 48 byte, rekaman
  64 byte per instance (transform akhir komposisi node ×
  instance, kuaternion ternormalisasi, bahan PBR u8,
  mesh/material/node), siap diunggah host renderer sebagai
  satu penyangga instance. API `glb_batch_kemas_semua/
  kemas_node/sah/jumlah/kepala/rekaman_i32/rekaman_u8/
  cek_jumlah` dan pembaca node/primitif/instance di bawahnya.
  Uji `uji/tes_cherry_glb_instance_pbr_fase11.vu`.
- Fetch browser tidak dikarang: modul menerima teks GLB yang
  sudah di tangan pemanggil; host `situs` yang mengambil berkas.

## Batas jujur

- **WGSL belum GPU asli**: SPH hash-grid WebGPU (dan shader
  fluida lain) belum terbukti jalan di GPU nyata/browser HP
  asli; FPS HP belum terukur. Fallback WebGL2/CPU berlabel
  bukan SPH.
- **Gerbang 5× gambar/JSON belum lulus**: sesi ini JSON 1,070×
  dan PNG 1,059× terhadap fase 10, fib/rekursi 1,121×. Itu
  perbaikan nyata tapi jauh dari 5×; tidak diklaim lulus.
- **Segfault arena teks besar**: batas runtime teramati x86_64 —
  teks biner besar yang dibuat berulang dalam satu proses
  menumpuk di arena teks dan segfault sesudah kira-kira 64
  encode WAV 176 KB. Ini batas runtime teks umum, bukan logika
  audio; batch CHIB besar berulang tunduk batas yang sama.
  Encode/kemas seperlunya saja sampai arena teks diperbaiki.
- Audio native bukan pemutar perangkat; WebAudio browser dan
  suara di HP asli belum teruji. Kotak/gergaji tanpa anti-alias
  (harmonik di atas Nyquist melipat), pan linear bukan
  equal-power, sinus pendekatan Taylor galat permille kecil.
- GLB: parser JSON pencarian kunci terikat objek — kurung
  kurawal di dalam string nama bisa mengacaukan batas objek
  (sama seperti parser fase sebelumnya); kemas semua memindai
  JSON per node, cocok adegan kecil-menengah, instance besar
  satu node efisien karena deskriptor akses sekali saja.
- Fase 11 teruji Termux ARM64 asli via MCP (slice A gagal 0, AUD11_LULUS, GLB11_LULUS, game_lengkap br bangun Perify ketat + PERIKSA_WEB_LULUS) sesudah perbaikan compiler ARM64 atom modul kurung, berkas::tulis/baca atom, literal u64 SWAR, dan kurung multi-operator; belum rilis;
  versi tetap 3.3.0.
