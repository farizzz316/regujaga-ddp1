# Panduan koordinator

Buka **Panduan ReguJaga**, pilih **Hitung contoh pemulihan**, lalu pilih **Susun**, **Deteksi**, atau **Pulihkan**. **Buat acara demo** menyimpan salinan untuk latihan. Pada papan, buka **Rentang waktu** dan isi satu atau kedua batas. Shift yang bersinggungan dengan interval ditampilkan. Shift yang selesai tepat pada batas awal berada di luar hasil. Filter tetap terbawa ketika kembali dari pemeriksaan atau pengubahan posisi.

Di **Pusat insiden**, pilih satu usulan, periksa alur sebelum dan sesudah pembatalan, lalu gunakan **Lihat semua** untuk membaca bersama. **Setujui dan terapkan** menyimpan usulan. Pada **Perencanaan cadangan**, pilih nama skenario untuk membuka baris buktinya. Profil hipotetis menunjukkan keterampilan dan jam tersedia pada perbandingan.

Untuk memulai dari contoh, pilih **Panduan ReguJaga**. Dari pusat operasi, pilih jam pada grafik sesi untuk membuka linimasa yang sudah difilter. [Verifikasi antarmuka V3](VERIFIKASI_ANTARMUKA_V3.md)


## Memilih langkah dari pusat operasi

Buka acara dan baca **Cakupan jadwal** bersama angka terisi dan kebutuhan. Status acara di samping tanggal mengikuti pengaturan koordinator. Klik tindakan di sisi cakupan untuk melanjutkan pekerjaan yang disarankan. Di **Penempatan per sesi dan divisi**, pilih **Sesi** untuk mencari jam yang kekurangan orang atau **Divisi** untuk melihat pembagian antarunit. Gunakan **Cari menu** atau Ctrl+K untuk berpindah halaman.

## Siapkan acara

Buka **Daftar acara** untuk membuat acara kosong atau memuat salah satu dari delapan contoh sintetis. Ukuran contoh menentukan jumlah relawan, seed menentukan variasi keterampilan. **Konfigurasi acara** mengatur tanggal, lokasi, jam operasi, divisi, kategori dan waktu pindah lokasi. Duplikasi menyalin konfigurasi dan kebutuhan kursi untuk acara baru.

Di **Relawan**, masukkan keterampilan dengan level, batas tugas, batas menit, jeda istirahat dan rentang tersedia. Pilih beberapa orang sebelum mengirim perubahan massal. Gunakan pencarian dan filter untuk menemukan profil, beban dan riwayatnya. Di **Posisi & shift**, tentukan interval mulai dan selesai, keahlian minimum, prioritas dan jumlah petugas. Tiga petugas menghasilkan tiga kursi yang dapat diisi terpisah. Shift 08.00–10.00 dan 10.00–12.00 dapat dikerjakan orang yang sama jika kapasitas, istirahat dan perpindahan mengizinkan.

### Mengimpor data acara

Pilih **Format unggahan**. Excel memerlukan satu workbook, sedangkan pilihan CSV menampilkan dua masukan dan dua tautan templat. Berkas disimpan sesudah pratinjau disetujui.

Di **Impor data**, pilih satu workbook XLSX yang memiliki tepat dua sheet bernama `volunteers` dan `positions`, atau dua CSV UTF-8 berpemisah koma. Unduh templat dari halaman tersebut agar nama kolom langsung dikenali. Kedua tabel harus menggunakan format yang sama. Salah satu boleh berisi header saja. Isi maksimal 1.000 baris per tabel, gabungan unggahan maksimal 2 MiB termasuk formulir, dan XLSX maksimal 8 MiB setelah dibuka. Gunakan nilai biasa untuk sel kerja dan format teks untuk ID dengan nol awal.

| Tabel interval | Kolom wajib | Contoh baris dengan urutan kolom wajib |
|---|---|---|
| Relawan | `id,name,skills,availability,max_tasks` | `V01,Nara,Interpretasi:3;Registrasi:1,08:00-12:00,2` |
| Posisi | `id,name,location,start,end,skills` | `P01,Interpreter,Aula,08:00,09:30,Interpretasi:3` |

Isi `priority` dengan `Critical`, `High` atau `Normal`. Kolom lain pada templat menampung divisi, kapasitas dan catatan. Jika header sumber berbeda, buka **Pemetaan kolom dan jam slot v1** dan isi pasangan seperti `Nama lengkap=name`, satu per baris. Pilih **Pratinjau impor**, baca waktu, prioritas, beban, keahlian dan semua ID yang akan ditambahkan, lalu tekan **Simpan hasil impor**. Aplikasi menolak ID ganda, sel rumus XLSX, dan data yang melanggar aturan. Koreksi berkas sumber dan unggah ulang bila ada kesalahan. Pratinjau berlaku selama 15 menit pada revisi acara yang sama.

Pengguna versi desktop dapat mengimpor `volunteers.csv` dan `positions.csv` lama. Setiap slot menjadi satu interval 60 menit. Pada acara kosong slot dipetakan mulai jam buka dan peta disimpan saat impor dikonfirmasi. Jika `S2` sudah tersimpan sebagai 09:00–10:00, unggahan berikutnya tetap menggunakan jam tersebut. Pada acara lama yang sudah memiliki relawan atau posisi tanpa peta slot, masukkan jam setiap slot yang belum dikenal, misalnya `S1=08:00` dan `S2=09:00` pada dua baris. Label dan interval harus sesuai dengan kegiatan sebenarnya.

## Pilih penempatan

1. Periksa **Matriks kapasitas** untuk melihat ketersediaan, kecocokan keahlian dan waktu dengan sedikit kandidat. Dua kursi bisa memperebutkan orang yang sama.
2. Di **Lab optimasi**, jalankan perbandingan pada snapshot yang sama. Lihat cakupan kritis sebelum membandingkan jumlah kursi total. Angka waktu dipengaruhi komputer dan anggaran. Lab menyimpan hasil eksperimen secara terpisah dari penempatan aktif.
3. Pada **Papan jadwal**, pilih metode, batas node dan waktu, lalu pilih hasil aktif atau draf. Setelah pekerjaan latar selesai, lihat kursi yang masih kosong. Buka kursi untuk memeriksa hambatan konkret tiap calon, menugaskan manual, mengunci atau melepas kunci. Gunakan agenda harian, linimasa atau kelompok relawan/divisi/lokasi sesuai pekerjaan.
4. Gunakan **Riwayat jadwal** untuk memeriksa draf, menyetujui hasil, membandingkan dua revisi atau memulihkan penempatan. Jika acara berubah saat tab lama terbuka, muat ulang dan periksa kembali kandidat.

Di tampilan **Linimasa**, posisi blok mengikuti jam sesungguhnya. Pilih blok untuk memeriksa kandidat atau mengunci petugas. **Kembali ke papan jadwal** membuka kembali tampilan dengan pencarian dan filter yang dipilih. Pada layar sentuh, geser isi linimasa untuk membaca waktu di luar layar. Tabel tersedia melalui tab **Tabel**.

## Menguji target kritis sebelum acara

Di **Matriks kapasitas**, periksa kelompok kursi yang berjalan bersamaan. Jika tiga kursi hanya mempunyai dua kandidat berbeda, sekurangnya satu akan kosong pada interval itu. Perhatikan ID kursi dan kandidat pada bukti. Kekurangan antarinterval dapat melibatkan orang yang sama. Untuk memeriksa durasi, waktu istirahat dan perjalanan sepanjang hari, jalankan optimasi papan jadwal.

Di **Perencanaan cadangan**, pilih **Uji ketahanan N−1**. Setiap skenario menghilangkan satu relawan aktif, lalu menguji apakah semua posisi Critical tetap terisi. Lihat jumlah kursi kritis kosong pada jadwal awal sebelum membaca dampak tambahan. Hasil **Target tercapai** memiliki contoh penempatan yang sah. **Kekurangan terbukti** berarti pencarian menuntaskan pembuktian untuk skenario itu. **Belum pasti** berarti batas pencarian menghalangi kesimpulan, sedangkan **Belum diuji** berarti anggaran keseluruhan habis sebelum skenario tersebut. Jika acara belum memiliki posisi Critical, tetapkan prioritas yang benar di **Posisi & shift**.

Di **Bukti kekurangan** pada matriks, buka **Periksa hubungan kursi dan kandidat**. Garis utuh menunjukkan contoh pasangan lokal, garis putus-putus menunjukkan kandidat lain. Tabel memuat nama orang serta ID. Kelompok besar ditampilkan sebagai tabel. Bukti berlaku pada interval yang ditampilkan.

Pada hasil N−1, pilih **Hasil yang ditampilkan** untuk menyaring kesimpulan. Buka **Rincian** pada skenario yang sudah dihitung. Pilih **Bandingkan cadangan untuk relawan ini** untuk mengisi pilihan relawan absen.

Untuk menilai perekrutan, pilih relawan yang diasumsikan absen dan profil kandidat yang mungkin dicari. **Bandingkan cadangan** menunjukkan jadwal dengan nol dan satu salinan hipotetis profil itu. Tabel berikutnya menguji tambahan hingga batas pilihan 1–4 orang dengan profil yang sama. Baca perbedaan antara minimum terbukti, rentang, belum diketahui dan batas yang belum cukup. Hasil berlaku pada aturan acara, target dan jenis profil tersebut. Periksa ketersediaan calon sebenarnya sebelum merekrut atau mengubah roster.

## Saat relawan berhalangan

Buka **Pusat insiden**. Pilih jenis gangguan serta orang atau kursi yang terlibat. Tekan **Bandingkan rencana**. Baca jumlah posisi yang pulih, orang yang berganti, pergeseran beban dan alasan kandidat. Buka rincian perpindahan untuk mengikuti rangkaian pergantian atau melihat cabang perubahan yang saling terkait. Periksa catatan check-out sehingga riwayat petugas yang telah menyelesaikan tugasnya tetap tercatat. Pilih **perubahan minimum** untuk mendahulukan kesinambungan setelah target cakupan prioritas terpenuhi, atau **penjadwalan global** untuk menghitung ulang kursi bebas. Tekan **Setujui dan terapkan** setelah memeriksa daftar perubahannya.

Buka **Kehadiran** untuk mencatat check-in, terlambat dan check-out. Dari petugas yang absen, lanjutkan ke insiden untuk mencari pengganti. Di **Simulasi**, pilih jenis gangguan, parameter, seed dan jumlah ulangan. Periksa proporsi kursi terisi, frekuensi kursi kritis kosong dan nama posisi rentan. Jadwal aktif tetap tersedia selama percobaan. [Aturan pemulihan, kehadiran dan simulasi](PEMULIHAN_DAN_SIMULASI.md)

## Membaca laporan

| Indikator | Cara membaca |
|---|---|
| Cakupan dan cakupan kritis | Kursi terisi dibagi kursi yang dibutuhkan, untuk semua prioritas atau hanya Critical. |
| Relawan tersedia | Relawan aktif dengan rentang ketersediaan serta kapasitas tugas dan menit positif. Kelayakan pada shift tertentu diperiksa terpisah. |
| Utilisasi | Relawan aktif dengan sedikitnya satu tugas dibagi jumlah relawan aktif. Cadangan yang masih aktif termasuk denominator. |
| Beban | Jumlah tugas per relawan terdaftar, termasuk beban nol. Ringkasan memuat minimum, maksimum, rata-rata dan simpangan baku populasi. Total jam menjumlahkan menit tiap penempatan lalu membaginya dengan 60. |
| Tingkat pembatalan | Orang berstatus batal dibagi semua relawan terdaftar. |
| Kehadiran | Penempatan aktif dengan catatan hadir atau terlambat dibagi penempatan aktif terisi. |
| Pemulihan dan gangguan | Total kursi tercatat pulih dibagi total kursi terdampak pada insiden yang diterapkan. Gangguan menjumlahkan kursi yang berubah pada riwayat insiden. |
| Konflik dan waktu | Konflik mengikuti hasil pemeriksaan aturan. Waktu diambil dari eksekusi solver yang tercatat. |

Rasio tanpa denominator tampil sebagai tanda pisah atau nilai kosong. Buka **Laporan**, pilih jenis keluaran, gunakan filter, lalu unduh CSV atau cetak halaman. Di **Cadangan data**, ekspor JSON untuk satu acara dan tinjau sebelum restore. Untuk menyimpan seluruh riwayat semua acara, gunakan prosedur [backup SQLite](DATABASE_SCHEMA.md).

## Mengikuti jejak dan memulihkan data

Di **Lab optimasi**, buka **Jejak keputusan**, jalankan jejak pada acara kecil lalu gunakan penggeser **Langkah** atau tombol sebelumnya/berikutnya. Penanda menunjukkan langkah aktual dan batas rekaman.

Di **Kehadiran**, cari nama, ID petugas atau posisi untuk menemukan baris pencatatan. Periksa identitas sebelum check-out. Cadangan JSON lama yang akan menghilangkan check-out tersebut ditolak. Untuk pemulihan yang sah, unduh cadangan pada **Cadangan data**, pilih berkas, periksa tabel sebelum/sesudah lalu konfirmasi. **Batalkan pemulihan** membawa Anda kembali tanpa menerapkan pratinjau.
