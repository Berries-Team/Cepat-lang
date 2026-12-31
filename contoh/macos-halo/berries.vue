// Contoh proyek target macOS fase 13: backend macho, kedua
// arsitektur Mach-O dibangun Berries dengan Perify yang sama.
#identitas
    nama "halo_mac"
    versi "0.1.0"
    jenis "biner"
    keterangan "Halo Vue-Lang untuk macOS Apple Silicon dan Intel"
    penerbit "Viana Studio"
    status "offline"

#ketergantungan
    bersihkan "tidak"

#penguncian
    versi pasti
    pemeriksaan sidik

#pembangunan
    sumber "utama.vu"
    backend "macho"
    arsitektur "ganda"
    hasil "hasil"
