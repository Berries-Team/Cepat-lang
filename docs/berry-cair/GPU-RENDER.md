# Berry Cair 3.2.0 — Render GPU

Modul GPU Berry Cair untuk Vue-Lang 3.2.0. Semua sumber `.vu`
berbahasa Indonesia. **Tidak ada berkas shader sumber**
(`.frag`/`.glsl`/`.vert`) di paket ini: teks shader dibangkitkan
fungsi `.vu` sebagai string. (Keadaan baseline saat diperiksa
2026-12-30: `stdlib/berry/shaders/` hanya berisi README yang
menunjuk `stdlib/berry/cair_shader.vu`; sisa berkas shader sumber
di baseline adalah `stdlib/berry_vue/shaders/liquid_glass.vert`,
di luar cakupan bagian ini — buram mip di modul ini membuat pass
Kawase terpisah tidak wajib untuk kaca.) Target visual mengikuti
foto referensi Liquid Glass (panel kontrol/timer, menu panggilan,
chat terang) dan `vue-glass.md`: kapsul/lingkaran konsisten, aktif
putih solid, latar diburamkan+digelapkan, rim terang dari kiri
atas, konten solid tidak ikut kaca.

## Berkas

| Berkas | Isi |
|---|---|
| `shader_cair.vu` | Pembangkit shader fragment+vertex GLSL ES 3.0 dan GLSL Vulkan 450, sidik FNV-1a, pemeriksaan isi |
| `jalur_render.vu` | Probe pustaka/simbol/perangkat dan pemilihan jalur Vulkan → GLES → CPU |
| `uji_cair.vu` | Program bukti: mencetak shader utuh, panjang, sidik, varian, dan probe host |
| `bukti-jalan.txt` | Keluaran `br jalankan uji_cair.vu` di host pembangunan |
| `bukti-host/uji_simbol_elf.vu` | Bukti host (bukan paket): simbol diekspor menurut pengurai ELF baseline `ffi_abi.vu` |
| `bukti-host/host-check.txt` | Bukti host: vulkaninfo/egl/glslang tidak ada, loader tanpa ICD (`vkCreateInstance` −9), uji diulang identik |

## Arsitektur

```
                 cair_shader_frag(target, sampel, bayangan)
   panel Berry ─────────────────────────────────────────────► teks shader
   (pusat, setengah, radius, tint, ...)                            │
                                                                   ▼
   cair_probe_vulkan / cair_probe_gles ─► cair_pilih_dari ─► 3 Vulkan
        (berkas saja, tanpa dlopen)                          2 GLES
                                                             1 CPU (lantai)
```

### Pembangkit shader (`shader_cair.vu`)

Satu logika, dua target:

- `cair_shader_frag(0, sampel, bayangan)` — GLSL ES 3.0,
  uniform lepas, siap `glShaderSource`.
- `cair_shader_frag(1, sampel, bayangan)` — GLSL `#version 450`,
  sampler `layout(set=0, binding=0)`, parameter di push constant
  (tata letak std430, 112 byte; offset terdokumentasi di kepala
  `shader_cair.vu`). **Teks ini belum SPIR-V** — host masih harus
  mengompilasinya (glslang/`glslc`) sebelum
  `vkCreateShaderModule`. Modul `.vu` ini tidak menghasilkan
  SPIR-V dan tidak mengklaim demikian.
- `cair_shader_vertex(target)` — segitiga layar penuh, atribut
  posisi lokasi 0; host menggambar 3 vertex.
- `sampel` 1/5/9 = jumlah ketukan buram latar; `bayangan` 1/0
  menyertakan/menghilangkan kode bayangan dari teks hasil.
  Varian berbeda terbukti menghasilkan sidik berbeda
  (`cair_sidik_heks`, FNV-1a 64) dan pembangkitan deterministik.

Efek di dalam shader: SDF kotak sudut membulat + anti-alias tepi,
buram latar dari sampel mip tekstur latar (`textureLod` pada
`uMip`, ketukan menyebar satu texel tingkat mip), campuran
tajam↔buram (`uFrost`), refraksi tepi mengikuti gradien SDF dan
bevel, dispersi kromatik (`uDispersi`, bawaan 1.04/0.96 sejalan
`dr`/`db` di `stdlib/vulkan/vulkan_kaca.vu`), saturasi
(`uSaturasi`, 1.5 sejalan `sat=1500`), tint, rim specular
mengikuti `uCahaya` (bawaan −0.55, −0.835 sejalan
`vk_cahaya_x/y`), sorotan dalam atas, dither anti-pita, dan
bayangan lembut SDF yang dikomposit di bawah panel dengan alfa
lurus (blending `SRC_ALPHA, ONE_MINUS_SRC_ALPHA`).

Syarat host yang tidak boleh dilupakan:

1. Tekstur latar (`uLatar`) wajib punya rantai mip lengkap
   (`glGenerateMipmap` / blit mip Vulkan) sebelum `uMip > 0`
   dipakai; tanpa mip, `textureLod` membaca tingkat yang tidak
   ada dan hasil buram tidak terdefinisi.
2. Quad yang digambar wajib diperluas melewati panel sejauh
   jangkauan bayangan (`uGeserBayangan` + `uLembutBayangan`),
   kalau tidak bayangan terpotong di tepi quad.
3. Orientasi: koordinat piksel y-ke-bawah. GLES membalik
   `gl_FragCoord.y` dan uv; Vulkan tidak. Host Vulkan yang
   memakai viewport tinggi negatif atau tekstur latar terbalik
   wajib menyesuaikan — periksa dengan panel asimetris, jangan
   menebak.
4. Warna diasumsikan sRGB apa adanya (seperti `.frag` lama);
   saturasi/tint di ruang sRGB. Pipeline linear/HDR perlu
   penyesuaian ambang kilau, belum diuji.

### Deteksi jalur (`jalur_render.vu`)

Urutan fallback tetap: **Vulkan (3) → OpenGL ES (2) → CPU (1)**,
kode sejalan `vk_mulai` di `stdlib/vulkan.vu`. CPU adalah lantai
yang tidak pernah gagal; pemilihan tidak pernah mengembalikan
kegagalan total.

Probe yang benar-benar dilakukan (hanya baca berkas):

1. Keberadaan pustaka kandidat per platform
   (`sistem::ada_berkas`): Linux
   `/usr/lib{,/x86_64-linux-gnu,/aarch64-linux-gnu}/libvulkan.so.1`,
   `libEGL.so.1`, `libGLESv2.so.2`; Android
   `/system/lib64/libvulkan.so`, `libEGL.so`,
   `libGLESv3.so`/`libGLESv2.so` (+ varian `/vendor`, 32-bit).
2. Sihir ELF dan nama simbol wajib disebut di dalam berkas
   (`vkCreateInstance`, `vkEnumeratePhysicalDevices`;
   `eglGetDisplay`, `glCreateShader`).
3. Khusus Vulkan: bukti perangkat (`/dev/dri/renderD128`,
   `/dev/dri/card0`, Android `/dev/kgsl-3d0`, `/dev/mali0`).
   Loader tanpa ICD/perangkat dinyatakan **tidak siap**
   (alasan 3) — loader saja memang gagal membuat instance.

Kode alasan: 0 siap, 1 pustaka tidak ada, 2 bukan ELF/simbol
kurang, 3 tanpa bukti perangkat/ICD.

## Yang teruji di host ini vs hanya kode jalur

Host pembangunan (x86_64, 2026-12-30): `libvulkan.so.1` loader
1.3.275 ada; **tidak ada** `/usr/share/vulkan/icd.d`, tidak ada
`/dev/dri`, tidak ada `libEGL`/`libGLES`. Pemeriksaan silang di
luar `.vu` (ctypes host, bukan bagian paket):
`vkEnumerateInstanceVersion` berhasil (1.3.275) tetapi
`vkCreateInstance` gagal `VK_ERROR_INCOMPATIBLE_DRIVER` (−9) —
persis keadaan "loader tanpa driver".

Teruji nyata dengan `br-x86_64 jalankan` (lihat `bukti-jalan.txt`):

- Shader GLES+Vulkan tercetak utuh dari fungsi `.vu`, panjang
  3344/3256 byte, sidik `715fddffdff7a1d8` / `b97e0577c0e44133`;
  varian sampel/bayangan mengubah sidik; deterministik.
- Probe: Vulkan ditemukan tetapi alasan 3 (tanpa perangkat/ICD),
  GLES alasan 1 (pustaka tidak ada), **jalur terpilih CPU** —
  sesuai kenyataan host, bukan kegagalan modul.
- `bukti-host/uji_simbol_elf.vu`: `vkCreateInstance` terbukti
  diekspor `libvulkan.so.1` host menurut `ffi_elf_cari_simbol`
  baseline (st_value 216528, indeks 311); simbol ngawur ditolak.

Hanya kode jalur, **belum teruji**:

- Kompilasi GLSL oleh driver sungguhan (tidak ada
  glslangValidator/glslc maupun GPU di host; shader diperiksa
  manual + pemeriksaan token, bukan dikompilasi).
- Seluruh panggilan GPU: runtime Vue-Lang baseline adalah
  static PIE tanpa dynamic linker; `ffi_abi.vu` sendiri
  menyatakan dlopen dan lompat ke penunjuk fungsi belum ada, dan
  `sys::panggil*` hanya syscall mentah. Jadi belum ada
  `vkCreateInstance`/`eglGetDisplay`/`glCreateShader` yang
  dipanggil dari `.vu`. Probe di atas sengaja berhenti di
  gerbang berkas dan tidak mengklaim lebih.
- Jalur Android/Termux (platform 1) baru daftar kandidat +
  logika; di host ini hasilnya "tidak ada" sebagaimana mestinya.

Jangan menaikkan klaim di atas tanpa bukti baru: "siap" pada
probe berarti *lolos gerbang berkas*, bukan *terbukti menggambar*.

## Kebutuhan di Termux/Android asli

1. **Jembatan panggilan GPU** — prasyarat terbesar. Pilihan:
   (a) dynamic linker/FFI panggil di runtime (memuat
   `libvulkan.so`/`libEGL.so` dan melompat ke simbol yang sudah
   bisa ditemukan `ffi_elf_cari_simbol`), atau (b) lapisan
   native APK (`.so` ET_DYN terhubung ke libvulkan/libEGL
   sistem) yang menerima teks shader + parameter panel dari
   `.vu`. Tanpa salah satu ini, jalur GPU berhenti di probe.
2. **SPIR-V untuk Vulkan**: kompilasi GLSL 450 hasil bangkitan
   saat build (glslang di host pembangunan, hasil `.spv`
   disematkan) atau kompiler SPIR-V di perangkat. Menyematkan
   SPIR-V hasil build tidak melanggar aturan "tanpa berkas
   shader sumber" selama sumbernya tetap string `.vu` dan
   SPIR-V diperlakukan artefak build, bukan sumber yang disunting.
3. **Permukaan gambar**: `ANativeWindow` dari aktivitas APK;
   di Termux murni tidak ada permukaan GPU yang dapat dipakai
   aplikasi konsol — jalur GPU realistisnya lewat APK Berry,
   Termux tetap CPU (atau GLES lewat X11/Wayland bila tersedia,
   belum dirancang di sini).
4. **Izin Perify**: jalur kandidat pustaka sistem eksplisit di
   `jalur_render.vu` dan hanya dibaca. Daftarkan izin baca
   pustaka sistem + simpul perangkat ini secara terang di profil
   Perify paket; jangan mengandalkan bentuk penulisan jalur
   tertentu untuk lolos analisis (literal jalur absolut langsung
   di `berkas::baca` ditolak Perify sebagai path traversal —
   teramati di host).
5. **Uji perangkat asli**: minimal satu Adreno (kgsl) dan satu
   Mali, periksa orientasi y, mip latar, potongan bayangan,
   dan `maxPushConstantsSize` ≥ 112. Catat versi driver;
   bug `textureLod`+mip di driver lama adalah risiko nyata —
   siapkan varian `sampel=1` dan fallback GLES bila Vulkan
   gagal di tengah jalan, bukan hanya saat probe.

## Risiko

- **Probe berkas ≠ kemampuan menggambar.** Pustaka+simbol+
  perangkat dapat lolos tetapi pembuatan instance/konteks tetap
  gagal (izin simpul perangkat, versi driver, permukaan).
  Integrasi wajib mempertahankan fallback saat-gagal di setiap
  tahap inisialisasi GPU, bukan hanya di probe.
- **ICD perangkat lunak terlewat**: lavapipe/SwiftShader tanpa
  `/dev/dri` dinyatakan tidak siap dan jatuh ke GLES/CPU. Arah
  aman, tetapi pemanggil yang sengaja memakai ICD lunak harus
  memakai `abaikan_perangkat=1` dengan sadar.
- **Biaya probe**: membaca seluruh pustaka (loader host
  510592 byte; libGLES Android bisa beberapa MB) sekali saat
  mulai. Simpan hasil; jangan probe ulang tiap bingkai.
  Pemeriksaan simbol yang lebih kuat dan murah adalah
  `ffi_elf_cari_simbol` (ekspor sungguhan) — pertimbangkan
  mengganti pencarian byte `cair_simbol_disebut` dengannya saat
  `ffi_abi.vu` resmi masuk paket.
- **Shader belum dikompilasi driver mana pun.** Risiko sintaks
  kecil (GLSL konservatif, tanpa ekstensi), tetapi presisi,
  `textureLod` di fragment GLES, dan tata letak push constant
  wajib dibuktikan di perangkat sebelum rilis mengklaim GPU.
- **Kinerja buram**: 3 kanal dispersi × (1 tajam + ketukan
  buram) pengambilan tekstur per piksel panel. `sampel=9` di
  panel layar-penuh pada GPU kelas bawah bisa mengikat;
  bawaan aman `sampel=5`, hemat `sampel=1`.
- **`stdlib/berry/render.vu` baseline** saat ini tidak pernah
  memilih Vulkan/GLES (cabang `kalau (0 == 1)`), jadi selalu
  CPU. Modul ini menyediakan pemilihan yang jujur; menyambungkan
  `render_pasang` ke `cair_pilih_jalur` adalah pekerjaan
  integrasi, bukan diam-diam dianggap sudah tersambung.
