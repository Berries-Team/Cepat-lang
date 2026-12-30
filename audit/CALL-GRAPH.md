# Call Graph Runtime

```text
ANativeActivity_onCreate
  -> pasang 12 callback, log sidik sumber + backend=CPU
cb_jendela_dibuat/resized/redraw, cb_lanjut, cb_fokus
  -> gambar_ulang
       -> ANativeWindow_setBuffersGeometry (sekali per jendela)
       -> ANativeWindow_lock
       -> vue_render_frame (CPU Berry Cair)
            -> tata letak, gradasi, cahaya, kotak kaca SDF,
               teks font goresan, angka counter, tombol pil
       -> ANativeWindow_unlockAndPost
cb_antrian_dibuat
  -> ALooper_forThread/prepare
  -> AInputQueue_attachLooper(cb_masukan)
cb_masukan (event loop looper)
  -> AInputQueue_getEvent -> jenis/aksi/x/y -> vue_sentuh
  -> counter += langkah_counter bila kena tombol
  -> AInputQueue_finishEvent -> gambar_ulang
cb_jendela_hancur -> ANativeWindow_release
cb_antrian_hancur -> AInputQueue_detachLooper
cb_hancur -> kosongkan aktivitas/jendela/antrian, log
```
