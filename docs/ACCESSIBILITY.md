# Aksesibilitas antarmuka

Audit terbaru memeriksa tampilan baru dan preferensi gerak yang berubah ketika halaman sedang terbuka. [Verifikasi antarmuka V3](VERIFIKASI_ANTARMUKA_V3.md)


Pada tujuh ukuran layar, audit memeriksa satu judul utama dan lebar dokumen. Pada desktop dan ponsel, axe-core menjalankan aturan bertag WCAG A/AA yang tersedia. Playwright juga menggunakan keyboard, memilih file, memeriksa fokus dan menyelesaikan alur perubahan data. [Metode dan jumlah pemeriksaan](VISUAL_QA.md)

| Kebutuhan | Perilaku yang diperiksa |
|---|---|
| Navigasi keyboard | Tab menuju tautan lewati navigasi dan kontrol. Tombol menu ponsel dibuka dengan Enter. Tab dan Shift+Tab tetap di drawer sampai Escape mengembalikan fokus. |
| Membaca tabel lebar | Wilayah tabel yang meluap menerima fokus dan nama yang dapat dibaca teknologi bantu. Linimasa memiliki label wilayah, label shift dan tampilan tabel tersendiri. |
| Menafsirkan status | Nama hasil, rasio, denominasi dan teks kekurangan tampil bersama warna. Graf mengulang hubungan kursi–relawan dalam tabel. |
| Kesalahan masukan | Validasi browser memberi teks di dekat kolom, `aria-invalid` dan `aria-describedby`. Setelah diperbaiki, pesan terkait dibersihkan. Server memeriksa domain, revisi dan jenis data kembali. |
| Umpan balik | Pilihan massal dan jumlah hasil filter menggunakan output hidup. Pencarian N−1 mengumumkan pekerjaan berjalan dan status saat anggaran habis. |
| Gerakan dan cetak | `prefers-reduced-motion` mematikan transisi dan animasi. Dalam media cetak, tabel laporan dan judul tersedia sementara tombol cetak dan navigasi disembunyikan. |

## Kontras yang diukur

Rasio di bawah dihitung dari luminansi relatif sRGB pada dua warna solid sesuai rumus WCAG. Gradien sistem operasi, antialiasing dan tema kontras paksa memerlukan pemeriksaan perangkat.

| Pasangan | Rasio |
|---|---:|
| Teks utama `#18352F` di putih | 13,21:1 |
| Teks pendamping `#465D54` di putih | 7,11:1 |
| Teks tombol putih di `#126454` | 7,06:1 |
| Fokus `#745719` di latar `#F5F6F0` | 6,19:1 |
| Peringatan `#805319` di `#F8EFD7` | 5,78:1 |
| Kritis `#923926` di `#F8E7E0` | 6,17:1 |

Pengujian otomatis belum mencakup seluruh kriteria WCAG, pembaca layar NVDA/VoiceOver, pembesaran sistem operasi atau pengalaman seseorang yang mengandalkan perangkat bantu. Gunakan hasil audit untuk menentukan kasus uji berikutnya. [WCAG 2.2](https://www.w3.org/TR/WCAG22/)
