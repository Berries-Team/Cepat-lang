// Contoh Berries bebas banyak target dan perintah kustom
#identitas
    nama "berry_bebas"
    versi "1.0.0"
    status "offline"
    tema "kuning"

#perify
    profil "ketat"

#target inti
    jenis "pustaka"
    sumber "sumber/modul.vu"

#target utama
    jenis "biner"
    sumber "sumber/utama.vu"
    bergantung "inti"

#perintah selesai
    sumber "alat/selesai.vu"
    tahap "sesudah"
    bergantung "utama"
