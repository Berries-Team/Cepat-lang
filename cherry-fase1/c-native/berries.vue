// Cherry Fase 1 Bagian C — proyek APK native satu sumber
#identitas
    nama "cherry_native"
    versi "1.0.0"
    jenis "apk"
    paket "com.viana.cherry_native"
    keterangan "Cherry segitiga kubus native CPU GLES Vulkan probe"
    penerbit "Viana Studio"
    status "offline"

#ketergantungan
    bersihkan "tidak"

#penguncian
    versi pasti
    pemeriksaan sidik

#pembangunan
    sumber "sumber/utama.vu"
    backend "elf64"
    arsitektur "ganda"
    hasil "hasil"

#android
    min_sdk 26
    target_sdk 34
    grafis "perangkat_lunak,gles,vulkan"
    page_align 16384
