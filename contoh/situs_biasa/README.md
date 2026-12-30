# situs_biasa — website biasa + efek + API (backend native situs)

Backend native Vue-Lang di atas modul `jaringan`: halaman beranda dengan
efek kaca cair/gradien animasi, API JSON nyata, sesi cookie HttpOnly,
CSRF turunan rahasia backend. Rahasia datang dari argumen proses native
dan tidak pernah masuk halaman/respons/berkas frontend.

```sh
br jalankan utama.vu 18090 rahasia-anda-minimal-8-char 20
curl http://127.0.0.1:18090/
curl http://127.0.0.1:18090/api/sehat
curl 'http://127.0.0.1:18090/api/sapa?nama=Rasya'
curl -c kuki.txt http://127.0.0.1:18090/api/sesi   # ambil csrf dari JSON
curl -b kuki.txt -X POST -d 'pesan=halo&csrf=<token>' http://127.0.0.1:18090/api/gema
```

Argumen: `<port> <rahasia> <maks_layani>`. Tanpa argumen: port 18090,
rahasia contoh (ganti di produksi), maks 20 request lalu berhenti.
`br bangun` di folder ini lolos Perify profil ketat (teruji x86_64 host).
