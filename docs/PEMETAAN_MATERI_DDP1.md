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

## Menelusuri keputusan dari layar ke fungsi

Modul aplikasi berada di [src/regujaga](../src/regujaga/), sedangkan jalur tes berawal di akar repositori. Contoh memakai acara sintetis. Kolom terakhir memberi cara menguji batas klaim saat demo.

| Teknik | Masalah dan alasan pemilihan | Implementasi yang dijalankan | Demonstrasi dan batas |
|---|---|---|---|
| Flask | Memisahkan URL tiap acara dan jenis operasi | `web/__init__.py:create_app` mendaftarkan blueprint. `web/planning.py:overview` mengambil snapshot sebelum menghitung rencana. | Buka Perencanaan dari dua acara. ID acara menentukan data, server dirancang untuk loopback. |
| SQLite | Jadwal dan revisi harus berubah bersama walau proses berhenti | `web/store.py:save_event` menulis snapshot dan versi di dalam transaksi, menguji revisi sumber. | Terapkan jadwal dan buka Riwayat. Pada konflik revisi muat ulang sebelum menerapkan. Penulisan diserialkan. |
| Jinja | Menyajikan nilai dan status dalam HTML dari satu hasil server | `web/planning.py:overview` mengirim data ke `web/templates/planning.html`. | Buka hasil N−1. Template menampilkan status yang dihitung Python, perhitungan ulang memerlukan request baru. |
| Greedy | Mendapat jadwal awal cepat sebagai pembanding | `engine.py:solve` mengunjungi kursi dalam urutan masukan dan memilih calon layak pertama. | Bandingkan pada Jebakan Greedy. Orang multikeahlian dapat terpakai terlalu dini. |
| Improved greedy | Memberi prioritas kursi penting dan domain kecil | `solve(method="improved")` mengurutkan kursi menurut prioritas dan banyak calon awal, kemudian memilih calon layak dengan memperhitungkan penugasan lama dan beban. | Lihat selisih cakupan di Lab. Urutan satu lintasan dapat melewatkan pertukaran. |
| Backtracking | Memeriksa solusi alternatif hingga tuntas pada kasus kecil | `solve/search` menguji setiap calon layak serta cabang kursi kosong pada stack DFS. | Bandingkan hasil dengan `tests/test_engine.py:oracle`. Pertumbuhan kombinasi membatasi ukuran kasus. |
| MRV | Kursi langka dapat mempersempit pencarian lebih awal | `solve/search` memilih domain tersisa paling kecil, lalu prioritas dan ID untuk seri. | Pada jejak optimized tunjuk kursi dan ukuran domain. MRV menentukan urutan, bukan bukti solusi. |
| LCV | Penempatan satu relawan bisa menghilangkan opsi kursi lain | `solve/search` mencoba calon sementara, menghitung domain lain yang kehilangan calon itu, kemudian mengurutkan calon dan meneruskan domain anak. | Tunjukkan jumlah opsi hilang pada jejak. Evaluasi setiap calon sendiri memakan waktu. |
| Branch and bound | Sebagian cabang sudah pasti kalah pada cakupan | `solve/search` menjumlah kursi terisi dan kursi berdomain tidak kosong sebagai batas atas Critical, High, total. | Optimized memangkas hanya bila tripel optimistis **lebih buruk** dari terbaik. Kasus seri tetap bisa memperbaiki komponen berikutnya. |
| Bipartite matching | Menghitung berapa kursi serentak dapat berbagi kumpulan kandidat | `capacity.py:analyze_capacity` membangun graf per interval. `_matching` memperbesar pencocokan lewat lintasan augmentasi. | Pada tiga kursi interpreter dengan satu tetangga, setidaknya dua kosong. Matching lokal belum mewakili waktu perjalanan, jeda dan beban sepanjang hari. |
| Optimasi leksikografis | Menyatakan prioritas saat dua jadwal sama-sama layak | `engine.py:objective` membandingkan Critical, High, total lalu perubahan dari jadwal awal, pemerataan, preferensi dan biaya lain. | Pada pemulihan bandingkan dampak per kursi. Satu kursi Critical lebih dahulu dari komponen di bawahnya. |
| Local search | Memperbaiki usulan awal dengan biaya lebih kecil dari enumerasi penuh | `solve(method="local")` mencoba isi atau ganti satu penghuni dan menerima langkah sah yang memperbaiki biaya. | Coba kasus beban tunggu dari suite engine. Minimum lokal dapat memerlukan dua perpindahan sekaligus agar terlewati. |
| Analisis N−1 | Mengukur risiko hilangnya satu orang | `resilience.py:absence_snapshot, _scenario, analyze_n_minus_one` menguji tiap orang aktif pada salinan. Satu jadwal sah yang mengisi seluruh Critical adalah saksi. | Tunjuk baris V001. Kekurangan terbukti memerlukan pencarian tuntas. Batas global dapat menyisakan orang yang belum diuji. |
| Perencanaan cadangan | Memilih jumlah cadangan dengan profil tertentu | `reserves.py:compare_reserves` mencoba 0 sampai K salinan profil. Jadwal saksi memberi batas atas, kekurangan terbukti memberi batas bawah. | Bandingkan profil V001 dan profil tanpa Interpretasi. Minimum hanya terbukti bila kedua batas bertemu dan berlaku pada profil serta absensi yang dipilih. |
| Pemulihan insiden | Menjaga penempatan yang masih layak setelah fakta berubah | `operations.py:incident_state, recovery, record_recovery` membandingkan pencarian dengan dan tanpa referensi jadwal lama, lalu memvalidasi usulan terpilih. | Pratinjau pembatalan satu orang dan buka daftar perubahan sebelum menyetujui. Usulan yang terbatas waktu belum tentu meminimalkan perpindahan. |
| Simulasi what-if | Memisahkan percobaan gangguan dari operasi nyata | `operations.py:simulate` menjalankan pengulangan pada salinan dengan seed masukan. | Ulangi gangguan dengan parameter sama. Frekuensi hasil bergantung asumsi, bukan probabilitas absensi yang diukur. |
| Automated testing | Mendeteksi hasil sah tetapi kalah dari solusi yang seharusnya ditemukan | `tests/test_engine.py:oracle` mengenumerasi kasus kecil secara independen. `tests/test_store.py` memeriksa perilaku persistensi. GitHub Actions menjalankan unittest. | Buka satu kasus oracle dan satu kegagalan transaksi dalam tes. Kasus kecil tidak memberikan jaminan performa untuk acara besar. |

**Mengapa hasil tuntas dapat disebut optimum.** Dalam DFS, setiap cabang legal memilih satu penghuni atau membiarkan kursi kosong. Satu penugasan baru hanya dapat mengurangi domain di bawah cabang tersebut. Karena itu pengabaian domain kosong serta batas optimistis pada tiga komponen cakupan tidak menyingkirkan solusi yang bisa menang. MRV dan LCV mengubah urutan kunjungan. Ketika seluruh cabang yang masih dapat menang selesai, solusi terbaik berlaku untuk objektif dan input tersebut. Ketika anggaran habis, yang tersedia adalah jadwal terbaik yang sempat ditemukan. [Kode solver](../src/regujaga/engine.py) · [Oracle independen](../tests/test_engine.py)

### Pemeriksaan pendukung

| Konsep | Implementasi | Contoh atau bukti |
|---|---|---|
| CSP dan validasi | `engine.py · _eligible, _workload, validate` | Variabel adalah kursi, domain berisi kandidat layak dan pilihan kosong. Coba menugaskan orang yang sama pada dua interval bertabrakan. |
| Kendali konkurensi | `web/board.py · _submit, _run`; `web/store.py · _match` | Worker menghitung pada salinan revisi tertentu. Saat menulis, revisi diperiksa kembali agar hasil lama tidak mengganti data terbaru. |
| Audit dan versioning | `web/store.py · assignment_diff, restore_schedule` | Bandingkan penghuni kursi dua versi. Restorasi memeriksa kembali hasil terhadap data acara aktif sebelum membuat revisi. |
| Eksperimen algoritma | `scripts/benchmark_v2.py · main` | Metode diberi input dan anggaran sama. Catat status, waktu median, jumlah node dan jumlah pelanggaran. |

## Latihan penjelasan lima menit

1. Hitung dengan tangan kelayakan perpindahan dari Aula (selesai 10.00) ke Lobi (mulai 10.10) bila istirahat 5 menit dan perpindahan 10 menit. Tunjukkan cabang `_workload` yang menolak.
2. Di kasus jebakan greedy, tulis domain dua kursi awal. Jelaskan mengapa mengisi lebih dulu kursi yang hanya memiliki satu kandidat dapat menyelamatkan satu penugasan.
3. Jalankan uji `test_local_search_improves_idle_time_without_touching_locks` di `tests/test_engine.py`. Lacak bagaimana pertukaran penghuni Z mengurangi waktu tunggu dan mengapa dua kunci tetap sah.
