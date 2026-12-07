# Riwayat perubahan

## Organic Intelligence · Rilis Final & QA (Desember 2026)

- **Validasi media nyata dengan Pillow:** `src/regujaga/web/media.py` melakukan dekode penuh PNG/JPEG/WebP (`verify()` + `load()`), menolak berkas terpotong/rusak/header-only, mencegah decompression bomb (`MAX_DECODED_PIXELS`), memvalidasi konsistensi MIME-ekstensi, serta membersihkan metadata sensitif (EXIF/orientasi/trailing bytes).
- **Perbaikan keakuratan Lab & editor peta:** `board.py` dan `board_lab.html` memperbaiki deteksi kedaluwarsa benchmark (`_is_benchmark_stale`) agar tidak memunculkan peringatan palsu pada revisi penyimpanan benchmark itu sendiri; `dashboard.html` memperbarui `step="0.01"` pada koordinat marker agar hasil drag-and-drop tersimpan bersih; `dashboard.py` mengetatkan validasi koordinat marker (`isfinite`); `core.js` dan `dashboard-motion.js` menambahkan probe dekode browser sebelum pratinjau unggahan; `maps.py` dan `organic.css` mencegah pemotongan label penanda serta pembungkus angka langkah pada Lab trace.
- **Aksesibilitas WCAG 2.2 AA:** Perbaikan struktur `<dl>` KPI (`dashboard.html`) dan ringkasan kehadiran (`ops_attendance.html`), label aksesibel tautan matriks (`dashboard.html`), ukuran target sentuh tumpukan avatar (`organic.css`), dan atribut gambar kosong pada drawer profil (`base.html`), menghasilkan **0 pelanggaran `axe-core` 4.14.1** di 20 audit desktop/ponsel.
- **Dokumentasi & QA akhir:** Penambahan `CONTRIBUTING.md`, `docs/ANTIGRAVITY_HANDOFF.md`, pembaruan matriks kepatuhan, 19 tangkapan layar final di `docs/ui/final/`, serta verifikasi penuh 156+ regression tests dan 56 cek viewport Chrome CDP.

## Botanical Command · Immersive Edition · kandidat V3

- Panduan dapat menghitung pemulihan contoh sebelum pengguna memilih membuat acara.
- Papan menerima rentang waktu bersama sesi, tampilan, pencarian dan status. Pengguna dapat membuka posisi dari indeks atau jam pada grafik.
- Pratinjau insiden menampilkan tiga keadaan per kursi. N−1 membuka rincian skenario, profil cadangan memperlihatkan keterampilan dan intervalnya, serta pemutar jejak memiliki tiga tempo.
- Launcher web baru memakai nama **JALANKAN_REGUJAGA.bat** dan meneruskan ke launcher kompatibilitas V2. Versi paket Python tetap mengikuti rilis sebelumnya. [Perbandingan dan QA](docs/BOTANICAL_COMMAND.md)

## Panduan interaktif dan ruang kerja V3 · sebelum rilis

- Panduan dapat dibuka terpisah. Contoh shift, indeks kursi dan tautan grafik sesi memakai data yang dapat ditelusuri.
- Pemeriksaan sesi mempertahankan filter saat kembali dari kursi. Hasil satu absensi terendah mengarah ke profil cadangan. Dampak rencana pemulihan muncul sebelum persetujuan.
- Matriks mendapat sorotan hubungan kursi. Jejak solver dapat diputar dan dijeda. Tindakan harian mendukung preferensi gerak berkurang. [Bukti pengujian](docs/VERIFIKASI_ANTARMUKA_V3.md)

## Antarmuka koordinator · sebelum rilis

- Pusat operasi menampilkan rasio terisi dan tindakan yang dapat dilakukan. Menu mengikuti urutan menyiapkan acara, menjadwalkan, menguji ketahanan, mencatat pelaksanaan dan membuka arsip.
- Linimasa menempatkan shift pada sumbu jam. Pemeriksaan kursi dan penguncian mempertahankan filter ketika koordinator kembali. Matriks menunjukkan graf serta tabel saksi kekurangan yang dihitung solver kapasitas.
- Hasil N−1 dapat difilter dan diteruskan ke uji cadangan. Dua proposal pemulihan dapat dibandingkan per metrik, dan jejak Lab memiliki penggeser langkah.
- Formulir impor, penanda validasi, pencarian kehadiran, perbandingan revisi dan tata cetak diperbarui. Font, ikon dan lisensi tersedia lokal.
- Pengujian browser tambahan mencakup alur pengembalian cadangan, termasuk perlindungan catatan check-out. [Bukti visual dan QA](docs/VISUAL_QA.md)

## Branch perencanaan cadangan · sebelum rilis

- Matriks menghitung matching maksimum per interval dan menunjukkan kelompok kursi yang bersaing mendapatkan relawan yang sama.
- Uji N−1 mengukur cakupan semua kursi Critical ketika satu relawan aktif absen. Perbandingan cadangan menguji penambahan salinan satu profil dengan batas pencarian eksplisit.
- Pratinjau pemulihan mengelompokkan perpindahan relawan dan kursi. Penempatan yang sudah selesai dipertahankan dalam keputusan berikutnya.
- Impor menerima CSV interval, CSV v1 dan XLSX dua sheet. Tersedia templat, pemetaan kolom dan konfirmasi atas pratinjau SQLite. Pemetaan jam untuk slot v1 digunakan kembali pada impor berikutnya.

- Lab membandingkan ketahanan langsung lima hasil solver dan jadwal aktif. Rekomendasi dapat ditinjau sebagai draf. Untuk acara kecil, telusuri jejak MRV/LCV aktual.
- Dashboard mengarahkan koordinator ke langkah persiapan berikutnya dan memisahkan cakupan kritis, kapasitas serta konflik.

## 2.0.0 — Desember 2026

- Antarmuka web lokal berbahasa Indonesia untuk pengelolaan beberapa acara. Data, revisi, draf dan transaksi memakai SQLite.
- Penjadwalan berbasis interval nyata dengan prioritas, level keterampilan, ketersediaan, istirahat, perjalanan, batas durasi, kunci dan target pemerataan.
- Lima metode dapat dibandingkan pada data yang sama. Papan menampilkan penempatan manual serta penjelasan kandidat.
- Pemulihan insiden dengan dua alternatif, persetujuan revisi, kehadiran per shift dan simulasi berulang dengan seed.
- Laporan operasional, cetak HTML, CSV, backup JSON per acara dan backup SQLite. Impor CSV dari versi desktop melalui pratinjau.
- Suite menguji inti algoritma, basis data dan alur HTTP. Pemeriksaan browser tambahan tersedia lewat `scripts/browser_smoke.py`.

## Versi desktop

Model slot diskret, tiga dataset CSV, GUI Tkinter dan demo CLI dapat dijalankan melalui entry point lama. [Panduan desktop](docs/DESKTOP.md)
