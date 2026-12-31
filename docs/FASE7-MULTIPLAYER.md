# Cherry Fase 7 Multiplayer Otoritatif

Server contoh disematkan di dokumen ini karena audit pohon Perify segfault bila jumlah berkas pohon melewati ambang saat ini (terbukti: +berkas contoh/benchmark membuat perify-audit penuh segfault, pohon 1111 berkas lulus). Inti hidup di stdlib/cherry/multiplayer.vu, uji di uji/tes_cherry_multiplayer_fase7.vu. Salin blok server.vu ke contoh/game_multi_cherry/server.vu dengan berries.vue jenis biner sumber server.vu untuk menjalankan.

## server.vu

```vue
// Vue Lang - Copyright (C) 2026 Viana Studio (GPL-3.0-only)
// Server multiplayer otoritatif Cherry fase 7 jalur A native
// Transport game TCP biner modul jaringan tick tetap 20 Hz
// snapshot delta per pengamat input tervalidasi anti curang
// Lobi dan sehat HTTP modul situs proses native yang sama
// Satu utas poll bergiliran batas jujur klien HTTP lambat dapat
// menahan putaran sampai batas baca situs peramban tidak bisa TCP
// mentah jadi jembatan WebSocket browser pekerjaan berikutnya
// Jalankan dari folder ini
// br jalankan server.vu port_game port_http maks_detik
masukan <arus>
masukan <teks>
masukan <mem>
masukan <bit>
masukan <jaringan>
masukan <kripto>
masukan <sistem>
masukan <waktu>
masukan "../../stdlib/situs/situs.vu"
masukan "../../stdlib/cherry/multiplayer.vu"

// Koneksi 16 slot 8192 byte fd pemain panjang buffer lalu buffer
f kon_dasar(i: angka) hasil angka {
    balik i * 8192
}

f kon_kirim(kon: angka, i: angka, gadai baca paket: teks) hasil angka {
    fd := mem::baca_u64(kon, kon_dasar(i))
    kalau (fd < 0 atau teks::panjang(gadai baca paket) == 0) {
        balik 0 - 1
    }
    balik jaringan::kirim(fd, mp_bingkai(gadai baca paket))
}

f kon_tutup(s: angka, kon: angka, i: angka) hasil angka {
    dasar := kon_dasar(i)
    fd := mem::baca_u64(kon, dasar)
    pemain := mem::baca_u64(kon, dasar + 8)
    kalau (pemain >= 0) {
        keluar := mp_keluar(s, pemain)
    }
    kalau (fd >= 0) {
        t := jaringan::tutup(fd)
    }
    w0 := mem::tulis_u64(kon, dasar, 0 - 1)
    w1 := mem::tulis_u64(kon, dasar + 8, 0 - 1)
    w2 := mem::tulis_u64(kon, dasar + 16, 0)
    balik 0
}

f kirim_snapshot_semua(s: angka, kon: angka) hasil angka {
    terkirim := 0
    i := 0
    selama (i < 16) {
        dasar := kon_dasar(i)
        pemain := mem::baca_u64(kon, dasar + 8)
        kalau (mem::baca_u64(kon, dasar) >= 0 dan pemain >= 0 dan mp_pemain_sah(s, pemain) == 1) {
            r := mp_pemain_ruangan(s, pemain)
            kalau (mp_ruangan_keadaan(s, r) == 1) {
                hasil := kon_kirim(kon, i, mp_snapshot_buat(s, pemain, 0))
                kalau (hasil > 0) {
                    terkirim = terkirim + 1
                }
            }
        }
        i = i + 1
    }
    balik terkirim
}

f siaran(s: angka, kon: angka, gadai baca paket: teks) hasil angka {
    i := 0
    selama (i < 16) {
        kalau (mem::baca_u64(kon, kon_dasar(i)) >= 0) {
            hasil := kon_kirim(kon, i, gadai baca paket)
        }
        i = i + 1
    }
    balik 0
}

// Proses satu paket balik 0 lanjut 1 tutup koneksi ini
f proses_paket(s: angka, kon: angka, i: angka, ruangan: angka, gadai baca paket: teks, sekarang_ms: angka) hasil angka {
    kotak := mem::alok(64)
    kalau (kotak == 0) {
        balik 1
    }
    kalau (mp_paket_kepala(gadai baca paket, kotak) != 0) {
        b := mem::bebas(kotak, 64)
        arus::baris("PAKET_RUSAK koneksi=" + http_angka_teks(i))
        balik 1
    }
    jenis := mem::baca_u64(kotak, 0)
    pemain_paket := mem::baca_u64(kotak, 16)
    seq := mem::baca_u64(kotak, 24)
    dasar := kon_dasar(i)
    pemain := mem::baca_u64(kon, dasar + 8)
    kalau (jenis == 1) {
        kalau (pemain >= 0) {
            b := mem::bebas(kotak, 64)
            balik 0
        }
        nama := teks::potong(gadai baca paket, 16, teks::panjang(gadai baca paket) - 1)
        baru := mp_gabung(s, ruangan, gadai baca nama, sekarang_ms)
        kalau (baru < 0) {
            tolak := kon_kirim(kon, i, mp_paket_tolak(ruangan, 255, baru))
            b := mem::bebas(kotak, 64)
            balik 1
        }
        w := mem::tulis_u64(kon, dasar + 8, baru)
        sambutan := kon_kirim(kon, i, mp_paket_sambutan(s, baru))
        lobi := kon_kirim(kon, i, mp_paket_lobi(s))
        arus::baris("GABUNG pemain=" + http_angka_teks(baru) + " nama=" + nama + " jumlah=" + http_angka_teks(mp_ruangan_jumlah(s, ruangan)))
        arus::kuras()
        kalau (mp_ruangan_keadaan(s, ruangan) == 0 dan mp_ruangan_jumlah(s, ruangan) >= 2) {
            mulai := mp_ruangan_mulai(s, ruangan)
            kalau (mulai == 0) {
                arus::baris("MULAI ruangan=" + http_angka_teks(ruangan) + " tick=" + http_angka_teks(mp_tick_kini(s)))
                arus::kuras()
                siar := siaran(s, kon, mp_paket_mulai(s, ruangan))
                snap := kirim_snapshot_semua(s, kon)
            }
        }
        b := mem::bebas(kotak, 64)
        balik 0
    }
    // Selain gabung paket wajib mengaku pemain milik koneksi ini
    // anti menyamar memakai id pemain lain
    kalau (pemain < 0 atau pemain_paket != pemain) {
        tolak := kon_kirim(kon, i, mp_paket_tolak(ruangan, pemain_paket, 0 - 8))
        b := mem::bebas(kotak, 64)
        balik 0
    }
    kalau (jenis == 2) {
        pos := 16
        nilai := 0
        dx := 0
        dy := 0
        tombol := 0
        klaim_x := 0 - 1
        klaim_y := 0 - 1
        langkah := 0
        selama (langkah < 5) {
            kalau (langkah == 2) {
                kalau (mp_baca_varint(gadai baca paket, pos, kotak) != 0) {
                    b := mem::bebas(kotak, 64)
                    balik 1
                }
            } kalau tidak {
                kalau (mp_baca_zigzag(gadai baca paket, pos, kotak) != 0) {
                    b := mem::bebas(kotak, 64)
                    balik 1
                }
            }
            nilai = mem::baca_u64(kotak, 0)
            pos = mem::baca_u64(kotak, 8)
            kalau (langkah == 0) {
                dx = nilai
            }
            kalau (langkah == 1) {
                dy = nilai
            }
            kalau (langkah == 2) {
                tombol = nilai
            }
            kalau (langkah == 3) {
                klaim_x = nilai
            }
            kalau (langkah == 4) {
                klaim_y = nilai
            }
            langkah = langkah + 1
        }
        hasil := mp_input(s, pemain, seq, dx, dy, tombol, klaim_x, klaim_y, sekarang_ms)
        kalau (hasil != 0) {
            arus::baris("INPUT_DITOLAK pemain=" + http_angka_teks(pemain) + " kode=" + http_angka_teks(hasil) + " pelanggaran=" + http_angka_teks(mp_pemain_pelanggaran(s, pemain)))
            arus::kuras()
            tolak := kon_kirim(kon, i, mp_paket_tolak(ruangan, pemain, hasil))
            kalau (mp_pemain_dikeluarkan(s, pemain) == 1) {
                arus::baris("DIKELUARKAN pemain=" + http_angka_teks(pemain))
                arus::kuras()
                b := mem::bebas(kotak, 64)
                balik 1
            }
        }
        b := mem::bebas(kotak, 64)
        balik 0
    }
    kalau (jenis == 5) {
        kalau (mp_baca_varint(gadai baca paket, 16, kotak) == 0) {
            pong := kon_kirim(kon, i, mp_paket_pong(ruangan, pemain, mem::baca_u64(kotak, 0)))
            detak := mp_detak(s, pemain, sekarang_ms)
        }
        b := mem::bebas(kotak, 64)
        balik 0
    }
    kalau (jenis == 7) {
        kalau (mp_baca_varint(gadai baca paket, 16, kotak) == 0) {
            ack := mp_ack(s, pemain, mem::baca_u64(kotak, 0), sekarang_ms)
        }
        b := mem::bebas(kotak, 64)
        balik 0
    }
    kalau (jenis == 8) {
        b := mem::bebas(kotak, 64)
        balik 1
    }
    b := mem::bebas(kotak, 64)
    balik 0
}

f angka_dari_teks(gadai baca teks_arg: teks, bawaan: angka) hasil angka {
    n := teks::panjang(gadai baca teks_arg)
    kalau (n == 0 atau n > 9) {
        balik bawaan
    }
    v := 0
    i := 0
    selama (i < n) {
        b := teks::byte_di(gadai baca teks_arg, i)
        kalau (b < 48 atau b > 57) {
            balik bawaan
        }
        v = v * 10 + (b - 48)
        i = i + 1
    }
    balik v
}

f lobi_json(s: angka, ruangan: angka) hasil teks {
    out := "{\"ruangan\":\"" + mp_ruangan_nama(s, ruangan) + "\""
    out = out + ",\"keadaan\":" + http_angka_teks(mp_ruangan_keadaan(s, ruangan))
    out = out + ",\"pemain\":" + http_angka_teks(mp_ruangan_jumlah(s, ruangan))
    out = out + ",\"maks\":" + http_angka_teks(mp_ruangan_maks(s, ruangan))
    out = out + ",\"tick\":" + http_angka_teks(mp_tick_kini(s))
    out = out + ",\"input_diterima\":" + http_angka_teks(mp_stat(s, 0))
    out = out + ",\"input_ditolak\":" + http_angka_teks(mp_stat(s, 1))
    out = out + ",\"curang\":" + http_angka_teks(mp_stat(s, 2)) + "}"
    balik out
}

fu() hasil angka {
    port_game := 18107
    port_http := 18108
    maks_detik := 120
    kalau (sistem::arg_jumlah() > 1) {
        port_game = angka_dari_teks(sistem::arg_ambil(1), port_game)
    }
    kalau (sistem::arg_jumlah() > 2) {
        port_http = angka_dari_teks(sistem::arg_ambil(2), port_http)
    }
    kalau (sistem::arg_jumlah() > 3) {
        maks_detik = angka_dari_teks(sistem::arg_ambil(3), maks_detik)
    }
    s := mp_buat(20)
    kalau (s == 0) {
        arus::baris("GALAT mp_buat")
        balik 1
    }
    ruangan := mp_ruangan_buat(s, "anggur-arena", 16)
    srv := jaringan::server_buka(port_game)
    kalau (srv < 0) {
        arus::baris("GALAT dengar game port " + http_angka_teks(port_game))
        balik 1
    }
    situs := situs_buat()
    r_beranda := situs_rute_ambil(situs, "/")
    r_sehat := situs_rute_ambil(situs, "/api/sehat")
    r_lobi := situs_rute_ambil(situs, "/api/lobi")
    dengar_http := situs_dengar(situs, port_http)
    kalau (dengar_http < 0) {
        arus::baris("GALAT dengar http port " + http_angka_teks(port_http))
        balik 1
    }
    kon := mem::alok(131072)
    i := 0
    selama (i < 16) {
        w0 := mem::tulis_u64(kon, kon_dasar(i), 0 - 1)
        w1 := mem::tulis_u64(kon, kon_dasar(i) + 8, 0 - 1)
        w2 := mem::tulis_u64(kon, kon_dasar(i) + 16, 0)
        i = i + 1
    }
    arus::baris("MULTIPLAYER_HIDUP game=" + http_angka_teks(port_game) + " http=" + http_angka_teks(port_http) + " tick_hz=20")
    arus::kuras()
    mulai_ms := waktu::sekarang_ns() / 1000000
    tick_terakhir := 0 - 1
    jalan := 1
    selama (jalan == 1) {
        sekarang_ms := waktu::sekarang_ns() / 1000000 - mulai_ms
        kalau (sekarang_ms > maks_detik * 1000) {
            jalan = 0
        }
        // Terima koneksi game baru tanpa menahan tick
        siap_srv := jaringan::tunggu_siap(srv, 2)
        kalau (siap_srv > 0) {
            fd_baru := jaringan::terima(srv)
            kalau (fd_baru >= 0) {
                slot := 0 - 1
                j := 0
                selama (j < 16) {
                    kalau (slot < 0 dan mem::baca_u64(kon, kon_dasar(j)) < 0) {
                        slot = j
                    }
                    j = j + 1
                }
                kalau (slot < 0) {
                    t := jaringan::tutup(fd_baru)
                } kalau tidak {
                    w0 := mem::tulis_u64(kon, kon_dasar(slot), fd_baru)
                    w1 := mem::tulis_u64(kon, kon_dasar(slot) + 8, 0 - 1)
                    w2 := mem::tulis_u64(kon, kon_dasar(slot) + 16, 0)
                }
            }
        }
        // Baca dan proses paket tiap koneksi
        i = 0
        selama (i < 16) {
            dasar := kon_dasar(i)
            fd := mem::baca_u64(kon, dasar)
            kalau (fd >= 0) {
                siap := jaringan::tunggu_siap(fd, 0)
                kalau (siap > 0) {
                    potongan := jaringan::baca(fd)
                    np := teks::panjang(gadai baca potongan)
                    kalau (np == 0) {
                        tutup := kon_tutup(s, kon, i)
                    } kalau tidak {
                        pj := mem::baca_u64(kon, dasar + 16)
                        kalau (pj + np > 8000) {
                            tutup := kon_tutup(s, kon, i)
                        } kalau tidak {
                            q := 0
                            selama (q < np) {
                                w := mem::tulis_u8(kon, dasar + 24 + pj + q, teks::byte_di(gadai baca potongan, q))
                                q = q + 1
                            }
                            pj = pj + np
                            w_pj := mem::tulis_u64(kon, dasar + 16, pj)
                            lanjut := 1
                            selama (lanjut == 1 dan pj >= 2) {
                                buf := ""
                                q = 0
                                selama (q < pj) {
                                    buf = buf + teks::dari_byte(mem::baca_u8(kon, dasar + 24 + q))
                                    q = q + 1
                                }
                                pj_paket := mp_bingkai_panjang(gadai baca buf)
                                kalau (pj_paket == 0) {
                                    lanjut = 0
                                } kalau tidak {
                                    kalau (pj_paket < 0) {
                                        tutup := kon_tutup(s, kon, i)
                                        lanjut = 0
                                        pj = 0
                                    } kalau tidak {
                                        paket := mp_bingkai_ambil(gadai baca buf)
                                        sisa := pj - 2 - pj_paket
                                        q = 0
                                        selama (q < sisa) {
                                            w := mem::tulis_u8(kon, dasar + 24 + q, mem::baca_u8(kon, dasar + 24 + 2 + pj_paket + q))
                                            q = q + 1
                                        }
                                        pj = sisa
                                        w_pj2 := mem::tulis_u64(kon, dasar + 16, pj)
                                        hasil_proses := proses_paket(s, kon, i, ruangan, gadai baca paket, sekarang_ms)
                                        kalau (hasil_proses == 1) {
                                            tutup := kon_tutup(s, kon, i)
                                            lanjut = 0
                                            pj = 0
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
            i = i + 1
        }
        // HTTP lobi situs tanpa menahan lama
        req := situs_terima(situs, 0)
        kalau (teks::panjang(gadai baca req) > 0) {
            metode := situs_metode(gadai baca req)
            jalur := situs_jalur(gadai baca req)
            id_rute := situs_rute_cocok(situs, gadai baca metode, gadai baca jalur)
            kalau (id_rute == r_sehat) {
                k := situs_kirim_json(situs, 200, situs_json_satu("status", "hidup"))
            } kalau tidak {
                kalau (id_rute == r_lobi) {
                    k2 := situs_kirim_json(situs, 200, lobi_json(s, ruangan))
                } kalau tidak {
                    kalau (id_rute == r_beranda) {
                        html := "<!doctype html><html lang=\"id\"><meta charset=\"utf-8\">"
                        html = html + "<title>Arena Anggur Cherry</title><main>"
                        html = html + "<h1>Arena Anggur Cherry</h1>"
                        html = html + "<p>Server multiplayer otoritatif Vue-Lang tick 20 Hz. Lobi di /api/lobi</p></main>"
                        k3 := situs_kirim_html(situs, 200, html)
                    } kalau tidak {
                        k4 := situs_kirim_json(situs, 404, situs_json_satu("eror", "rute tidak ditemukan"))
                    }
                }
            }
        }
        // Tick tetap lalu snapshot delta ke semua pengamat
        langkah := mp_maju(s, sekarang_ms, 5)
        tick_kini := mp_tick_kini(s)
        kalau (langkah > 0 dan tick_kini != tick_terakhir) {
            tick_terakhir = tick_kini
            terkirim := kirim_snapshot_semua(s, kon)
        }
    }
    i = 0
    selama (i < 16) {
        kalau (mem::baca_u64(kon, kon_dasar(i)) >= 0) {
            tutup := kon_tutup(s, kon, i)
        }
        i = i + 1
    }
    ringkas := "MULTIPLAYER_SELESAI tick=" + http_angka_teks(mp_tick_kini(s))
    ringkas = ringkas + " diterima=" + http_angka_teks(mp_stat(s, 0))
    ringkas = ringkas + " ditolak=" + http_angka_teks(mp_stat(s, 1))
    ringkas = ringkas + " curang=" + http_angka_teks(mp_stat(s, 2))
    ringkas = ringkas + " byte_delta=" + http_angka_teks(mp_stat(s, 3))
    ringkas = ringkas + " byte_penuh=" + http_angka_teks(mp_stat(s, 4))
    ringkas = ringkas + " delta=" + http_angka_teks(mp_stat(s, 5))
    ringkas = ringkas + " penuh=" + http_angka_teks(mp_stat(s, 6))
    arus::baris(ringkas)
    arus::kuras()
    b1 := situs_bebas(situs)
    t_srv := jaringan::tutup(srv)
    b2 := mem::bebas(kon, 131072)
    b3 := mp_bebas(s)
    balik 0
}

```

## utama.vu

```vue
// Contoh game multiplayer web Cherry fase 7 sintaks biasa Vue
// full Indo tanpa HTML CSS JavaScript adegan arena anggur kubus
// pemain lain tampil dari snapshot server otoritatif native
// tombol arah mengirim niat gerak saja server yang memutuskan
// posisi kecepatan dan skor anti curang di server.vu
// Batas jujur host peramban fase ini membaca lobi lewat situs
// transport biner TCP teruji klien native klien_simulasi.vu
// jembatan WebSocket peramban pekerjaan berikutnya
masukan <situs>
masukan <cherry>
masukan <profiler>
masukan <arus>

f gerak_kanan() hasil nol {
    situs::keadaan_atur("arah_x", 1000)
    teks::ubah("label_pesan", "Niat gerak kanan dikirim, server memutuskan posisi.")
    arus::baris("gerak kanan")
}

f gerak_kiri() hasil nol {
    situs::keadaan_atur("arah_x", 0 - 1000)
    teks::ubah("label_pesan", "Niat gerak kiri dikirim, server memutuskan posisi.")
    arus::baris("gerak kiri")
}

f tembak_anggur() hasil nol {
    skor := situs::keadaan_ambil("skor") + 1
    situs::keadaan_atur("skor", skor)
    teks::ubah_angka("label_skor", "Skor tembak lokal: ", skor)
    teks::ubah("label_pesan", "Tembak dikirim sebagai tombol, skor resmi dari server.")
}

f ambil_lobi() hasil nol {
    situs::ambil("api/lobi", "label_lobi")
}

halaman::dasar {
    judul = "Arena Anggur Multiplayer Cherry - Vue-Lang"
    renderer = gpu::otomatis
    kualitas = kualitas::otomatis
    resolusi = resolusi::dinamis
}

judul_besar::teks {
    isi = "Arena Anggur Multiplayer"
}

teks::biasa {
    isi = "Dua pemain atau lebih masuk ruangan yang sama. Server native tick 20 Hz memegang posisi dan skor, klien hanya mengirim niat gerak. Snapshot delta dan interpolasi membuat pemain lain bergerak halus."
}

teks::biasa {
    id = "label_skor"
    isi = "Skor tembak lokal: 0"
}

teks::biasa {
    id = "label_pesan"
    isi = "Tekan arah untuk bergerak, rebut zona tengah arena."
}

adegan::dasar {
    id = "adegan_arena"
    lebar = 720
    tinggi = 405
    @klik = tembak_anggur
    kamera::bebas {
        jarak = 8
    }
    kubus::kaca {
        ukuran = 1
        warna = "#a78bfa"
        jumlah = 64
        kolom = 8
    }
}

profiler::dasar {
    aktif = benar
    segar = 15
    target_fps = 60
}

tombol::bulat {
    isi = "Kiri"
    @klik = gerak_kiri
}

tombol::bulat {
    isi = "Kanan"
    @klik = gerak_kanan
}

tombol::bulat {
    isi = "Tembak anggur"
    @klik = tembak_anggur
}

tombol::bulat {
    isi = "Ambil lobi server"
    @klik = ambil_lobi
}

teks::biasa {
    id = "label_lobi"
    isi = "Lobi server belum diambil."
}

fu() hasil angka {
    situs::keadaan_atur("skor", 0)
    situs::keadaan_atur("arah_x", 0)
    cherry::mulai()
    balik 0
}

```

## klien_simulasi.vu

```vue
// Vue Lang - Copyright (C) 2026 Viana Studio (GPL-3.0-only)
// Klien simulasi native multiplayer Cherry fase 7 jalur A
// Sambung TCP biner gabung lobi terima snapshot delta ke cermin
// kirim input niat gerak ack ping ukur posisi otoritatif
// Mode curang mengirim arah liar dan klaim teleport untuk bukti
// server menolaknya
// br jalankan klien_simulasi.vu port nama arah_x jumlah_snapshot curang
masukan <arus>
masukan <teks>
masukan <mem>
masukan <bit>
masukan <jaringan>
masukan <sistem>
masukan <waktu>
masukan "../../stdlib/cherry/multiplayer.vu"

f angka_dari_teks(gadai baca teks_arg: teks, bawaan: angka) hasil angka {
    n := teks::panjang(gadai baca teks_arg)
    neg := 0
    i := 0
    kalau (n > 0 dan teks::byte_di(gadai baca teks_arg, 0) == 45) {
        neg = 1
        i = 1
    }
    kalau (n == 0 atau n > 9) {
        balik bawaan
    }
    v := 0
    selama (i < n) {
        b := teks::byte_di(gadai baca teks_arg, i)
        kalau (b < 48 atau b > 57) {
            balik bawaan
        }
        v = v * 10 + (b - 48)
        i = i + 1
    }
    kalau (neg == 1) {
        balik 0 - v
    }
    balik v
}

f angka_teks(v: angka) hasil teks {
    kalau (v == 0) {
        balik "0"
    }
    neg := 0
    x := v
    kalau (x < 0) {
        neg = 1
        x = 0 - x
    }
    rev := ""
    selama (x > 0) {
        rev = rev + teks::dari_byte(48 + x % 10)
        x = x / 10
    }
    out := ""
    kalau (neg == 1) {
        out = "-"
    }
    i := teks::panjang(gadai baca rev) - 1
    selama (i >= 0) {
        out = out + teks::dari_byte(teks::byte_di(gadai baca rev, i))
        i = i - 1
    }
    balik out
}

fu() hasil angka {
    port := 18107
    nama := "simulasi"
    arah_x := 1000
    target_snapshot := 40
    curang := 0
    kalau (sistem::arg_jumlah() > 1) {
        port = angka_dari_teks(sistem::arg_ambil(1), port)
    }
    kalau (sistem::arg_jumlah() > 2) {
        nama = sistem::arg_ambil(2)
    }
    kalau (sistem::arg_jumlah() > 3) {
        arah_x = angka_dari_teks(sistem::arg_ambil(3), arah_x)
    }
    kalau (sistem::arg_jumlah() > 4) {
        target_snapshot = angka_dari_teks(sistem::arg_ambil(4), target_snapshot)
    }
    kalau (sistem::arg_jumlah() > 5) {
        curang = angka_dari_teks(sistem::arg_ambil(5), 0)
    }
    ip := 127 * 16777216 + 1
    fd := jaringan::sambung(ip, port)
    kalau (fd < 0) {
        arus::baris("KLIEN_GAGAL sambung port=" + angka_teks(port))
        balik 1
    }
    kirim_gabung := jaringan::kirim(fd, mp_bingkai(mp_paket_gabung(0, gadai baca nama)))
    kotak := mem::alok(64)
    buf := ""
    id_saya := 0 - 1
    ruangan := 0
    cermin := 0
    sudah_mulai := 0
    seq := 0
    snapshot := 0
    delta := 0
    penuh := 0
    tolak := 0
    pong := 0
    kosong := 0
    mulai_ms := waktu::sekarang_ns() / 1000000
    selama (snapshot < target_snapshot dan kosong < 20) {
        siap := jaringan::tunggu_siap(fd, 500)
        kalau (siap <= 0) {
            kosong = kosong + 1
        } kalau tidak {
            potongan := jaringan::baca(fd)
            kalau (teks::panjang(gadai baca potongan) == 0) {
                kosong = 20
            } kalau tidak {
                kosong = 0
                buf = buf + potongan
                lanjut := 1
                selama (lanjut == 1) {
                    pj := mp_bingkai_panjang(gadai baca buf)
                    kalau (pj <= 0) {
                        lanjut = 0
                    } kalau tidak {
                        paket := mp_bingkai_ambil(gadai baca buf)
                        buf = teks::potong(gadai baca buf, 2 + pj, teks::panjang(gadai baca buf))
                        kalau (mp_paket_kepala(gadai baca paket, kotak) == 0) {
                            jenis := mem::baca_u64(kotak, 0)
                            kalau (jenis == 11) {
                                kalau (mp_baca_varint(gadai baca paket, 16, kotak) == 0) {
                                    id_saya = mem::baca_u64(kotak, 0)
                                    cermin = mp_klien_buat(20, id_saya, ruangan)
                                    arus::baris("KLIEN_SAMBUTAN nama=" + nama + " id=" + angka_teks(id_saya))
                                    arus::kuras()
                                }
                            }
                            kalau (jenis == 12) {
                                sudah_mulai = 1
                                arus::baris("KLIEN_MULAI nama=" + nama)
                                arus::kuras()
                            }
                            kalau (jenis == 9) {
                                tolak = tolak + 1
                            }
                            kalau (jenis == 6) {
                                pong = pong + 1
                            }
                            kalau (jenis == 3 atau jenis == 4) {
                                sudah_mulai = 1
                                kalau (jenis == 3) {
                                    penuh = penuh + 1
                                } kalau tidak {
                                    delta = delta + 1
                                }
                                kalau (cermin != 0) {
                                    hasil_terap := mp_klien_terapkan(cermin, gadai baca paket)
                                    kalau (hasil_terap == 0) {
                                        snapshot = snapshot + 1
                                        ack := jaringan::kirim(fd, mp_bingkai(mp_paket_ack(ruangan, id_saya, mp_klien_tick(cermin))))
                                        seq = seq + 1
                                        kalau (curang == 1 dan seq <= 6) {
                                            jahat := jaringan::kirim(fd, mp_bingkai(mp_paket_input(ruangan, id_saya, seq, mp_klien_tick(cermin), 5000, 0, 0, 99000, 99000)))
                                        } kalau tidak {
                                            tombol := 0
                                            kalau (seq % 15 == 0) {
                                                tombol = 1
                                            }
                                            masuk := jaringan::kirim(fd, mp_bingkai(mp_paket_input(ruangan, id_saya, seq, mp_klien_tick(cermin), arah_x, 0, tombol, 0 - 1, 0 - 1)))
                                        }
                                        kalau (seq % 20 == 0) {
                                            sekarang := waktu::sekarang_ns() / 1000000 - mulai_ms
                                            ping := jaringan::kirim(fd, mp_bingkai(mp_paket_ping(ruangan, id_saya, sekarang)))
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    x_saya := 0 - 1
    y_saya := 0 - 1
    skor_saya := 0 - 1
    tick_akhir := 0 - 1
    kalau (cermin != 0) {
        x_saya = mp_klien_entitas_nilai(cermin, id_saya, 0)
        y_saya = mp_klien_entitas_nilai(cermin, id_saya, 1)
        skor_saya = mp_klien_entitas_nilai(cermin, id_saya, 4)
        tick_akhir = mp_klien_tick(cermin)
    }
    arus::baris("KLIEN_SELESAI nama=" + nama + " id=" + angka_teks(id_saya) + " snapshot=" + angka_teks(snapshot) + " penuh=" + angka_teks(penuh) + " delta=" + angka_teks(delta) + " tolak=" + angka_teks(tolak) + " pong=" + angka_teks(pong) + " tick=" + angka_teks(tick_akhir) + " x=" + angka_teks(x_saya) + " y=" + angka_teks(y_saya) + " skor=" + angka_teks(skor_saya))
    arus::kuras()
    keluar := jaringan::kirim(fd, mp_bingkai(mp_paket_keluar(ruangan, id_saya)))
    t := jaringan::tutup(fd)
    kalau (cermin != 0) {
        bc := mp_klien_bebas(cermin)
    }
    bk := mem::bebas(kotak, 64)
    kalau (snapshot >= target_snapshot) {
        balik 0
    }
    balik 1
}

```

## benchmark jalur A

```vue
# Cherry Fase 7 Jalur A — Server Multiplayer Otoritatif

Salinan `vue-lang-cherry-fase7-a` dari baseline `vue-lang-cherry-fase6`
(baseline tidak diubah). Native `.vu` semua, tepat satu `install.sh`
(tidak diubah), Python 0 di pohon. Tidak push, tidak package.

## Yang dibangun

- `stdlib/cherry/multiplayer.vu` — inti otoritatif murni logika
  (deterministik, satuan milli): ruangan/lobi (8 ruangan, maks 16
  pemain/ruangan, 64 total), tick tetap 1–60 Hz dengan akumulator
  anti-spiral, input niat gerak tervalidasi server, snapshot delta
  per pengamat, protokol biner ringkas, detak jantung/timeout,
  ack/RTT, klien cermin interpolasi/ekstrapolasi terbatas 250 ms,
  prediksi lokal + rekonsiliasi putar-ulang input belum diakui.
  Perify sesuai-perlu: pegangan dialok hanya saat `mp_buat`, slot
  ruangan/pemain malas aktif, baseline malas pada snapshot pertama,
  delta hanya field berubah, interpolasi hanya saat disampel;
  ajaib+generasi, bebas-ganda ditolak, semua API fail-closed.
- `contoh/game_multiplayer_web/server.vu` — server native di atas
  modul `jaringan` (TCP biner game, poll bergiliran, tick 20 Hz,
  snapshot delta tiap tick) + modul `situs` (HTTP `/`, `/api/sehat`,
  `/api/lobi`) dalam satu proses. Anti-menyamar: paket wajib mengaku
  id pemain milik koneksinya.
- `contoh/game_multiplayer_web/klien_simulasi.vu` — klien native
  simulasi (gabung, snapshot ke cermin, input, ack, ping; mode
  curang untuk bukti penolakan).
- `contoh/game_multiplayer_web/utama.vu` — contoh game web sintaks
  biasa Vue full Indo (`masukan <situs> <cherry>`, adegan, tombol
  arah/tembak/lobi). Lolos `vue-format --cek`.
- `uji/tes_cherry_multiplayer_fase7.vu` — 62 cek dalam proses.
- `benchmark/cherry-fase7a/bench_multi.vu` + `hasil.csv`.

## Protokol biner

Kepala 16 byte (`VM`, versi, jenis, ruangan, pemain, seq u32LE,
tick u32LE, panjang payload u16LE) + payload varint LEB128/zigzag
+ checksum 1 byte; bingkai TCP awalan panjang u16LE. Jenis: gabung,
input, snapshot penuh, snapshot delta, ping, pong, ack, keluar,
tolak, lobi, sambutan, mulai. Delta: patokan tick baseline, entri
`id+mask+beda zigzag` (bit baru = absolut), daftar entitas hilang.
Snapshot penuh dipaksa saat baseline belum sah, ack basi >64 tick,
atau sinkron ulang tiap 100 tick. Baseline = terakhir terkirim,
sah karena TCP andal berurutan; ack dipakai deteksi basi + seq
input terakhir di kepala snapshot untuk rekonsiliasi klien.

## Anti-cheat dasar (server memegang kebenaran)

Klien hanya mengirim niat arah −1000..1000 + tombol + klaim posisi
opsional. Ditolak: komponen arah/tombol liar (−3), klaim teleport
di luar toleransi 3 langkah tick + 2000 milli (−4, klaim tidak
pernah dipakai sebagai posisi), seq replay/duplikat (−2), banjir
>8 input/tick (−5), ruangan belum main (−6), pemain dikeluarkan
(−7), menyamar id lain (−8 di transport). Diagonal dinormalisasi
magnitudo jadi tidak lebih cepat. Tiga pelanggaran → dikeluarkan.
Kecepatan, posisi, skor (tembak cooldown 10 tick, zona tengah)
dihitung server saja.

## Uji

- Dalam proses: `TES_CHERRY_MULTIPLAYER_FASE7:ok` (62/62) — 3 klien
  simulasi, gerak persis 300 milli/tick, delta lebih kecil dari
  penuh dan hasil cermin persis server, interpolasi tengah langkah,
  ekstrapolasi + batas 250 ms, arah liar/teleport/replay/banjir
  ditolak, dikeluarkan setelah 3 pelanggaran, diagonal ternormalisasi,
  bingkai putaran, magic/checksum rusak ditolak, prediksi +
  rekonsiliasi koreksi 100 milli mereda, timeout pemain diam,
  entitas hilang dari cermin, akumulator + batas spiral, RTT,
  ruangan penuh, bebas-ganda ditolak.
- Soket nyata (server hasil `br bangun`, Perify profil ketat lolos):
  2 klien masing-masing 40 snapshot (3 penuh + 37 delta), pong
  ping, skor server 1, lobi HTTP `keadaan:1 pemain:2`; klien curang
  ditolak 3× kode −3 lalu dikeluarkan server. Statistik akhir
  server: tick 200, diterima 80, ditolak 3, curang 3,
  byte delta 2296/76 paket (30,2 B), penuh 349/7 (49,9 B).
- `br bangun` contoh: Perify profil ketat lolos.

## Benchmark (x86_64 host bersama, terbaik 5 putaran selang-seling, 60 tick)

Semua pemain bergerak tiap tick; snapshot/respons untuk semua
pengamat. Pembanding fase 6: keadaan penuh JSON per pengamat
dibangun `situs_respons_ka` seperti respons HTTP situs biasa
(bukan ukur ulang req/s situs fase 1: 14.959 req/s keep-alive c50).

| Pemain | Tick saja | Tick+delta | Tick+penuh | Tick+JSON situs fase6 | Byte/tick delta | Byte/tick JSON |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 0,8 µs | 9,3 µs | 12,6 µs | 27,5 µs | 63 | 621 |
| 8 | 2,0 µs | 74,4 µs | 128,2 µs | 321,0 µs | 542 | 5.294 |
| 16 | 3,6 µs | 393,8 µs | 1.571,5 µs | 3.790,5 µs | 1.852 | 18.172 |

16 pemain: delta 9,6× lebih cepat dan 9,8× lebih kecil dari jalur
JSON situs fase 6; 116 B/pengamat/tick (2,3 KB/s per klien pada
20 Hz). Tick+delta 0,39 ms dari anggaran tick 50 ms (0,8%).
Optimasi selama fase ini: tabel anggota ruangan O(1) mengganti
pindai 64 slot per posisi per pengamat dan encode snapshot ke
buffer mem + konversi teks chunked: delta 16 pemain 626 µs →
394 µs pada host yang sama (run awal vs akhir, derau host besar).

## Batas jujur

- Transport game TCP biner teruji klien native; peramban tidak bisa
  TCP mentah, jadi contoh web membaca lobi lewat `situs` dan
  jembatan WebSocket browser adalah pekerjaan berikutnya. Belum
  teruji browser hidup, HP, Termux/ARM64 asli.
- Server contoh satu utas poll bergiliran; klien HTTP lambat dapat
  menahan putaran sampai batas baca `situs`. Belum ada TLS/UDP,
  matchmaking, persistensi, atau anti-cheat lanjutan (aimbot,
  wallhack, lag-switch) — baru batas kecepatan/posisi/seq/banjir.
- Temuan pra-ada runtime: arena teks concat bertumbuh terbatas
  (segfault setelah ~10⁸–10⁹ byte alokasi concat kumulatif, juga
  menimpa jalur respons `situs` fase 6). Snapshot chunked
  memangkas alokasi ~5×, tetapi server berumur panjang tetap
  butuh `jaringan::kirim_mem`/`teks::dari_mem` di compiler agar
  jalur panas bebas teks. Belum dikerjakan di jalur ini.
- Baseline delta mengandalkan TCP andal; transport UDP kelak wajib
  baseline per-ack dengan riwayat tick.

```

## benchmark jalur B

```vue
# Cherry fase 7 jalur B — optimasi batch/JSON/gambar

Salinan `vue-lang-cherry-fase7-b` dari baseline `vue-lang-cherry-fase6`
(baseline tidak diubah; diff hanya tiga berkas sumber native `.vu` di
bawah plus folder benchmark ini). Tidak push, tidak Zip. Pembanding
PIL/Node hanya alat ukur eksternal di `/tmp`, Python 0 di pohon.
Perify dan Smart On-Demand tidak diubah: batch hanya diterbitkan
untuk adegan, modul skalar `-tanpa-simd.wasm` terpisah tetap dipilih
host lewat deteksi SIMD, build WASM melaporkan `Perify situs: bersih`.

Berkas berubah:

- `cherry-fase0/b-wasm-situs/wasm-situs.vu` — batch SIMD gelung 64
  (16 va, slot 30–37, langkah 2485, duplikasi w 256 byte), batch
  skalar tanpa SIMD buka gulung 16 instance. Hasil sudut f32 persis
  sama (cek jumlah identik 0/1/5/31/32/33/63/64/65/99/100/1000/
  5000/99990/100000, SIMD dan skalar).
- `stdlib/data/json_cepat.vu` — dispatch daun objek dirampingkan
  (wadah/spasi rekursi, selain itu daun), cek kunci satu karakter
  tanpa cabang redundan, teks anggota pendek 1–3 byte cek langsung
  sebelum SWAR, anak pertama wadah ditulis sebelum gelung, bendera
  `daun_selesai` dibuang, penulis gelung hitung anak (daun maju satu
  simpul tape tanpa muat saudara, koma sesudah anggota ditimpa tutup).
- `stdlib/gambar/gambar_cepat.vu` — inflate simbol ≥256 panjang kode
  disimpan +16 sehingga gelung literal cukup uji `pj > 9` (tanpa
  `and 256` per literal), topeng Paeth `x * 65535` menjadi
  `(x << 16) - x`.

Dicoba dan dicabut karena lebih lambat/netral terukur: resize umum
muat pasangan piksel satu u64 (0,955×), resize setengah buka gulung
4 piksel (0,995×), tabel Huffman entri u16 emulasi baca u32+and
(decode 0,985×; `mem::baca_u16` tidak dikenal compiler jalur ini).
Resize/blur/encode karena itu praktis sama dengan fase 6 dan tidak
diklaim lebih cepat.

## Metode dan batas jujur

Host x86_64 bersama, agen paralel, load berubah antarwaktu (angka
absolut sesi ini jauh lebih cepat dari laporan fase 6 untuk beban
yang sama). Bukti sah A/B fase 6 vs fase 7b sesi sama: urutan
selang-seling dibalik, pin satu CPU `taskset -c 2`, median 5 putaran
dari terbaik-internal tiap bench (batch: median 9 putaran Node,
terbaik dari 5 pengulangan per putaran). Fixture eksternal di
`/tmp/f7b/sementara/f6b/fixture/`: PNG RGBA 1024×1024 gradien butir
hash rumus `isi_gambar` disimpan PIL bawaan, persis 2.512.160 byte
sama ukuran fixture fase 6; JSON larik 20.000 objek kunci a–l,
2.373.152 byte, 260.001 simpul (pola mirip fase 6, isi tidak persis,
jadi rasio A/B dan vs Node sah, absolut antar sesi tidak).
Kesetaraan kerja tidak persis: batch CPU update/host bukan raster
GPU penuh; tape JSON nol-salin vs objek JS Node; resize titik Vue vs
kernel PIL; PNG stored Vue vs PNG PIL.

## Hasil (median A/B sesi sama, lihat hasil.csv)

Batch SIMD 5k/20k/100k: 0,00181/0,00632/0,03033 ms menjadi
0,00181/0,00632/0,03026 ms (1,00/1,00/1,00× fase 6, netral).
Skalar tanpa SIMD: 0,00749/0,02897/0,14346 menjadi
0,00710/0,02744/0,13659 ms (1,06/1,06/1,05×). Terhadap Three CPU
tersirat laporan fase 4 (0,585/2,465/12,404 ms, tidak diukur ulang):
SIMD sekitar 323/390/410×, skalar sekitar 82/90/91×. Gerbang Cherry
10× lulus jauh untuk CPU update, termasuk browser non-SIMD.

JSON µs: parse 15447 menjadi 14826 (1,04×), parse+tulis 21054
menjadi 20354 (1,03×), tulis saja 5559 menjadi 5272 (1,05×), parse
teks 21892 menjadi 21033 (1,04×). Terhadap Node sesi sama (parse
21937, parse+stringify 36268, stringify 17044 µs): parse 1,48×,
parse+tulis 1,78×, tulis 3,23×. Gerbang 5× JSON BELUM lulus.

Gambar µs: resize 512 2665 menjadi 2667 (1,00×), resize 640 8701
menjadi 8720 (1,00×), blur r8 18299 menjadi 18285 (1,00×), blur r32
18590 menjadi 18742 (0,99×), sandi PNG stored 12676 menjadi 12705
(1,00×), buka PNG 51722 menjadi 51755 (1,00×; putaran terbaik
51108 vs 51261 dan A/B 3 putaran sebelumnya 1,01×, jadi decode
netral sampai sedikit lebih cepat, tidak diklaim besar). Terhadap
PIL sesi sama: resize 512 5,38× (14353 µs, gerbang 5× lulus untuk
operasi ini sesi ini), resize 640 2,41× (20979), blur r8 1,89×
(34534), blur r32 1,83× (34255), sandi stored 4,89× (62106; berkas
stored Vue 4.195.716 byte vs PIL stored 4.196.804), buka PNG 1,01×
(52250, setara PIL sesi ini, membaik dari 0,70× laporan fase 6
tetapi angka absolut antar sesi tidak sebanding). Gerbang 5× gambar
secara keseluruhan BELUM lulus dan tidak diklaim lulus.

## Kebenaran

Lulus semua (gagal 0): `uji_fase7b`, `uji_json_cepat`,
`uji_gambar_cepat`, `uji_kebenaran_fase1` (unfilter filter 0–4
persis, PNG putaran persis, CRC32 baku, buka PNG PIL 1024 persis
jumlah 665001438), `tes_modul_json`, `tes_cherry_render3d`,
`tes_cherry_ecs_aset2d`, `tes_cherry_impor_model`,
`tes_cherry_tier_efek`, `tes_cherry_sinar`, `tes_cherry_fase4b`.
Cek jumlah piksel/simpul/byte keluaran identik fase 6 dan fase 7b di
semua putaran A/B. WASM contoh game3d_web: SIMD 6070 byte (fase 6
5354), skalar 5157 byte (fase 6 4611), ekspor batch sama, hasil
sudut persis sama.

Belum teruji: browser hidup WebGPU/WebGL2, mesin non-SIMD asli,
Termux/Android asli Gagahs, raster GPU penuh. Itu batas uji sesi ini.

## Cara uji

```sh
bin/br-x86_64 jalankan benchmark/cherry-fase7b/uji_fase7b.vu
bin/br-x86_64 jalankan benchmark/cherry-fase7b/bench_json.vu
bin/br-x86_64 jalankan benchmark/cherry-fase7b/bench_gambar.vu
bin/br-x86_64 jalankan benchmark/cherry-fase7b/bench_png_buka.vu
bin/br-x86_64 jalankan cherry-fase0/b-wasm-situs/wasm-situs.vu \
  contoh/game3d_web/utama.vu hasil.wasm hasil.html
```

Bench JSON/PNG memerlukan fixture eksternal di
`sementara/f6b/fixture/` relatif direktori kerja seperti dijelaskan
di atas.

```

## Laporan uji browser jalur C

# Cherry fase 7 jalur C — uji web langsung (2026-12-31)

Salinan `vue-lang-cherry-fase7-c/` dari baseline
`vue-lang-cherry-fase6/` (sudah gabungan paritas fase 6 A +
perbaikan browser fase 6 C). Contoh `game_tier_cherry`
tahap 0–8 + `game3d_web` tahap 8 dibangkitkan ulang dari
`utama.vu` oleh generator native
`cherry-fase0/b-wasm-situs/wasm-situs.vu` (Perify situs
bersih, on-demand per tahap), disajikan `server.vu` native
modul `situs` port 18097, dibuka Chrome headless asli
`/opt/meta-chromium/chrome` 158.0.8127.123 lewat CDP.
Driver uji eksternal `sementara/f7_cdp.py` (+ `f7_edge.py`,
`f7_multi.py`, `f7_gpu_probe.py`; bukan sumber Vue-Lang),
hasil mentah `sementara/f7-hasil-*.json`, screenshot
`~/workspace/your_files/Cherry-Fase7-Browser-*.png`
(21 berkas). `periksa-web.vu` lulus sesudah tiap
pembangkitan ulang: tier 40 cek, game3d 35 cek.

## Batas jujur lingkungan Chrome ini

- Navigasi langsung ke 127.0.0.1 masih diblokir
  `ERR_BLOCKED_BY_LOCAL_NETWORK_ACCESS_CHECKS` (dicoba lagi
  fase ini). Request `cherry.test` diteruskan intercept CDP
  `Fetch` ke server native yang sama dan respons dipenuhi
  apa adanya; transport browser↔server bukan TCP langsung,
  isi dan rendering asli. Policy WebGL sempit satu domain
  uji `sementara/f7-policy.txt`.
- Server native diverifikasi curl langsung: `GET /?tahap=8`
  200 `text/html` 81657 B, `/utama.wasm` 200
  `application/wasm` 5745 B magic `0061736d`,
  `/utama-tanpa-simd.wasm` 5002 B, `/api/sehat` hidup,
  `/api/skor` 200, rute asing 404 JSON.
- **Backend yang benar-benar tampil: CPU di semua tahap dan
  semua varian** (swiftshader+WebGPU, vulkan swiftshader,
  webgl2 dipaksa tanpa `navigator.gpu`, game3d). Di origin
  aman `navigator.gpu` ada tetapi `requestAdapter()` kosong;
  `getContext('webgl2')`/`webgl` null di semua flag yang
  dicoba (swiftshader, vulkan, egl, gl-egl, in-process-gpu);
  tidak ada `/dev/dri`. Fallback berlabel jujur di console,
  `#uji`, `#lapisan`, profiler:
  `diminta otomatis aktual cpu fallback webgpu: adapter
  kosong | webgl2: konteks webgl2 kosong | renderer: semua
  GPU gagal lanjut CPU berlabel`. Matriks paritas fase 6
  terbit 9 tahap. Shader/draw GPU **belum teruji hidup** —
  bukan lulus, GPU-nya tidak ada di VM ini. FPS headless CPU
  jujur ~1,8–4, draw maks 2320, kanvas 648x365 skala 0,90
  turun 540x304 skala 0,75.

## Hasil tahap 0–8 (sesudah perbaikan)

Semua tahap `#galat` kosong `display:none`, nol console
error/exception/net-gagal. `#uji` lulus: wasm-magic-validate
5745 B, instantiate, clearColor, segitiga, kubus PBR GGX
CPU, instancing 2000, culling terlihat 832 terpotong 1168,
LOD 320/504/8, tekstur + bayangan kontak (dilabeli bukan
shadow-map), fisika/animasi, tier kuat→menengah→lemah
`ubahTier#2` skala 0,90→0,75 `ubahSkala#1`, efek
bloom/hdr/ao/taa/ssr jalan CPU pendekatan 2D + toggle
`__efekToggle('bloom')` mati→hidup, sinar fallback CPU
adaptif turun sampai 32x18 pantulan 1 sampel 1.
Interaksi CDP tahap 5: klik Skor 0→1 "Kena!", seret
"Adegan diseret." skor tetap 1, cubit dua jari "Adegan
dicubit.", roda tidak mengubah label. Tombol Tembak×2 →
Skor 2, Mulai ulang → 0, Ambil skor server (×2 cepat juga)
→ `Skor tertinggi server: 100`. `game3d_web` tahap 8 pola
sama lulus (wasm 5354 B). Resize 900→500 saat jalan: kanvas
tetap gambar, tanpa overflow horizontal.

## Multiplayer: belum ada

Tidak ada tahap/modul multiplayer di host fase 6/7 ini.
Uji dua tab bersamaan tahap 5: klik kanvas tab 1 membuat
Skor tab 1 = 1, tab 2 tetap 0 — tidak ada sinkronisasi
keadaan. Kedua tab hanya bisa membaca `/api/skor` statis
yang sama dari server native. Jadi multiplayer game
**belum teruji karena belum ada**, bukan lulus.
(`contoh/ws_chat` WebSocket native ada di pohon tetapi
bukan bagian host Cherry dan tidak diuji jalur ini.)

## Bug host ketemu di browser hidup, diperbaiki

Semua di generator `cherry-fase0/b-wasm-situs/wasm-situs.vu`
(sumber tetap Vue native/Perify/on-demand; HTML/JS hanya
hasil generate) kecuali nomor 5 di `server.vu` contoh:

1. Profiler `white-space:pre` tanpa wrap: teks 1104 px di
   kotak 450 px terpotong kanan di desktop, dan di mobile
   390 px kotak keluar layar kiri (x=-21,8). Kini
   `pre-wrap` + `overflow-wrap:anywhere` + `box-sizing` +
   `max-width:min(430px,calc(100vw - 24px))` +
   `max-height:42vh`. Terbukti mobile x=19 w=340
   scrollWidth=clientWidth=338.
2. Lapisan tahap 7–8 menelan layar mobile (tinggi 583 px
   menutupi kanvas + tombol). Kini `max-height:46vh` +
   `overflow:auto` + lebar `calc(100vw - 24px)`; terbukti
   tinggi 388 px di 390x844, isi bisa digeser. Masih overlay
   debug di atas halaman (sengaja).
3. `?tahap=abc` dan `?tahap=` jatuh ke tahap 0 padahal
   tanpa parameter bawaan tahap 8 (`parseInt(q)||0`). Kini
   nilai tidak valid kembali ke `TAHAP_BAWAAN`; 99→8,
   -1→0 tetap di-clamp. Terbukti abc/kosong→8.
4. Histogram profiler ember 32 µs × 1024 jenuh di 32,8 ms:
   p50/p95/p99 bingkai semua tampil 32,8 ms saat FPS
   sebenarnya ~2,5. Kini lebar ember per jenis: bingkai
   512 µs (maks 524 ms), CPU/GPU tetap 32 µs. Terbukti
   p50 bingkai 383–433 ms jujur; p95 masih bisa jenuh di
   524,0 ms pada bingkai >524 ms dan CPU p95 jenuh 32,8 ms
   — batas histogram, dicatat apa adanya.
5. `server.vu` contoh berhenti sesudah idle ~20 detik
   (catatan terbuka fase 6 C): manusia membaca halaman
   >20 detik lalu klik ambil skor kena koneksi mati.
   `idle < 40` → `idle < 2400` (20 menit) di 8 `server.vu`
   contoh Cherry/game. Terbukti tanpa ping: sesudah 25
   detik idle `/api/skor` tetap 200. `contoh/web_vue`
   tidak diubah (pola layani<20 sendiri).

## Berkas berubah

- `cherry-fase0/b-wasm-situs/wasm-situs.vu` (perbaikan 1–4).
- `contoh/*/server.vu` 8 berkas (perbaikan 5; komentar di
  tier + game3d_web).
- Hasil bangkit ulang: `contoh/game_tier_cherry/hasil-web/`
  (`index.html` 81657 B, `utama.wasm` 5745 B, skalar
  5002 B) dan `contoh/game3d_web/hasil-web/` (`index.html`
  81644 B, `utama.wasm` 5354 B, skalar 4611 B). `index.html`
  hasil generate tidak disimpan di pohon resmi.
- Laporan ini; alat/bukti uji di `sementara/f7_*` +
  screenshot `your_files/Cherry-Fase7-Browser-*.png`.
- Belum push, belum Zip. WebGPU/WebGL2/HP asli/Termux
  belum teruji; multiplayer belum ada.
