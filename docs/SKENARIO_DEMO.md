# Video ReguJaga 2.0 · target 13 menit 20 detik

**Pertanyaan pembuka.** Ketika seorang petugas membatalkan kehadiran 30 menit sebelum seminar, kursi mana yang perlu ditangani dan siapa yang dapat menggantikannya tanpa bentrok?

Gunakan dua acara sintetis baru dari **Daftar acara → Muat acara demo**. Pilih **Jebakan Greedy** dan **Seminar Kampus**, masing-masing dengan 8 relawan dan seed 42. Simpan kedua halaman pada tab terpisah. Saat rekaman, tunjukkan nama acara pada navigasi sebelum berpindah tab. Jalankan seluruh uji dan siapkan terminal hasilnya sebelum mulai agar waktu rekaman cukup.

| Waktu | Demonstrasi dan narasi | Bukti pada layar |
|---|---|---|
| 00:00–00:45 | Ceritakan kasus pembatalan di atas. Perkenalkan peran koordinator dan batas masalah penjadwalan satu hari. | Dua berkas dataset atau formulir demo, penanda data sintetis. |
| 00:45–01:50 | Buka Pusat operasi Seminar Kampus. Dari cakupan dan posisi kosong, tentukan apa yang harus diperiksa lebih dahulu. | KPI dan grafik dihitung dari acara yang dipilih. Tunjukkan jumlah kursi sebagai denominator. |
| 01:50–03:00 | Pada Jebakan Greedy, cek profil Nara (V001) dan Bima (V002), kemudian matriks untuk P001 dan P002. Terangkan siapa yang bisa melakukan Registrasi dan Dokumentasi pada saat yang sama. | Nara dapat mengisi kedua jenis tugas. Bima dapat mengisi Registrasi. Satu relawan hanya bisa mengisi satu kursi pada interval tersebut. |
| 03:00–04:30 | Buka Lab optimasi dan jalankan perbandingan metode atas input yang sama. Pada papan jadwal terapkan Backtracking + MRV/LCV. | Pada contoh ini greedy dapat menempatkan Nara di Registrasi terlebih dahulu. Bandingkan dengan penempatan Bima di Registrasi dan Nara di Dokumentasi. Baca jumlah node, waktu dan status yang muncul. |
| 04:30–05:30 | Jelaskan satu keputusan mesin. Perlihatkan bahwa MRV mendahulukan posisi dengan kandidat paling sedikit, lalu jelaskan mengapa simpul yang tidak dapat mengalahkan cakupan terbaik dapat dipangkas. | Tunjukkan alasan kandidat untuk satu kursi. Ulangi dengan batas node nol bila ingin memperlihatkan solusi awal dan batas bukti optimalitas. |
| 05:30–07:45 | Kembali ke Jebakan Greedy dengan jadwal yang sudah dioptimalkan. Pilih Pusat insiden, **Pembatalan kehadiran**, V002, lalu **Bandingkan rencana**. Buka kandidat dan bandingkan tabel sebelum/sesudah. | Jelaskan cakupan, jumlah relawan berubah dan beban puncak. Kedua mode boleh menghasilkan cakupan atau penempatan yang sama. Sebutkan jika pengganti memindahkan kekosongan ke kursi lain. |
| 07:45–08:35 | Setujui satu rencana. Buka papan jadwal serta riwayat perubahan untuk menunjukkan hasil yang baru diterapkan. | V002 sudah batal. Rekaman insiden dan revisi jadwal berada di acara yang sama. |
| 08:35–10:00 | Pada tab Seminar Kampus, buka Simulator skenario, pilih pembatalan acak 20%, 5 pengulangan, seed 42. Bandingkan kasus terburuk dengan rata-rata. | Daftar ID yang batal dan frekuensi kursi kosong. Kembali ke papan jadwal untuk melihat penugasan aktif tetap sama. Hasil adalah eksperimen atas asumsi pembatalan. |
| 10:00–10:55 | Pada Kehadiran, catat check-in seorang petugas yang dijadwalkan. Buka Laporan dan pilih keluaran yang membantu koordinator membagikan jadwal. | Satu catatan hadir dengan waktu WIB dan satu ekspor CSV atau laporan siap cetak. |
| 10:55–12:25 | Telusuri satu permintaan dari formulir Flask, pemeriksaan kendala Python, sampai penyimpanan revisi di SQLite. Jelaskan konsep pemrograman dasar dan satu teknik eksplorasi tiap anggota. | Tampilkan kode yang relevan, satu uji perbandingan oracle, satu uji pemulihan dan ringkasan suite dari mesin kelompok. |
| 12:25–13:20 | Nyatakan batas waktu pencarian, satu hari per acara, dan status validasi lapangan. Tunjukkan perubahan serta review anggota yang benar-benar terjadi. | Tautan commit/PR asli, bukti izin dan umpan balik bila tersedia. Akhiri dengan keputusan yang kini bisa diambil koordinator. |

## Persiapan pengumpulan

Latih perpindahan antarhalaman dan sebutkan ukuran dataset saat menyebut angka benchmark. Rekam aplikasi lokal, terminal dan browser tanpa data pribadi atau token. Di akhir penyuntingan, periksa durasi berkas video **maksimal 15 menit**, suara setiap anggota, keterbacaan tabel dan akses tautan dari jendela privat.

Versi Tkinter dapat ditunjukkan singkat jika masih ada waktu. Dataset diskret versi pertama menggunakan ID seperti V02 dan P01. Dataset web pada skenario di atas menggunakan V002 dan P001.
