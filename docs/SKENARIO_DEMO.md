# ReguJaga dalam 14 menit

**Tujuan rekaman.** Tunjukkan bagaimana koordinator mengetahui kursi mana yang terancam, menemukan kebutuhan cadangan, dan mengubah jadwal tanpa menimpa data lama. Semua orang dan penugasan yang tampil berasal dari data sintetis. Pembagian narasi merupakan usulan untuk latihan. Masing-masing anggota perlu memahami, mencoba dan membawakan bagiannya sendiri.

## Bagian 1 · Latar belakang masalah · 00:00–02:30

| Waktu | Layar | Naskah pembicara |
|---|---|---|
| 00:00–00:55 | Adam menampilkan judul studi konferensi Indonesia, tahun acara dan tahun publikasi. | “Dalam studi ASEAN For The People Conference 2025, satu koordinator dan empat relawan memberi keterangan. Penempatan mempertimbangkan pengalaman dan bahasa. Perubahan jadwal dan kelelahan muncul selama acara. Peneliti menyarankan personel cadangan serta jeda terstruktur.” |
| 00:55–01:45 | Hanif menampilkan tiga kursi interpreter dan profil V001 pada acara demo. | “Bagaimana kalau sesi simultan membutuhkan tiga interpreter, tetapi satu orang saja yang memenuhi syarat? Ini contoh sintetis, terpisah dari orang yang diwawancarai peneliti. Koordinator perlu tahu siapa yang dapat mengganti V001 sebelum hari acara.” |
| 01:45–02:30 | Adam menyorot perbandingan satu baris per alat. | “SignUpGenius memudahkan pendaftaran, VolunteerLocal dan Better Impact menangani shift dan kehadiran. Spreadsheet cocok untuk daftar kecil. Pada ReguJaga kita mengikuti keputusan yang berbeda, dari benturan keterampilan sampai bukti apakah satu cadangan cukup.” |

## Bagian 2 · Demo aplikasi langsung · 02:30–08:30

Siapkan acara **Keterampilan Langka**, **4 relawan**, **seed 42** dari Daftar acara. Mulai dengan salinan baru setiap pengambilan gambar. Pastikan data saat ini tampil di layar dan perbesar teks ID.

| Waktu | Layar dan tindakan | Naskah pembicara |
|---|---|---|
| 02:30–03:20 | Hanif menunjukkan profil V001, interval dan Matriks kapasitas. Buka **Periksa hubungan kursi dan kandidat**. | “P001, P002 dan P003 serentak pukul 08.00–09.30. Ketiganya terhubung ke V001. Berapa pun pembagian ketiga kursi, sedikitnya dua di antaranya kosong.” |
| 03:20–04:20 | Fariz mengoptimalkan papan, menunjukkan status pencarian dan menerapkan draf. Tunjuk P003. | “P003 berprioritas Critical. Lihat siapa yang ditempatkan di sana dan berapa kursi lain yang tetap kosong. Klik terapkan untuk menjadikan jadwal acuan.” |
| 04:20–05:30 | Adam menjalankan N−1 di Perencanaan cadangan, membuka baris V001. | “Setiap baris menguji satu orang berbeda pada salinan jadwal. Bandingkan hasil V001 dengan orang yang tidak memegang kursi kritis. Baca jumlah dicoba, yang masih belum pasti dan yang belum diuji.” |
| 05:30–06:30 | Hanif memilih absen V001, profil V001, batas tambahan dua orang. Bandingkan nol dan satu. | “Kandidat hipotetis mewarisi keterampilan dan ketersediaan profil ini. Periksa batas bawah dan atas untuk target seluruh Critical. Kebutuhan mengisi ketiga kursi interpreter adalah pertanyaan lain.” |
| 06:30–07:45 | Fariz membuka Pusat insiden, memilih pembatalan V001, lalu menunjukkan perbandingan kedua rencana. | “Cadangan tadi hanya simulasi. Pada data aktif V001 benar-benar dibatalkan. Mari lihat kursi yang berubah dan siapa yang perlu dihubungi. Dua mode dapat memberikan jadwal yang sama.” |
| 07:45–08:30 | Hanif menyetujui satu rencana, menunjukkan revisi di Riwayat dan satu baris pada laporan CSV. | “Baru setelah diterapkan jadwal berubah. Kita dapat menelusuri penghuni lama dan baru pada riwayat. Baris kosong di laporan membantu koordinator menentukan tindak lanjut.” |

## Bagian 3 · Arsitektur dan solusi teknis · 08:30–14:00

| Waktu | Layar dan file | Naskah pembicara |
|---|---|---|
| 08:30–09:25 | Hanif. Diagram [arsitektur](ARSITEKTUR.md), `web/planning.py:overview`, `web/templates/planning.html`, `web/store.py:save_event`. | “Flask memuat acara berdasarkan ID. Jinja menampilkan hasil dari Python. Perencanaan bekerja pada salinan tanpa menyimpan perubahan. Saat menulis, SQLite mengikat revisi dan data pada satu transaksi.” |
| 09:25–10:35 | Fariz. `engine.py:solve`, fungsi bersarang `search`, `objective`. | “Greedy memilih calon pertama. Optimized memulai dari kursi dengan opsi paling sedikit, mengurutkan calon menurut opsi yang hilang, dan memangkas cabang yang tidak dapat menandingi cakupan terbaik. Cabang kosong tetap dicoba. Batas node mengakhiri pencarian tanpa bukti optimum.” |
| 10:35–11:30 | Adam. Matriks tadi berdampingan dengan `capacity.py:_matching` dan `resilience.py:_scenario`. | “Satu relawan hanya dapat dipasangkan sekali dalam interval ini. Matching memberi batas kapasitas interval. Uji N−1 memakai jadwal seluruh acara, termasuk jeda dan perjalanan. Tunjukkan satu saksi atau status kekurangan yang tampil.” |
| 11:30–12:20 | Hanif. `tests/test_store.py:test_rollback_even_after_snapshot_insert` dan `tests/test_engine.py:oracle`, hasil suite/CI. | “Tes pertama menggagalkan transaksi sesudah snapshot masuk dan memeriksa rollback. Oracle kecil mengenumerasi penugasan secara independen. Buka hasil CI Windows dan Ubuntu pada commit yang sedang ditunjukkan.” |
| 12:20–13:15 | Fariz. [Grafik dan tabel benchmark](BENCHMARK_V3.md), sorot dataset jebakan, lalu festival. | “Pada tujuh kursi, greedy mengisi empat. Optimized membuktikan lima dengan 468 node. Pada dataset lebih besar, baca status meskipun semua kursi sudah terisi. Waktu di tabel adalah waktu komputasi.” |
| 13:15–14:00 | Adam menutup dengan jadwal sebelum/sesudah, lalu tiap anggota terlihat atau terdengar sesuai perannya. | “Koordinator kini tahu kursi mana yang kosong dan profil mana yang dapat menolong. Ketersediaan orang nyata tetap harus dikonfirmasi. Baca data uji, sumber literatur, dan batas model pada README.” |

Nama fungsi tes pada tabel merujuk ke metode kelas unittest. Nama modul aplikasi di tabel relatif terhadap [src/regujaga](../src/regujaga/). Tautan pembanding tersedia dalam [kajian masalah](LANDASAN_MASALAH.md) dan [analisis produk](ANALISIS_KOMPETITIF.md).

## Checklist produksi dan penyerahan

- [ ] Ketiga anggota mencoba tindakan yang akan dibawakan, mencocokkan angka pada layar dan memastikan audio masing-masing jelas.
- [ ] Tutup notifikasi, sembunyikan akun serta data pribadi, pakai data demo baru dan rekam teks yang dapat dibaca pada resolusi tayang.
- [ ] Rekam segmen 2:30 + 6:00 + 5:30. Potong jeda atau ulang pengambilan bila ekspor melebihi 14:00. Periksa awal, transisi dan akhir berkas.
- [ ] Unggah ke YouTube dengan akses publik atau tidak publik (*unlisted*). Uji tautan dari jendela privat tanpa login, lalu tambahkan URL aktual ke README dan formulir pengumpulan.
