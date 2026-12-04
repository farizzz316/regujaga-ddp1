# Cakupan produk dan kriteria penerimaan

Pengguna utama adalah koordinator relawan yang bekerja pada satu komputer. Keputusan yang perlu diambil mencakup prioritas kursi, distribusi beban, perubahan yang dapat diterima dan tindakan saat petugas berhalangan. Wawancara kelompok diperlukan untuk menilai apakah aturan ini sesuai dengan acara tertentu.

| Kebutuhan operasional | Implementasi dan cara memeriksa |
|---|---|
| Memisahkan acara | Buat dua acara dengan ID relawan yang sama. Data, riwayat, insiden dan draf mengikuti ID acara pada URL. Konfigurasi dapat disalin dan acara dapat diarsipkan. |
| Menyiapkan kapasitas | Kelola profil dan shift, gandakan kursi, atur level keterampilan, batas kerja dan jam istirahat. Pratinjau menerima CSV dan XLSX. Pemetaan slot legacy berlaku untuk impor berikutnya pada acara yang sama. |
| Mendeteksi kekurangan | Periksa matriks waktu dan keahlian pada contoh Keterampilan Langka. Jumlah kandidat lokal merupakan indikasi awal. |
| Menyusun jadwal sah | Bandingkan lima metode. Posisi Critical dan High mendapat prioritas. Jadwal parsial, kunci yang bertentangan, batas pencarian dan bukti optimalitas dibedakan. |
| Menetapkan hasil | Gunakan papan untuk mengisi, mengosongkan, mengunci atau mengganti petugas. Simpan hasil pencarian sebagai jadwal atau draf. |
| Memulihkan operasi | Bandingkan dua alternatif setelah gangguan. Periksa alasan kandidat dan perubahan sebelum persetujuan. Tab yang memakai revisi lama harus memuat ulang. |
| Menguji risiko | Ulangi gangguan dengan seed dan parameter yang sama. Simulator membaca salinan acara dan menampilkan distribusi hasil. |
| Mengawasi pelaksanaan | Catat kehadiran per shift, tinjau insiden terbuka dan ekspor laporan. Riwayat menghubungkan revisi, alasan dan perbedaan penempatan. |
| Memulihkan data | Uji ekspor dan pratinjau JSON satu acara atau buat salinan SQLite lengkap. Periksa kembali aturan sebelum menerapkan jadwal historis. |

## Batas versi 2.0

- Setiap acara memakai satu tanggal dan menit lokal dalam hari itu. Kalender adalah agenda harian. Jadwal lintas tengah malam atau beberapa hari memerlukan perluasan model.
- Perjalanan memakai satu durasi minimum antarlokasi yang berbeda. Perhitungan belum memakai jarak geografis atau matriks rute per pasangan lokasi.
- Draf dan riwayat tersimpan di SQLite. Pekerjaan solver berjalan dalam proses server. Restart menghentikan pekerjaan latar yang belum tersimpan.
- Ekspor spreadsheet menggunakan CSV. Cetak ke PDF memakai browser. Templat impor XLSX juga dapat diunduh.
- Simulator memakai asumsi gangguan dan heuristik deterministik. Hasilnya belum dikalibrasi menggunakan data lapangan. Penerapan gangguan nyata dilakukan melalui Pusat insiden.
- Belum tersedia pengaturan peran akun, sinkronisasi antarperangkat, perbandingan CP-SAT atau layanan optimasi eksternal. Implementasi saat ini ditujukan untuk localhost.

## Bukti untuk rubrik DDP1

| Komponen | Bobot | Bukti yang tersedia | Pemeriksaan kelompok |
|---|---:|---|---|
| Masalah | 20% | Skenario pembatalan dan lembar uji koordinator | Wawancara dan bukti anonim berizin |
| Keunikan | 10% | Pratinjau pemulihan dengan dua tujuan dan simulator gangguan | Demonstrasikan keputusan pengguna |
| Hal baru | 20% | MRV, LCV, propagasi domain, bound, SQLite, versi dan CI | Jelaskan contoh satu simpul dan satu transaksi |
| Kompleksitas | 20% | Lima metode, oracle independen, anggaran pencarian dan benchmark | Ulangi benchmark pada perangkat kelompok |
| Repositori | 20% | Branch, PR, test suite, dokumentasi teknis dan riwayat Codex | Review serta kontribusi asli anggota |
| Video | 10% | Skenario rekaman 13 menit 20 detik | Rekam, unggah, cek akses dan durasi |

Penilaian akhir berada pada dosen dan asisten. [Protokol validasi pengguna](VALIDASI_PENGGUNA.md)
