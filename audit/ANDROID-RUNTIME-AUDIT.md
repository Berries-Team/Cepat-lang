# Android Runtime Audit

- `ANativeActivity_onCreate` memasang onStart, onResume, onPause,
  onStop, onDestroy, onWindowFocusChanged, onNativeWindowCreated,
  onNativeWindowResized, onNativeWindowRedrawNeeded,
  onNativeWindowDestroyed, onInputQueueCreated,
  onInputQueueDestroyed pada offset callback 64-bit yang benar.
- Jendela di-`acquire` saat dibuat/diubah dan di-`release` saat
  dihancurkan/diganti. Geometri buffer diatur sekali per jendela.
- Present CPU memvalidasi lebar/tinggi/stride/bits/format 1 atau 2,
  menggambar ke `ANativeWindow_Buffer.bits`, lalu
  `unlockAndPost` hanya sesudah lock sukses.
- Event loop memakai `ALooper` + `AInputQueue_attachLooper`;
  sentuh DOWN di tombol menaikkan counter dan menggambar ulang.
- Pause/stop/focus/destroy menjaga flag jeda/hancur dan cleanup.
- Batas: callback dan looper diasumsikan thread utama NativeActivity;
  belum diuji di perangkat fisik. `savedState` belum dipakai untuk
  memulihkan counter antar-proses.
