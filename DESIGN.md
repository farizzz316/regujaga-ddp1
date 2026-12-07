# Merancang ruang kerja koordinator

Organic Intelligence memakai hijau hutan, permukaan gading, aksen lime, dan garis kontur emas. Command Center menampilkan denah per acara, cakupan posisi kritis per sesi, dan akses ke profil relawan. Atlas Penugasan mendokumentasikan tahap rancangan sebelumnya. Peta kursi dan interval, graf perubahan, sumber visual, serta pengujian dijelaskan dalam [rancangan Atlas](docs/ATLAS_PENUGASAN.md).

## Riwayat Botanical Command

Botanical Command memulai percakapan dengan satu pertanyaan yang bisa dijawab oleh solver. Pada contoh Keterampilan Langka, tiga kursi interpreter membutuhkan orang yang sama pada jam yang sama. Panduan memperlihatkan posisi mana yang memperoleh petugas, siapa yang kehilangan petugas setelah pembatalan Bima, dan siapa yang dapat mengambil alih. Koordinator dapat memeriksa contoh tanpa membuat acara.

Kertas pucat, tinta hijau tua, serat daun dan judul Instrument Serif menghubungkan panduan dengan ruang operasi. Pada tabel jadwal, jam dan identitas kursi mendapat lebih banyak ruang dibanding ilustrasi. Pada pratinjau insiden, tiga kolom menunjukkan urutan keadaan untuk satu kursi. Pada halaman N−1, nama orang membawa pengguna ke bukti skenarionya. [Perbandingan tiga versi](docs/BOTANICAL_COMMAND.md) · [Token komponen](docs/DESIGN_SYSTEM.md) · [Riset](docs/CREATIVE_DESIGN_RESEARCH.md)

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
