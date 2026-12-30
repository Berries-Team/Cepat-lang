# stdlib/konkurensi

Konkurensi terstruktur kooperatif Vue-Lang 3.0: grup tugas (ruang lingkup
pemilik anak, tutup ditolak bila anak aktif), penjadwal round-robin,
tenggat per tugas, pembatalan kooperatif, token pembatalan/tenggat, dan
saluran terbatas dengan kirim/terima coba serta versi bertenggat.

Batasan jujur: satu utas OS, bukan preemptif, tanpa thread OS. Tugas
adalah mesin keadaan yang dilangkahkan pemakai lewat `tk3_berikutnya`.
Langkah yang memblokir lama menunda tugas lain. Nilai saluran adalah
`angka` (handle/teks dititipkan sebagai handle milik pemakai).
