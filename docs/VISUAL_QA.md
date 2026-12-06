# Bukti visual dan pengujian antarmuka

Putaran Botanical Command membandingkan sepuluh keadaan pada tiga versi dengan fixture dan viewport yang sama. [Galeri dan hasil terbaru](BOTANICAL_COMMAND.md)

## Arsip pengujian sebelumnya

Audit iterasi V3 meliputi panduan opsional dan seluruh workspace. [Verifikasi antarmuka V3](VERIFIKASI_ANTARMUKA_V3.md)


Baseline memakai `a6bef8b`. Seluruh gambar di bawah adalah tangkapan Chromium dari aplikasi Flask, dengan SQLite sementara, dataset *Keterampilan Langka*, 8 relawan dan seed 42. Untuk membandingkan dua tampilan, buka gambar dari baris yang sama pada skala 100%. Nama dan angka dalam gambar berasal dari data sintetis. Gambar Figma tersedia terpisah di [referensi desain](DESIGN_REFERENCES.md).

| Pengamatan | Sebelum | Sesudah |
|---|---|---|
| Pusat operasi, 1440 × 900. Cakupan 6/10 dan tindakan untuk empat kursi kosong kini berdampingan. | [Dashboard awal](ui/dashboard-desktop-before.webp) | [Dashboard baru](ui/dashboard-desktop-after.webp) |
| Pusat operasi, 360 × 800. Tindakan dan penyebut rasio tetap dapat dibaca. Pemilih sesi/divisi dapat turun satu baris. | [Ponsel awal](ui/dashboard-mobile-before.webp) | [Ponsel baru](ui/dashboard-mobile-after.webp) |
| Papan jadwal. Nama posisi menetap di sisi kiri saat digeser. Panjang dan posisi blok mengikuti menit shift. | [Linimasa awal](ui/timeline-before.webp) | [Linimasa baru](ui/timeline-after.webp) |
| Matriks. Tiga kursi berbagi satu interpreter. Diagram menghubungkan kursi dengan kandidat, dan tabel menjelaskan sisi mana yang dipasangkan. | [Bukti awal](ui/matching-before.webp) | [Graf dan tabel](ui/matching-after.webp) |
| N−1. Tujuh absensi memiliki jadwal pemulihan yang memenuhi target. Satu memiliki kekurangan terbukti. Risiko tersebut menempati baris pertama. | [Hasil awal](ui/resilience-before.webp) | [Hasil dan filter](ui/resilience-after.webp) |
| Pembatalan Nara. Dua usulan dapat mengisi 7/10 posisi. Koordinator bisa membandingkan jumlah perpindahan dan beban sebelum menyetujui. | [Perbandingan awal](ui/recovery-before.webp) | [Dua usulan](ui/recovery-after.webp) |

## Metode dan hasil

`scripts/visual_review.py` membuka 21 halaman atau keadaan GET, lalu memeriksa pilihan impor CSV, bukti matriks yang dibuka, hasil POST N−1 dan pratinjau pemulihan. Hanya percobaan yang memerlukan komputasi yang mengirim formulir. Setiap run menggunakan database terpisah. Skrip menyimpan JSON pemeriksaan serta PNG asal. Gambar di repositori dikompresi ke WebP pada resolusi asli.

| Pemeriksaan | Baseline | Antarmuka baru |
|---|---:|---:|
| Keadaan tampilan × viewport | 25 × 7 = 175 | 25 × 7 = 175 |
| Halaman dengan lebar dokumen melampaui viewport | 0 | 0 |
| Halaman dengan jumlah judul utama selain satu | 0 | 0 |
| Audit axe-core 4.14.1 | 12 keadaan × 2 ukuran | 12 keadaan × 2 ukuran |
| Keadaan/ukuran dengan temuan otomatis | 7 | 0 |
| Galat konsol atau JavaScript | 1 permintaan ikon tab berstatus 404 | 0 |

Viewport yang diuji ialah **360 × 800, 390 × 844, 768 × 1024, 1024 × 768, 1366 × 768, 1440 × 900 dan 1920 × 1080**. Baseline memiliki dua jenis pelanggaran axe. Sasaran klik terlalu rapat pada tautan templat dan beberapa ringkasan matriks. Wilayah tabel matriks/pemulihan memerlukan akses gulir keyboard. Hitungan tujuh mencakup keadaan berulang dari kontrol yang sama. Uji setelah perbaikan juga membuka pilihan CSV secara eksplisit, sehingga tautannya benar-benar terlihat.

Uji tambahan memakai 200 relawan dan nama acara sintetis 105 karakter tanpa spasi. Dashboard, linimasa, roster dan matriks berhasil dibuka pada lebar 360 dan 1366 px. Delapan pemeriksaan menghasilkan HTTP 200 dan tanpa luapan horizontal halaman. Dengan JavaScript dimatikan, masukan CSV dan XLSX tetap terlihat pada formulir impor.

Pada linimasa ponsel, beberapa label blok singkat dapat terpotong sesuai durasi. Nama dan waktu lengkap tersedia melalui identitas kursi serta tampilan tabel. Hasil pengukuran lebar dokumen meliputi halaman penuh. Tabel atau linimasa yang panjang memang dapat digeser di dalam wilayah masing-masing.

## Tugas yang dijalankan

Smoke test Chromium menjalankan alur melalui kontrol aplikasi dan memeriksa isi SQLite atau unduhan pada titik keputusan.

- Buat acara, muat demo, periksa langkah persiapan, saring N−1, bawa satu absensi ke perbandingan profil, dan periksa bahwa revisi aktif tetap sama.
- Optimalkan jadwal, lihat papan, laporkan pembatalan, pratinjau dua rencana, setujui pemulihan dan cek bahwa orang yang membatalkan sudah lepas dari penugasan.
- Jalankan simulasi, unduh/baca CSV, periksa media cetak, buka navigasi ponsel dengan keyboard dan tutup kembali.
- Unduh templat XLSX, isi satu relawan/posisi, pratinjau lalu simpan. Edit nama relawan dan lokasi shift, coba masukan kosong, periksa jumlah pilihan massal.
- Jalankan jejak, pindah ke langkah awal/akhir, bandingkan lima metode, tinjau draf dan setujui. Kunci posisi di linimasa dan periksa filter saat kembali serta riwayat kuncinya.
- Cari petugas, catat check-in dan check-out. Cadangan yang akan membuang check-out ditolak. Setelah perubahan catatan, pemulihan dari cadangan yang sah menghasilkan revisi baru dengan catatan asli.

Uji ini mengukur keberhasilan alur otomatis. Waktu penyelesaian tugas oleh koordinator, kemudahan yang dirasakan pengguna dan pembaca layar fisik memerlukan uji lapangan. Suite browser dijalankan di Chromium Linux. CI terpisah menjalankan suite Python pada Windows dan Ubuntu. [Cara mengulang pemeriksaan](PENGUJIAN.md) · [Penilaian visual](UX_AUDIT.md) · [Gambar historis branch perencanaan](perencanaan-cadangan.png)
