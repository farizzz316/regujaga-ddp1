# Merancang ruang kerja koordinator

Arah ruang kerja V3 adalah **Kinetic Precision**. Lembar shift pada panduan memperkenalkan keterbatasan kandidat melalui data yang bisa dicoba. Tautan dari grafik sesi ke kursi, warna cakupan, perilaku gerak, lisensi dan pertimbangan alternatif dijelaskan dalam keputusan desain terbaru. [Riset V3](docs/CREATIVE_DESIGN_RESEARCH.md) · [Sistem desain](docs/DESIGN_SYSTEM.md) · [Gerak](docs/MOTION_DESIGN_SYSTEM.md)

## Riwayat rancangan sebelumnya


ReguJaga membantu koordinator menjawab tiga pertanyaan sepanjang acara. Kursi mana yang belum terisi? Apa akibatnya jika seseorang absen? Siapa yang perlu berpindah bila usulan diterapkan? Antarmuka berangkat dari keputusan tersebut. Pada dashboard, misalnya, **60%** disertai **6 dari 10 posisi terisi** dan tautan langsung ke posisi kosong.

## Cara membaca aplikasi

| Saat koordinator bekerja | Tujuan di navigasi | Keputusan |
|---|---|---|
| Menyiapkan acara | Acara | Pilih acara, jam, relawan dan kebutuhan posisi. |
| Menyusun jadwal | Penjadwalan | Periksa matriks, jalankan metode, periksa draf atau terapkan. |
| Sebelum hari pelaksanaan | Ketahanan | Uji satu orang absen dan ukur dampak profil cadangan. |
| Saat petugas berhalangan | Saat acara | Catat kehadiran, bandingkan dua rencana, konfirmasi. |
| Sesudah pelaksanaan | Arsip | Telusuri revisi, unduh laporan atau pulihkan cadangan. |

Latar terang dan garis tipis memberi ruang bagi tabel. Hijau tua menandai tindakan serta cakupan, kuning dipakai untuk perhatian dan merah bata untuk kekurangan terbukti. Nama, waktu, penyebut dan status tertulis tetap dapat dibaca tanpa membedakan warna. Data terperinci tersedia saat koordinator membuka kursi, skenario atau riwayat.

Perubahan UI menggunakan rute Flask dan formulir Jinja yang sudah ada. Python memeriksa penempatan, kunci, revisi dan kelayakan tiap usulan. JavaScript hanya menambahkan interaksi seperti filter instan dan navigasi langkah. Aplikasi, font dan basis data bekerja lokal setelah instalasi.

## Dokumen kerja

- [Sistem desain dan pemeliharaan](docs/DESIGN_SYSTEM.md)
- [Referensi desain, perangkat dan prototipe Figma](docs/DESIGN_REFERENCES.md)
- [Audit awal dan rubrik evaluasi](docs/UX_AUDIT.md)
- [Perubahan per halaman](docs/UI_UX_IMPROVEMENTS.md)
- [Perbandingan gambar dan QA](docs/VISUAL_QA.md)
- [Aksesibilitas](docs/ACCESSIBILITY.md)
