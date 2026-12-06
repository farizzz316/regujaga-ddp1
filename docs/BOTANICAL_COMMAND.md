# Botanical Command · Immersive Edition

Versi ini memakai Antigravity sebagai acuan desain serta commit `8b819bc` di `main` sebagai dasar kode. ZIP Codex memuat 187 berkas yang sama dengan revisi tersebut setelah normalisasi akhir baris. ZIP Antigravity memuat 177 berkas, termasuk basis data lokal yang dikecualikan dari integrasi dan pengujian. Cabang pengembangan memadukan komponen pada tingkat route, templat dan interaksi. Perbandingan tidak memakai data peserta. [Baseline GitHub](https://github.com/farizzz316/regujaga-ddp1/tree/8b819bc46ef89810ea139f5e74f557b096f48480)

![Pusat operasi dengan enam dari sepuluh posisi terisi](ui/botanical/dashboard-final.webp)

## Perbandingan sepuluh keadaan

Buka gambar pada setiap baris untuk memperbesar. Kolom gambar berurutan dari kiri ke kanan adalah Antigravity, Codex, dan hasil integrasi. Seluruh render memakai Keterampilan Langka, delapan relawan, seed 42, dan SQLite sementara. Lebar desktop 1440 × 900, ponsel 390 × 844. Panduan Antigravity berada di halaman acara. Dua versi lainnya menyediakan route panduan tersendiri. Tangkapan layar memakai mode Minimal agar angka dan tampilan stabil. Rekaman memperlihatkan interaksi dengan gerak aktif. [Rekaman browser](ui/botanical/demonstrasi.webm)

| Tampilan | Antigravity | Codex | Botanical Command |
|---|---|---|---|
| [Panduan](ui/botanical/welcome.webp) | Kanvas topologi dan headline yang menjanjikan operasi tanpa celah | Contoh shift dalam komposisi biru gelap | Pertanyaan satu absensi, ilustrasi daun dan pilihan menghitung tiga keadaan aktual. GET awal tidak memanggil generator demo. |
| [Dashboard](ui/botanical/dashboard.webp) | Cincin dan arahan operasional | Indeks posisi dan tautan sesi | Cincin, jumlah, indeks kursi dan tautan jam dapat dibaca bersama. Kartu posisi kritis membuka daftar terfilter. |
| [Relawan](ui/botanical/volunteers.webp) | Tabel dan pilihan massal | Pencarian, profil dan rincian beban | Pola tabel dipertahankan. Fokus keyboard, pilihan massal dan edit tetap melalui formulir server. |
| [Papan jadwal](ui/botanical/board.webp) | Blok berukuran menurut menit dan tooltip | Sesi, status, pencarian dan konteks tautan | Batas mulai dan selesai dapat digabung dengan filter yang ada. Detail dan perubahan penempatan membawa konteks kembali ke papan. |
| [Pemulihan](ui/botanical/recovery.webp) | Simpul dan komponen serah terima | Perbandingan dua usulan dan rincian dampak | Tiga keadaan tiap kursi memperlihatkan siapa yang bertugas pada setiap tahap. Seluruh perubahan usulan tetap memerlukan persetujuan. |
| [Ketahanan N−1](ui/botanical/resilience.webp) | Distribusi hasil dan tabel | Sorotan skenario terendah mengarah ke uji cadangan | Pemilih skenario membuka bukti per relawan, termasuk baris yang sebelumnya disembunyikan filter. Tabel tetap mencakup semua orang. |
| [Perencanaan cadangan](ui/botanical/reserves.webp) | Hasil kontrafaktual per profil | Dua hasil dan batas bukti minimum | Kritis terisi ditampilkan berdampingan dengan penyebut serta keterampilan dan interval profil terpilih. |
| [Bottleneck](ui/botanical/graph.webp) | Sisi graf tersorot saat diarahkan dan difokuskan | Pemilih kursi eksplisit | Pilihan menetap setelah penunjuk pergi. Graf, dropdown dan tabel memakai ID kursi yang sama. |
| [Optimization Lab](ui/botanical/lab.webp) | Benchmark dan langkah manual | Putar dan jeda jejak aktual | Tempo baca bisa diganti. MRV, LCV, pemangkasan dan incumbent mengikuti catatan yang benar-benar dihasilkan pada revisi acara. |
| [Dashboard seluler](ui/botanical/mobile.webp) | Navigasi drawer dalam tema hijau | Menu cadangan saat JS mati | Drawer, fokus kembali, pembacaan angka dan indeks kursi tersedia. Menu HTML juga tersedia bila modul gagal dimuat. |

## Tiga putaran pemeriksaan

1. **Struktur.** Kedua arsip dijalankan sebelum integrasi. Cincin cakupan dan graf Antigravity dipertahankan. Judul yang menjanjikan operasi tanpa celah diganti dengan pertanyaan yang jawabannya bisa diuji. Contoh dihitung hanya setelah dipilih.
2. **Interaksi.** Pengujian browser menelusuri jam → kursi → papan, pemilihan simpul, tempo jejak, pratinjau pemulihan, dan perubahan preferensi gerak saat halaman terbuka. Fokus drawer melewati tombol yang dinonaktifkan oleh preferensi sistem. Navigasi cadangan juga berfungsi saat modul diblokir.
3. **Penyelesaian.** Pratinjau perubahan menjadi tiga keadaan berlabel. Batas waktu diuji pada titik akhir shift. Audit yang bertepatan dengan build mendeteksi dua permintaan chunk 404. Build kini menulis chunk lengkap sebelum mengganti modul pemakainya. Audit ulang menghasilkan nol kesalahan pemuatan dan nol error JavaScript. [Hasil dan prosedur](MOTION_QA_REPORT.md)

## Penilaian dan batas

Identitas, komposisi dan tipografi dapat dibandingkan pada galeri. Bukti interaksi ada pada rekaman serta assertion browser. Data jadwal, matching, hasil pemulihan dan pembatasan waktu tetap menjadi tanggung jawab Python. Klik langkah pada replay menelusuri selisih keadaan per kursi. Urutan replay tidak menyatakan solver menemukan rantai pengganti terpendek. Uji N−1 tetap membedakan ada saksi, kekurangan terbukti, belum pasti dan belum diuji.

Pada host uji, median LCP dan ukuran aset awal edisi ini lebih besar daripada kedua baseline. Tabel dan aksi utama tetap tersedia dari HTML. Pemisahan modul membatasi GSAP dan Lenis pada halaman ekspresif. Solusi tidak menambahkan React, WebGL atau layanan eksternal ke jalur runtime. [Angka pengukuran](MOTION_QA_REPORT.md)

Pengujian browser otomatis mencakup Chromium dan emulasi viewport. Safari, Firefox, pembaca layar fisik, INP lapangan serta dampak pada waktu kerja koordinator belum diverifikasi. Skor estetika dan manfaat lapangan memerlukan penilaian pengguna. [Lembar validasi kelompok](VALIDASI_PENGGUNA.md)
