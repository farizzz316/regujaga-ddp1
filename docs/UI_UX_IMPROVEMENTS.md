# Perubahan per halaman

Perubahan per halaman pada revisi sesudah baseline bbc51ed tercantum dalam laporan antarmuka V3. [Verifikasi antarmuka V3](VERIFIKASI_ANTARMUKA_V3.md)


| Halaman | Perubahan yang dapat ditinjau | Lokasi implementasi |
|---|---|---|
| Kerangka aplikasi | Navigasi lima kelompok, acara aktif, tautan lewati navigasi, penanda halaman, pencari menu dan fokus drawer ponsel. | [base.html](../src/regujaga/web/templates/base.html) |
| Pusat operasi | Cakupan dan tindakan berikutnya satu area. Metrik kritis dan jumlah kosong terhubung ke data pada acara. Grafik dimulai per sesi dan bisa dialihkan ke divisi. | [dashboard.html](../src/regujaga/web/templates/dashboard.html) |
| Daftar dan konfigurasi acara | Jumlah acara tersedia, identitas dan jam operasi dikelompokkan, tautan kembali ke daftar acara. | [Acara](../src/regujaga/web/templates/roster_events.html) · [Konfigurasi](../src/regujaga/web/templates/roster_settings.html) |
| Relawan, posisi dan shift | Jumlah hasil terhadap total, fieldset untuk identitas, waktu dan kapasitas, jumlah pilihan massal, tautan dari posisi ke pemeriksaan petugas. | [Relawan](../src/regujaga/web/templates/roster_volunteers.html) · [Posisi](../src/regujaga/web/templates/roster_positions.html) |
| Papan dan detail penempatan | Jadwal mendahului formulir optimasi. Blok linimasa mengikuti jam mulai dan durasi. Detail mempertahankan pencarian dan filter ketika kembali, termasuk sesudah penguncian. | [Logika papan](../src/regujaga/web/board.py) · [Papan](../src/regujaga/web/templates/board.html) · [Detail](../src/regujaga/web/templates/board_seat.html) |
| Matriks kapasitas | Kapasitas lokal versus permintaan, keterangan ketersediaan, bukti Hall dan graf hubungan pada interval paling kekurangan. Pasangan matching memiliki garis utuh. Alternatif berupa garis putus-putus dan tabel. | [Matriks](../src/regujaga/web/templates/board_matrix.html) |
| Perencanaan cadangan | Distribusi hasil N−1 berlabel, urutan risiko, filter, dan pilihan relawan dari baris skenario. Dampak sebelum dan sesudah tambahan disertai penyebut kursi kritis. | [Perencanaan](../src/regujaga/web/templates/planning.html) |
| Lab optimasi | Navigasi eksperimen, hasil dan jejak. Penggeser berpindah ke langkah nyata MRV/LCV dengan tombol sebelumnya dan berikutnya. | [Lab](../src/regujaga/web/templates/board_lab.html) · [Kontrol langkah](../src/regujaga/web/static/trace.js) |
| Insiden, simulasi dan kehadiran | Dua usulan memiliki urutan metrik yang sama. Urutan perpindahan dibaca per orang dan kursi. Simulasi mengarahkan ke hasil. Kolom pencarian kehadiran menerima nama/ID petugas atau posisi. | [Insiden](../src/regujaga/web/templates/ops_incidents.html) · [Simulasi](../src/regujaga/web/templates/ops_simulate.html) · [Kehadiran](../src/regujaga/web/templates/ops_attendance.html) |
| Impor | Pemilihan CSV atau XLSX hanya mengaktifkan masukan yang diperlukan. Tahap pratinjau, tabel dan penyimpanan terpisah. Dua format tetap tersedia ketika JavaScript dinonaktifkan. | [Impor](../src/regujaga/web/templates/roster_import.html) |
| Laporan, riwayat dan cadangan | Jumlah baris dan versi acara pada laporan, ringkasan selisih antar-revisi, pemeriksaan cadangan serta pembatalan pemulihan. Cetak menyembunyikan navigasi dan kontrol layar. | [Laporan](../src/regujaga/web/templates/dashboard_reports.html) · [Riwayat](../src/regujaga/web/templates/history.html) · [Cadangan](../src/regujaga/web/templates/history_backup.html) |
| Kesalahan | Validasi input muncul di dekat kolom. Tombol kembali ke formulir tersedia jika halaman sebelumnya berasal dari aplikasi. | [Halaman kesalahan](../src/regujaga/web/templates/error.html) · [Interaksi](../src/regujaga/web/static/app.js) |

## Cakupan dan pemeliharaan

Perubahan berpusat pada presentasi data Flask serta interaksi browser. Graf hanya digambar apabila kedua sisi saksi berisi paling banyak delapan simpul. Bukti tabel dapat dibaca per 16 kursi. Graf menunjukkan interval kekurangan terbesar yang selesai dianalisis, dengan interval paling awal sebagai pemecah seri. Tabel utama tetap menampilkan hasil per interval. Satu pasangan lokal dapat berbeda dari jadwal aktif sepanjang hari.

Mesin penjadwalan, pemeriksaan hard constraints, transaksi SQLite, format impor V1 dan entry point Tkinter tetap dipakai. Komparasi Pareto mencakup dua rencana pemulihan. Jejak Lab menunjukkan bagian pencarian yang tersimpan. Aplikasi memakai acara satu hari. Prototipe Figma memodelkan perjalanan analisis cadangan. Pengujian manusia dan perluasan algoritma memiliki ruang lingkup tersendiri. [Matriks kepatuhan](V3_COMPLIANCE_MATRIX.md) · [Pengujian](PENGUJIAN.md)
