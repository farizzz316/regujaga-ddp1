# Atlas Penugasan

Pada Botanical Command, enam dari sepuluh posisi terisi tampil sebagai angka dan cincin. Atlas memperlihatkan sepuluh posisi yang menghasilkan angka itu. Batang utuh menunjukkan penempatan, garis putus menunjukkan kursi kosong, dan panjang masing-masing mengikuti menit shift. Memilih posisi membuka detail dari server. Pada pratinjau insiden, simpul tengah memakai ID kursi yang sama untuk menghubungkan petugas lama dan calon penggantinya.

![Studi tiga arah visual](ui/atlas/directions.webp)

## Keputusan komposisi

Botanical memakai judul serif dan spesimen daun. Studi meja kendali mengutamakan angka besar dan sumbu sejajar, cocok untuk membaca jam secara cepat. Atlas dipilih karena simpul dan interval bisa menjelaskan keputusan di panduan, papan, dan insiden dengan tata letak berbeda. Warna dasar berupa tinta ungu, kertas gading dan kuning untuk tindakan berikutnya. DM Sans lokal melayani judul dan tabel. Teks monospace membedakan waktu dan identitas posisi. [Prototipe pembuka](ui/atlas/prototype.webp) · [Hasil integrasi](ui/atlas/cover.webp)

| Referensi yang diperiksa di Chromium | Pengamatan dan keputusan |
|---|---|
| [Effica rostering](https://effica.com.au/ndis-rostering-software) dan [FullCalendar Timeline](https://fullcalendar.io/docs/timeline-view) | Effica memperlihatkan kelompok baris di kiri dan blok waktu di kanan. Atlas memakai label posisi tetap dan memberi koordinator cara menyorot interval yang bersinggungan. |
| [Observable Plot Link](https://observablehq.com/plot/marks/link) | Contoh mark menempatkan kedua ujung hubungan di koordinat yang dapat dibaca. Diagram pemulihan memakai satu kolom petugas di setiap sisi. Garis putus berakhir pada label Kosong. Tautan kursi dapat difokuskan dan dibuka. |
| [Linear Timeline](https://linear.app/docs/timeline) dan [Raycast Quicklinks](https://manual.raycast.com/quicklinks) | Dokumentasi memisahkan konteks navigasi dari objek yang diperiksa. Rel gelap menjaga kelompok navigasi stabil. Alur dari diagram posisi ke detail dan Ctrl+K tetap berupa tautan. |
| [Codrops Tutorials](https://tympanus.net/codrops/category/tutorials/) dan [Motion Examples](https://motion.dev/examples) | Komposisi grafis besar dan fokus pada satu interaksi mengilhami studi tiga lintasan. Radio HTML mengubah jalur aktif melalui CSS. Bentuk dan pilihan tetap bisa dibaca dengan gerak minimal. |

Penelusuran juga membuka katalog TypeUI, Forest, Awwwards Typography, Carbon, Visio, dan contoh komponen Command. Beberapa halaman dinamis hanya merender kerangka atau indikator muat pada tangkapan. Permintaan Dribbble COR-7 menghasilkan HTTP 202. Keputusan di atas memakai tampilan atau dokumentasi yang dapat diperiksa. Ilustrasi, diagram dan ikon identitas dibuat untuk proyek ini. Referensi dipakai untuk menilai pola, tanpa mendistribusikan aset situs rujukan. Dependensi aplikasi dan lisensinya tetap tercatat pada paket yang disertakan.

## Hasil implementasi

- **Panduan.** Pilih satu kursi untuk melihat rute Nara. Ini latihan ilustratif dengan satu pilihan aktif. Tombol hitung menjalankan contoh Python sebelum menyajikan tiga snapshot sebenarnya.
- **Pusat operasi.** Peta memuat maksimal 12 posisi pertama menurut waktu dan ID. Skala waktu mengikuti interval yang terlihat. Angka cakupan tetap memakai seluruh posisi acara. Tautan ke linimasa membuka papan lengkap.
- **Papan.** Pilih posisi acuan untuk menyorot interval pada hasil filter saat ini. Dua interval bersinggungan bila masing-masing mulai sebelum interval lain selesai. Dua shift yang berurutan tepat pada batas memiliki irisan nol. Sorotan tidak menyimpulkan seorang relawan melanggar kendala.
- **Insiden.** Peta memperlihatkan hingga sepuluh perubahan per usulan. Replay memilih kursi yang sama pada peta dan ringkasan tiga keadaan. Daftar rincian mencakup semua perubahan. Grafik menghubungkan snapshot dan tidak merekonstruksi langkah pencarian solver. [Peta alih tugas](ui/atlas/exchange.webp)
- **Ketahanan dan cadangan.** Kartu skenario menghubungkan status pencarian dengan jumlah kritis terisi bila diketahui. Tindakan membuka baris bukti atau membandingkan profil. Rasio cadangan memakai penyebut hasil dari backend.
- **Matriks dan relawan.** Graf matching memperoleh area tersendiri di samping pemilih kursi. Profil relawan mempunyai pita ketersediaan satu hari dengan interval tertulis di bawahnya.
- **Lab.** Setiap tombol bernomor menunjuk tepat satu catatan dalam trace aktual. Ke awal, pilihan langkah, tempo dan putar/jeda saling memperbarui. Batas asli capture tetap 32 langkah. [Studio keputusan](ui/atlas/studio.webp)

## Galeri

Kolom gambar menunjukkan versi pra-Botanical, Botanical pada main, dan Atlas. Fixture Keterampilan Langka memakai delapan relawan dan seed 42. Desktop memakai viewport 1440 × 900 dan ponsel 390 × 844. Pengambilan dilakukan pada data sementara. Gambar pra-Botanical berasal dari sesi perbandingan versi Codex dengan fixture yang sama.

[Panduan](ui/atlas/welcome.webp) · [Dashboard](ui/atlas/dashboard.webp) · [Papan](ui/atlas/board.webp) · [Relawan](ui/atlas/volunteers.webp) · [Insiden](ui/atlas/recovery.webp) · [N−1](ui/atlas/resilience.webp) · [Cadangan](ui/atlas/reserves.webp) · [Matching](ui/atlas/graph.webp) · [Lab](ui/atlas/lab.webp) · [Ponsel](ui/atlas/mobile.webp)

## Pengujian dan batas bukti

Baseline GitHub diverifikasi pada `10cc42396269ab78f49d8b0ecc182928d46bed3c` setelah merge PR #7. Gunakan prosedur berikut dari akar checkout. Playwright, axe lokal dan Xvfb hanya diperlukan saat menjalankan pengujian terkait.

```sh
npm ci
npm run build
python -m unittest discover -s tests -v
python scripts/browser_smoke.py
python scripts/motion_review.py --record --output test-results/atlas-motion
python scripts/visual_review.py --axe node_modules/axe-core/axe.min.js --output test-results/atlas-audit
python scripts/compare_interfaces.py --output test-results/atlas-gallery
python scripts/compare_interfaces.py --timings-only --output test-results/atlas-performance
```

Runtime Python menyajikan hasil build lokal. Modul panduan memuat animasi ekspresif hanya saat mode Penuh digunakan. Mode Minimal tetap mendukung pemilih jalur dan cerita. Pengujian motion memeriksa perubahan preferensi saat halaman sudah terbuka, kegagalan bundel dan navigasi tanpa JS. Audit sebelumnya menemukan area klik pada peta terlalu rapat dan kontras dua kontrol terlalu rendah. Area klik diperbesar dan warna kontrol diperbaiki. Pengukuran lab memakai Chromium. Pengujian pembaca layar fisik, manfaat bagi koordinator, INP lapangan dan penilaian estetika independen masih terbuka. Implementasi dan QA dibantu Codex.

Baseline dan branch Atlas masing-masing lulus 147 uji Python dengan Tkinter aktif. Smoke test Chromium menelusuri impor XLSX, optimasi, persetujuan pemulihan, N−1, simulasi, draf, kehadiran dan restore. Audit 26 keadaan pada tujuh lebar memeriksa heading dan overflow. Pemindaian axe memakai 13 keadaan pada 360 dan 1440 px. Enam pemeriksaan lanjutan membuka cerita, graf insiden dan jejak aktual pada kedua lebar tersebut. Warna ID kursi pada replay diperjelas setelah pemeriksaan lanjutan. [Rekaman tindakan](ui/atlas/demo.webm)

Pengukuran peramban di bawah ini memakai tiga konteks Chromium baru per halaman pada masing-masing checkout, viewport 1440 × 900, localhost dan mode Penuh. Tabel melaporkan median LCP dan CLS selama jendela pengamatan serta byte aset dari Resource Timing.

| Versi | Halaman | LCP ms | CLS | Byte aset |
|---|---|---:|---:|---:|
| Botanical | welcome | 528 | 0.0032 | 407736 |
| Botanical | dashboard | 540 | 0.0010 | 260529 |
| Atlas | welcome | 384 | 0.0062 | 409439 |
| Atlas | dashboard | 416 | 0.0003 | 253662 |
