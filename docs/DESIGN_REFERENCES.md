# Referensi dan perangkat desain

| Sumber yang dibaca | Observasi pada sumber | Keputusan ReguJaga |
|---|---|---|
| [IBM Carbon • Data table](https://carbondesignsystem.com/components/data-table/usage/) | Toolbar, pemilihan baris dan pengungkapan rincian mendukung pekerjaan dengan banyak baris. | Filter berada di atas data. Perubahan relawan massal menampilkan jumlah pilihan. Bukti skenario dapat dibuka per baris. |
| [Deputy • Scheduling](https://www.deputy.com/features/scheduling-software) | Produk menyajikan ketersediaan orang dan penjadwalan shift sebagai pekerjaan terkait. | Dari blok shift, koordinator dapat membuka pemeriksaan ketersediaan dan kandidat untuk posisi tersebut. |
| [W3C • Focus Not Obscured](https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum.html) | Elemen yang menerima fokus perlu tetap terlihat ketika lapisan atau navigasi menutupi halaman. | Uji fokus saat drawer terbuka, penutupan dengan Escape, dan perpindahan fokus kembali ke tombol awal. |
| [Nielsen Norman Group • 10 Usability Heuristics](https://www.nngroup.com/articles/ten-usability-heuristics/) | Visibilitas status, pencegahan kesalahan dan kendali pengguna merupakan dasar evaluasi heuristik. | Bedakan pratinjau dan persetujuan. Tampilkan nomor revisi, denominasi metrik dan langkah pemulihan jika masukan ditolak. |
| [Google Fonts • DM Sans](https://github.com/google/fonts/tree/main/ofl/dmsans) | Keluarga ini menyediakan font variabel dan lisensi SIL OFL. | Sajikan subset Latin WOFF2 dari aplikasi agar render sidang dan demo dapat berjalan luring. |

## Artefak Figma

File desain memuat sembilan variabel warna dan enam variabel jarak, dua varian tombol, baris hasil, komposisi N−1 dan perbandingan cadangan. Tombol prototipe menghubungkan dua komposisi. Varian ponsel 360 px menggunakan baris vertikal. Nilai contoh berasal dari acara sintetis *Keterampilan Langka* dengan delapan relawan dan seed 42. Pada skenario Nara absen, tambahan satu profil Nara menghasilkan 2/2 kursi kritis, dibanding 1/2 sebelum tambahan. Prototipe memuat skenario tetap. Aplikasi Flask menjalankan perhitungan terhadap acara aktif. Berkas desain menggunakan Inter, sedangkan aplikasi memakai DM Sans lokal. [Desain yang dapat diedit](https://www.figma.com/design/3c2LeBMa7zjIB3VPEWVg0E?node-id=1-27) · [Tangkapan aplikasi](VISUAL_QA.md)

## Penggunaan alat

| Perangkat yang dipakai | Pekerjaan dan hasil |
|---|---|
| Skill `redesign`, `ui-craft`, `ui-craft-dense-dashboard` | Audit komposisi, prioritas ringkasan, kepadatan tabel dan pemisahan tindakan dari informasi pendukung. |
| Skill `a11y-audit` dan `design-qa` | Menentukan pemeriksaan fokus, status, ukuran sasaran, render dan perbandingan layar. Eksekusi memakai Chromium, Playwright dan axe-core. |
| Firecrawl dengan panduan desain dan pengambilan sumber | Membaca dokumentasi publik dan panduan produk pada tabel referensi. |
| Figma dengan `figma-use`, `figma-create-new-file`, `figma-generate-library` dan `figma-generate-design` | Membuat file, variabel, komponen, instance dan koneksi prototipe. Memeriksa struktur elemen dan tujuan tombol. |
| Cloud Runtime, Git dan GitHub CLI | Memeriksa baseline, menguji aplikasi di lingkungan terisolasi, menerbitkan branch serta mengamati CI. |
| Python, Playwright, Chromium, axe-core, Xvfb dan ImageMagick | Menjalankan suite, mengambil tangkapan implementasi, membaca hasil otomatis dan mengompresi gambar dokumentasi. |

Evaluasi berikut bersumber dari inspeksi dan otomasi. Pengalaman koordinator nyata memerlukan sesi tersendiri. [Rencana validasi dengan pengguna](VALIDASI_PENGGUNA.md)
