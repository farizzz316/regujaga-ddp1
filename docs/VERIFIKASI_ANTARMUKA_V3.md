# ReguJaga V3 · hasil implementasi dan verifikasi

Perubahan berangkat dari `main` pada `bbc51edab1cb673d9639271487c5d91a52927990`. Keempat PR terdahulu telah digabungkan. Seluruh branch pengembangan yang ditemukan saat inspeksi tercakup dalam sejarah baseline itu. Branch kerja `feat/regujaga-v3-premium-creative-engineering` berisi perubahan panduan, antarmuka dan pengujian. Perubahan ditulis dengan identitas OpenAI Codex. [Bandingkan seluruh file](https://github.com/farizzz316/regujaga-ddp1/compare/bbc51edab1cb673d9639271487c5d91a52927990...feat/regujaga-v3-premium-creative-engineering)

## Dari jadwal ke tindakan

| Area | Perubahan yang dapat diperiksa |
|---|---|
| Panduan dan acara | Buka panduan dari daftar acara kosong atau bilah navigasi. Satu shift demo menerangkan mengapa posisi dapat kosong sekalipun ada relawan. Tombol membuat acara memakai generator dan parameter yang ditampilkan. Masuk kembali melalui halaman utama membuka acara aktif seperti sebelumnya. |
| Navigasi dan command center | Sidebar desktop bisa diringkas dan mengingat pilihan. Pada ponsel tersedia drawer dan jalur navigasi HTML ketika skrip dimatikan. Indeks cakupan membuka pemeriksaan setiap kursi. Klik sesi pada grafik untuk membuka linimasa dengan interval tersebut. |
| Relawan, posisi dan matriks | Profil menampilkan penggunaan kapasitas tugas dan menit. Filter divisi dan prioritas bisa digabungkan. Pilihan massal menyorot baris. Header dan kolom identitas menetap di matriks saat bergulir. Select sorotan graf menampilkan hubungan satu kursi pada saksi matching yang sama dengan tabel. |
| Papan jadwal | Ringkasan seluruh acara dapat membuka posisi terisi, kosong atau terkunci. Pilihan sesi, pencarian dan status dapat digabungkan. Filter bertahan setelah membuka posisi, mengubah penempatan atau kembali ke papan. Blok dan legenda membedakan kursi kosong dari penugasan. |
| Insiden, pemulihan dan alternatif | Cakupan kedua rencana dibaca dengan penyebut yang sama. Tautan membuka rincian perubahan dan serah terima. Tampilan sebelum/sesudah serta ringkasan usulan terpilih mendahului persetujuan. Data mutasi tetap melalui pemeriksaan revisi server. |
| Ketahanan dan cadangan | Sebelum uji, koordinator melihat jumlah relawan aktif dan target kursi kritis. Hasil menunjuk satu skenario dengan cakupan kritis terendah di antara yang sudah diuji, beserta status pembuktiannya. Tautan mengisi relawan absen untuk uji profil cadangan. |
| Lab dan simulator | Navigasi langsung ke pilihan jadwal. Putar dan jeda melengkapi penggeser serta tombol langkah. Seed tampil pada hasil simulasi sehingga percobaan dapat diulang. |
| Kehadiran dan impor | Tombol check-in dan check-out memperoleh sasaran sentuh 44 px. Status tertulis di setiap baris. Tahap impor memperlihatkan kapan data sedang dipilih, ditinjau dan dikonfirmasi. Impor CSV/XLSX, pemetaan kolom serta transaksi menggunakan alur server yang ada. |
| Riwayat, laporan, backup dan pengaturan | Tautan bagian mempercepat pindah antara revisi, draf dan audit. Lembar laporan membawa identitas acara, revisi dan filter ke hasil cetak. Persetujuan restore dan area arsip memakai penanda khusus. |

Arah terpilih, token, sumber riset 21st.dev, lisensi, keputusan penggunaan grain, alternatif efek, dan pemetaan motion per halaman tersedia di [Riset desain](CREATIVE_DESIGN_RESEARCH.md), [Sistem desain](DESIGN_SYSTEM.md), dan [Sistem gerak](MOTION_DESIGN_SYSTEM.md).

## Bukti sebelum dan sesudah

Semua tangkapan di bawah berasal dari Chromium dengan dataset **Keterampilan Langka**, delapan relawan, seed 42. Tangkapan perbandingan memakai preferensi gerak berkurang untuk keadaan akhir yang stabil. Panduan merupakan rute baru. Rekaman tersendiri memakai gerakan normal. [Panduan desktop](ui/v3/welcome-1440.webp) · [Panduan ponsel](ui/v3/welcome-360.webp) · [Rekaman alur demo, 10 detik](ui/v3/alur-demo.webm)

| Tampilan | Baseline | Hasil |
|---|---|---|
| Pusat operasi 1440 px | [Sebelum](ui/v3/baseline-dashboard-1440.webp) | [Sesudah](ui/v3/dashboard-1440.webp) |
| Pusat operasi 360 px | [Sebelum](ui/v3/baseline-dashboard-360.webp) | [Sesudah](ui/v3/dashboard-360.webp) |
| Linimasa | [Sebelum](ui/v3/baseline-agenda-1440.webp) | [Sesudah](ui/v3/agenda-1440.webp) |
| Hasil N−1 | [Sebelum](ui/v3/baseline-n1-1440.webp) | [Sesudah](ui/v3/n1-1440.webp) |
| Kelompok kursi dan kandidat | [Sebelum](ui/v3/baseline-graph-1440.webp) | [Sesudah](ui/v3/graph-1440.webp) |
| Pemulihan | [Sebelum](ui/v3/baseline-recovery-1440.webp) | [Sesudah](ui/v3/recovery-1440.webp) · [Rincian](ui/v3/handover.webp) |

## Hasil pengujian lokal

| Pemeriksaan | Hasil |
|---|---|
| Python 3.12.14, Linux | Baseline 141/141 dan branch 143/143 dengan display Xvfb, termasuk tiga tes Tkinter. Tes tambahan memeriksa GET panduan berulang dan penyaringan interval. Suite mencakup oracle solver, integritas revisi, impor, restore, rute Flask, dan aturan penugasan. |
| Alur end-to-end | `browser_smoke.py` lulus. Mencakup pembuatan acara, pengubahan relawan/shift, optimasi, jejak, laporan/cetak, impor XLSX, draf, penguncian, simulasi, N−1, uji profil cadangan, pemulihan, kehadiran, backup dan restore database uji. CSV juga diuji dalam suite integrasi dan ekspor browser. |
| Responsif | 26 keadaan pada 360×800, 390×844, 768×1024, 1024×768, 1366×768, 1440×900 dan 1920×1080. Seluruh 182 tampilan memiliki satu judul utama, tanpa overflow dokumen atau galat konsol/JS yang terdeteksi. Tabel lebar dapat digulir di dalam wadah. Baseline diperiksa pada 50 keadaan di dua ukuran. |
| Aksesibilitas | 26 audit axe-core pada 13 keadaan di 360 dan 1440 px memakai aturan WCAG A/AA yang didukung. Nol pelanggaran terdeteksi. Uji keyboard meliputi drawer, Escape, pengembalian fokus, pencari menu serta penggeser. Uji pembaca layar dengan operator manusia dan perangkat fisik masih diperlukan untuk penilaian lebih luas. |
| Motion, fallback dan aset | Chromium 156.0.8078.79 memeriksa pemisahan kata, masuknya judul kedua setelah gulir, pembongkaran Lenis saat preferensi sistem berubah, nilai akhir cakupan, persistensi sidebar, sorotan graf, putar/jeda dan rincian pemulihan. Panduan menuju acara dan papan juga dapat dijalankan saat bundel diblokir atau semua skrip dimatikan. Nol permintaan eksternal pada alur motion normal yang dipantau. |
| Kinerja laboratorium | Satu pengamatan localhost pada 1366×768 dengan gerak aktif menghasilkan LCP 988 ms dan CLS 0,0047 untuk panduan. Pusat operasi menghasilkan LCP 644 ms dan CLS 0,00053. Sampel tersebut direkam selama pengujian, tanpa throttling jaringan. INP lapangan, persentil pengguna, Lighthouse dan laju bingkai belum diukur. |
| Build dan distribusi | Bundel panduan 138.797 byte, bundel operasi 9.692 byte sebelum kompresi transfer. Halaman papan dan laporan hanya memerlukan skrip biasa. Wheel Python diperiksa untuk template panduan, kedua stylesheet dan kedua bundel. Launcher Windows dipertahankan. Uji klik launcher dan cetak dari perangkat fisik belum dilakukan. |
| Benchmark Python | Kedua skrip benchmark selesai. Percobaan interpreter dengan profil sesuai membuktikan minimum satu tambahan. Profil lain tidak cukup sampai batas tiga. Pada data besar sebagian skenario melampaui anggaran. Waktu solver bergantung batas dan beban mesin. |

## Mengulangi pemeriksaan

Jalankan aplikasi dengan `python run_web.py` setelah memasang `requirements.txt`. Untuk pengujian browser, pasang Playwright Python di lingkungan pengembang, sediakan Chromium dan jalankan `npm ci` untuk memperoleh axe-core. Pada Linux tanpa display, gunakan Xvfb untuk tes Tk. [Instalasi Windows](INSTALASI_WINDOWS.md) · [README](../README.md)

```sh
python -m unittest discover -s tests -v
python scripts/browser_smoke.py --chromium /usr/bin/chromium
python scripts/visual_review.py --chromium /usr/bin/chromium --axe node_modules/axe-core/axe.min.js --output test-results/visual
python scripts/motion_review.py --chromium /usr/bin/chromium --output test-results/motion
python scripts/benchmark_v2.py
python scripts/benchmark_planning.py
```

## Batas dan finalisasi kelompok

Solver Python, model kendala, anggaran pencarian, database dan format impor memakai implementasi baseline. Cakupan terendah merujuk pada skenario yang diuji. Status *belum pasti* dan *belum diuji* tetap terlihat. Bukti minimum cadangan berlaku pada profil, target dan batas eksplorasi yang dipilih. Heatmap probabilitas, WebGL dekoratif dan navigasi radial tidak diimplementasikan. [Batas algoritma](ALGORITMA_DAN_KENDALA.md) · [Matriks V3](V3_COMPLIANCE_MATRIX.md)

Untuk tinjauan kelompok, buka satu kursi dari grafik sesi, kembali ke filter yang sama lalu ikuti satu kasus kekurangan dari N−1 ke uji cadangan. Anggota dapat menjelaskan aliran GET Jinja, parameter sesi, pemilihan hasil solver, dan validasi pada POST persetujuan. Sebelum pengumpulan, coba launcher di laptop yang akan dipakai, rekam video maksimal 15 menit, dan lakukan validasi dengan koordinator bila tersedia. Uji otomatis dan inspeksi desain ini belum mencakup validasi pengguna nyata. [Skenario video tim](SKENARIO_DEMO.md) · [Pemetaan materi](PEMETAAN_MATERI_DDP1.md)
