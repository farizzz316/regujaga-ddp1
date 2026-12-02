# Panduan koordinator

## Siapkan acara

Buka **Daftar acara** untuk membuat acara kosong atau memuat salah satu dari delapan contoh sintetis. Ukuran contoh menentukan jumlah relawan, seed menentukan variasi keterampilan. **Konfigurasi acara** mengatur tanggal, lokasi, jam operasi, divisi, kategori dan waktu pindah lokasi. Duplikasi menyalin konfigurasi dan kebutuhan kursi untuk acara baru.

Di **Relawan**, masukkan keterampilan dengan level, batas tugas, batas menit, jeda istirahat dan rentang tersedia. Pilih beberapa orang sebelum mengirim perubahan massal. Gunakan pencarian dan filter untuk menemukan profil, beban dan riwayatnya. Di **Posisi & shift**, tentukan interval mulai dan selesai, keahlian minimum, prioritas dan jumlah petugas. Tiga petugas menghasilkan tiga kursi yang dapat diisi terpisah. Shift 08.00–10.00 dan 10.00–12.00 dapat dikerjakan orang yang sama jika kapasitas, istirahat dan perpindahan mengizinkan.

Gunakan **Impor data** untuk pasangan CSV versi desktop. Aplikasi mengurutkan slot, lalu memetakan tiap slot ke satu jam sejak acara dibuka. Periksa pratinjau waktu dan ID sebelum menerapkan. Penggunaan jam hasil konversi untuk acara sebenarnya perlu persetujuan koordinator.

## Pilih penempatan

1. Periksa **Matriks kapasitas** untuk melihat ketersediaan, kecocokan keahlian dan waktu dengan sedikit kandidat. Dua kursi bisa memperebutkan orang yang sama.
2. Di **Lab optimasi**, jalankan perbandingan pada snapshot yang sama. Lihat cakupan kritis sebelum membandingkan jumlah kursi total. Angka waktu dipengaruhi komputer dan anggaran. Lab menyimpan hasil eksperimen secara terpisah dari penempatan aktif.
3. Pada **Papan jadwal**, pilih metode, batas node dan waktu, lalu pilih hasil aktif atau draf. Setelah pekerjaan latar selesai, lihat kursi yang masih kosong. Buka kursi untuk memeriksa hambatan konkret tiap calon, menugaskan manual, mengunci atau melepas kunci. Gunakan agenda harian, linimasa atau kelompok relawan/divisi/lokasi sesuai pekerjaan.
4. Gunakan **Riwayat jadwal** untuk memeriksa draf, menyetujui hasil, membandingkan dua revisi atau memulihkan penempatan. Jika acara berubah saat tab lama terbuka, muat ulang dan periksa kembali kandidat.

## Saat relawan berhalangan

Buka **Pusat insiden**. Pilih jenis gangguan serta orang atau kursi yang terlibat. Tekan **Bandingkan rencana**. Baca jumlah posisi yang pulih, orang yang berganti, pergeseran beban dan alasan kandidat. Pilih **perubahan minimum** untuk mendahulukan kesinambungan setelah target cakupan prioritas terpenuhi, atau **penjadwalan global** untuk menghitung ulang kursi bebas. Tekan **Setujui dan terapkan** setelah memeriksa daftar perubahannya.

Buka **Kehadiran** untuk mencatat check-in, terlambat dan check-out. Dari petugas yang absen, lanjutkan ke insiden untuk mencari pengganti. Di **Simulasi**, pilih jenis gangguan, parameter, seed dan jumlah ulangan. Periksa proporsi kursi terisi, frekuensi kursi kritis kosong dan nama posisi rentan. Jadwal aktif tetap tersedia selama percobaan. [Aturan pemulihan, kehadiran dan simulasi](PEMULIHAN_DAN_SIMULASI.md)

## Membaca laporan

| Indikator | Cara membaca |
|---|---|
| Cakupan dan cakupan kritis | Kursi terisi dibagi kursi yang dibutuhkan, untuk semua prioritas atau hanya Critical. |
| Relawan tersedia | Relawan aktif dengan rentang ketersediaan serta kapasitas tugas dan menit positif. Kelayakan pada shift tertentu diperiksa terpisah. |
| Utilisasi | Orang dengan sedikitnya satu tugas dibagi jumlah relawan aktif. Cadangan yang masih aktif termasuk denominator. |
| Beban | Jumlah tugas per relawan terdaftar, termasuk beban nol. Ringkasan memuat minimum, maksimum, rata-rata dan simpangan baku populasi. Total jam menjumlahkan menit tiap penempatan lalu membaginya dengan 60. |
| Tingkat pembatalan | Orang berstatus batal dibagi semua relawan terdaftar. |
| Kehadiran | Penempatan aktif dengan catatan hadir atau terlambat dibagi penempatan aktif terisi. |
| Pemulihan dan gangguan | Total kursi tercatat pulih dibagi total kursi terdampak pada insiden yang diterapkan. Gangguan menjumlahkan kursi yang berubah pada riwayat insiden. |
| Konflik dan waktu | Konflik mengikuti hasil pemeriksaan aturan. Waktu diambil dari eksekusi solver yang tercatat. |

Rasio tanpa denominator tampil sebagai tanda pisah atau nilai kosong. Buka **Laporan**, pilih jenis keluaran, gunakan filter, lalu unduh CSV atau cetak halaman. Di **Cadangan data**, ekspor JSON untuk satu acara dan tinjau sebelum restore. Untuk menyimpan seluruh riwayat semua acara, gunakan prosedur [backup SQLite](DATABASE_SCHEMA.md).
