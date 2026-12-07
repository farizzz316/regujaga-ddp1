# Uji penerimaan Windows dan pemulihan cadangan

Prosedur ini mendukung Issue #10. Gunakan clone bersih dan data sintetis. Catat SHA, versi Windows dan Python, serta hasil dan bukti dari perangkat penguji.

1. Jalankan `JALANKAN_REGUJAGA.bat`. Pastikan browser terbuka pada alamat lokal. Jalankan `JALANKAN_WINDOWS.bat` untuk Tkinter. Dari PowerShell, jalankan `.venv\Scripts\python.exe -m unittest discover -s tests -v` dan catat jumlah tes, gagal, dan dilewati.
2. Buat dua acara demo. Pada acara A, unggah foto profil dan denah, pindahkan satu penanda, lalu simpan. Pindah ke acara B dan cek bahwa foto unggahan dan konfigurasi denah A tidak muncul. Mulai ulang server, buka A, dan cek bahwa foto, denah, dan koordinat tetap sama.
3. Unduh JSON acara A. Buat acara kosong dan pulihkan JSON lewat pratinjau. Bandingkan foto, denah, penanda, roster, dan penugasan dengan sumber.
4. Jalankan `.venv\Scripts\python.exe scripts/backup_db.py instance/regujaga.sqlite3 C:\Temp\regujaga-qa.sqlite3` dengan lokasi tujuan baru. Salin cadangan ke `instance/regujaga.sqlite3` di clone uji terpisah saat server tujuan berhenti. Buka clone tujuan dan periksa kedua acara serta riwayatnya.
5. Bila ada kegagalan, simpan langkah reproduksi, hasil aktual dan yang diharapkan. Tutupi nama pengguna sistem dan data pribadi pada bukti.

Pengujian teknis Codex pada Linux dan CI Windows tercatat terpisah dari pengujian interaktif Hanif. Hasil dari perangkat Hanif dicatat setelah ia menjalankan dan meninjaunya sendiri.

Untuk memeriksa cadangan saat aplikasi masih terbuka, simpan satu perubahan di acara A sebelum menjalankan perintah backup, lalu buat perubahan kedua setelah perintah selesai. Clone tujuan harus memuat perubahan pertama dan riwayatnya. Pengujian otomatis juga memeriksa konfigurasi SQLite WAL dengan satu transaksi yang sudah tercatat dan satu transaksi yang masih terbuka.
