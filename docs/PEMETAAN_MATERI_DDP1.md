# Pemetaan materi DDP1

Untuk demonstrasi, telusuri satu pembatalan dari fungsi Python sampai tampilan. `operations.incident_state` membentuk snapshot setelah gangguan. `operations.recovery` membandingkan dua hasil pencarian. Templat insiden mengiterasi ID kursi berubah untuk mengambil nama dari dictionary penugasan sebelum, sesudah gangguan, dan usulan. Penggeser di browser hanya memilih langkah yang ditampilkan. Contoh lain adalah pengujian irisan interval di `web/board.py` dan MRV/LCV pada jejak aktual. [Bukti demonstrasi](BOTANICAL_COMMAND.md)

Contoh tambahan untuk diskusi kelompok adalah penyaringan kursi berdasarkan interval serta pemakaian status solver ketika memilih skenario absensi terendah. [Verifikasi antarmuka V3](VERIFIKASI_ANTARMUKA_V3.md)


Gunakan tabel ini saat menelusuri repositori atau berlatih menjelaskan satu keputusan program. Jalur modul dalam tabel berawal di `src/regujaga/`, kecuali jika diawali `tests/` atau `scripts/`.

## Fondasi Python

| Konsep | File dan simbol | Peran dan contoh yang bisa diperagakan |
|---|---|---|
| Variabel, tipe data, operator | `operations.py · minute` | Ubah dua bagian string jam dan menit menjadi integer. Untuk `"08:30"` hasilnya 510 menit sejak awal hari. |
| Kondisi dan boolean | `engine.py · _workload` | Bandingkan jarak waktu dua shift dengan nol, waktu istirahat, kemudian kebutuhan perjalanan. Tunjukkan perbedaan antara jeda 0 dan −1 menit. |
| Perulangan | `engine.py · covers` | Baca interval terurut dan majukan ujung waktu yang sudah tercakup. Contoh 08.00–09.00 dan 09.00–10.00 dapat menutup satu tugas dua jam. |
| String dan parsing | `web/roster_fields.py · parse_skills, availability` | Ubah teks formulir menjadi pemetaan level keterampilan dan daftar pasangan menit. Tunjukkan formulir menggunakan token yang sama seperti petunjuk pada layar. |
| Fungsi dan parameter | `engine.py · reasons` | Empat argumen (acara, kursi, relawan, penugasan) menghasilkan daftar pelanggaran lokal. Daftar kosong berarti kandidat memenuhi uji lokal. |
| List, tuple | `engine.py · objective` | Kelompokkan daftar tugas tiap orang, kemudian bangun tuple biaya. Python membandingkan tuple dari kiri, sehingga satu kursi Critical lebih diutamakan daripada tambahan kursi Normal. |
| Dictionary dan set | `engine.py · objective, _preferred` | Dictionary penugasan memetakan ID kursi ke ID relawan. Gabungan dua himpunan kunci menangkap kursi yang muncul atau hilang. Irisan preferensi dengan keterampilan mendeteksi kecocokan. |
| File dan encoding | `csv_io.py · load_volunteers, export_schedule` | Baca CSV dengan UTF-8 BOM, periksa header, tulis jadwal dengan kolom ID dan status. Coba nilai nama yang mengandung koma. |
| Exception | `web/store.py · connection` dan `web/board.py · seat` | Pelanggaran aturan menghasilkan `ValueError`. Transaksi yang gagal di-rollback. Formulir menampilkan alasan dan pengguna dapat memperbaiki input. |
| Rekursi | `tests/test_ui.py · GuiTest.setUp/descendants` | Generator mengunjungi widget anak, lalu memanggil dirinya untuk setiap subtree. Daun tanpa anak mengakhiri cabang. DFS solver produksi memakai stack eksplisit untuk pekerjaan yang dalam. |
| OOP, atribut, metode | `models.py · ScheduleResult.percentage`; `ui.py · ReguJagaApp` | Objek hasil desktop menyimpan cakupan dan menghitung persentase. Satu objek aplikasi menyatukan widget Tk dan state tampilan. |
| Enkapsulasi | `ui.py · ReguJagaApp._reschedule`; `web/store.py · save_event, _save` | Pemanggil menyerahkan penghitungan dan perubahan state kepada satu operasi. Awalan garis bawah menandai detail internal menurut konvensi Python. |
| Inheritance dan polymorphism | `tests/test_engine.py · IntervalEngineTest`; `tests/test_ui.py · GuiTest` | Keduanya mewarisi `unittest.TestCase`. Test runner mengeksekusi hook `setUp` pada objek test yang sesuai, termasuk versi khusus yang menyiapkan jendela Tk untuk `GuiTest`. |
| Modularity | `web/__init__.py · create_app`; `engine.py · solve` | Application factory mendaftarkan blueprint. Modul algoritma mengambil dictionary biasa sehingga dapat diuji tanpa request HTTP, browser, atau koneksi database. |
| GUI dan event | `ui.py · ReguJagaApp.cancel_volunteer`; `web/board.py · seat` | Tk menghubungkan tombol ke callback Python. Web menghubungkan formulir HTML ke fungsi Flask dan mengirim hasil sebagai halaman. |

## Teknik di luar fondasi

| Konsep | Implementasi | Contoh atau bukti |
|---|---|---|
| CSP dan validasi | `engine.py · _eligible, _workload, validate` | Variabel adalah kursi, domain berisi kandidat layak dan pilihan kosong. Coba menugaskan orang yang sama pada dua interval bertabrakan. |
| MRV, LCV dan propagasi | `engine.py · solve/search` | Pilih kursi dengan domain terkecil. Untuk setiap calon, hitung opsi yang akan hilang pada kursi lain. Forward checking meneruskan domain baru ke anak. Domain kosong dipropagasi menjadi kursi kosong. |
| Branch and bound | `engine.py · solve/search` | Batas atas menghitung semua kursi yang secara lokal masih bisa terisi. Tripel Critical, High, total yang sudah kalah menghentikan cabang. |
| Optimasi multikriteria | `engine.py · objective` | Recovery menambahkan jumlah perbedaan penugasan pada komponen keempat, sesudah tiga komponen cakupan. |
| Local search | `engine.py · solve(method="local")` | Coba satu pergantian penghuni kursi, terima perubahan bila biaya turun dan jadwal sah. Kasus festival pada benchmark mengurangi waktu tunggu. |
| Pemodelan data persisten | `web/store.py · init_db, save_event, version` | Metadata acara, versi dan draft disimpan di SQLite. Snapshot terstruktur disimpan sebagai JSON dalam revisi. Foreign key dan transaksi menjaga keterkaitan data. |
| Kendali konkurensi | `web/board.py · _submit, _run`; `web/store.py · _match` | Worker menghitung pada salinan revisi tertentu. Saat menulis, revisi diperiksa kembali agar hasil lama tidak mengganti data terbaru. |
| Layanan web | `web/__init__.py · create_app/check_token`; `web/dashboard.py · overview` | Flask mencocokkan route, memeriksa token CSRF untuk perubahan, dan merender template Jinja dengan metrik hasil perhitungan server. |
| Simulasi | `operations.py · simulate` | Seed mengendalikan gangguan acak di salinan acara. Hasil menyatakan dampak pada asumsi skenario yang dipilih. |
| Audit dan versioning | `web/store.py · assignment_diff, restore_schedule` | Bandingkan penghuni kursi dua versi. Restorasi memeriksa kembali hasil terhadap data acara aktif sebelum membuat revisi. |
| Eksperimen algoritma | `scripts/benchmark_v2.py · main` | Metode diberi input dan anggaran sama. Catat status, waktu median, jumlah node dan jumlah pelanggaran. |
| Uji otomatis dan CI | `tests/test_engine.py · oracle`; workflow GitHub Actions | Oracle menghitung semua penempatan kecil dengan aturan dan rumus independen. Workflow mendefinisikan eksekusi suite pada Windows dan Linux. Periksa status run di GitHub untuk hasil aktual. |

## Latihan penjelasan lima menit

1. Hitung dengan tangan kelayakan perpindahan dari Aula (selesai 10.00) ke Lobi (mulai 10.10) bila istirahat 5 menit dan perpindahan 10 menit. Tunjukkan cabang `_workload` yang menolak.
2. Di kasus jebakan greedy, tulis domain dua kursi awal. Jelaskan mengapa mengisi lebih dulu kursi yang hanya memiliki satu kandidat dapat menyelamatkan satu penugasan.
3. Jalankan uji `test_local_search_improves_idle_time_without_touching_locks` di `tests/test_engine.py`. Lacak bagaimana pertukaran penghuni Z mengurangi waktu tunggu dan mengapa dua kunci tetap sah.
