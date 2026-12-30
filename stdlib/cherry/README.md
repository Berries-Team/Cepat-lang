# Cherry Engine — inti native

- `inti.vu` — adegan, kamera orbit, rantai gpu (WebGPU → WebGL2 → CPU),
  bahan kaca (fresnel/alfa), cahaya arah (difus/spekular), keputusan
  sesuai-perlu gambar, sudut instance, rentang kotor. Titik tetap milli.
- `impor_model.vu` — parser awal OBJ teks dan GLB biner (POSITION
  float32, indeks u16/u32) titik tetap milli, tanpa pustaka luar.

Sintaks pemakai web tetap biasa Vue full Indo: `masukan <cherry>`,
`adegan::dasar`, `kamera::orbit`, `kubus::kaca`, `bahan::kaca`,
`cahaya::arah`, `cahaya::lingkungan`, `model::impor`, `@klik`,
`@seret`, `@cubit`, `fu() hasil angka`, `cherry::mulai()`.
Compiler dan contoh ada di `cherry-fase1/b-inti-web/`.
