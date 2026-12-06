# Gerak, interaksi dan build lokal

| Lokasi | Pemicu dan perilaku | Aksesibilitas dan batas |
|---|---|---|
| Panduan | ScrollTrigger menjalankan reveal 420 ms, selang 55 ms per kata. Lenis memakai ticker GSAP untuk input roda. Garis 3 px menunjukkan progres membaca. | Native touch, tautan fragmen, fokus dan tombol tetap tersedia. GSAP matchMedia membuang listener, ticker, pembungkus kata dan instance Lenis saat preferensi berubah. |
| Dashboard | Motion mini menggeser dua bidang utama dan panel grafik atau prioritas sejauh 6 px selama 190 ms. Nilai cakupan berakhir pada nilai Flask sesudah 280 ms. | Pembaca layar memperoleh persentase final sekali. Penyebut nol ditampilkan sebagai tanda pisah. Setiap blok kursi bisa difokuskan sendiri. Dashboard membatasi indeks ke 24 posisi pertama. |
| Grafik dan matriks | Pemilihan kelompok sesi/divisi memunculkan baris pertama secara bertahap. Pilihan kursi menyorot tepi matching yang bersangkutan. | Grafik batang memiliki angka, identitas serta penyebut. Kontrol graf memakai select asli dan tabel nama terpisah. |
| Pemulihan | Dua proposal tampil bersama. Membuka rincian menggerakkan paling banyak delapan simpul serah terima. Mengganti usulan memperbarui ringkasan sebelum persetujuan. | Urutan simpul berasal dari hasil handover. Persetujuan menggunakan revisi, token dan pemeriksaan server yang sudah ada. |
| Ketahanan, cadangan dan simulasi | Panel menekankan hasil pengujian satu absensi dan perbandingan yang baru dihitung. | Skenario parsial mempertahankan label dan batasnya. Tautan profil memindahkan fokus ke relawan terpilih. |
| Lab | Putar, jeda, penggeser dan langkah manual memakai catatan pencarian aktual. Interval baca 1,7 detik. | Putar dimulai melalui tindakan pengguna. Berpindah tab, mencapai akhir atau memakai kontrol manual menghentikannya. Tanpa JS, semua langkah tampil berurutan. |
| Operasi harian | Fokus dan pilihan baris dilihat langsung. Indikator bergerak hanya muncul selama pekerjaan solver sungguh sedang berlangsung. | Gulir tabel dan linimasa tetap native. Aksi kehadiran berukuran minimal 44 px. Konfirmasi dan penjelasan restore tetap terlihat. |

Aktifkan preferensi **Kurangi gerakan** pada sistem operasi. Judul tampil langsung, penghitung memakai nilai final, transisi CSS berhenti dan jejak tetap dapat dilangkahi. Nilai awal HTML lengkap juga mendukung kegagalan pemuatan bundel. Gerak tidak menentukan otorisasi, validasi, persistensi, maupun keputusan solver.

## Pemeliharaan

Sumber interaksi ekspresif berada di `frontend/welcome.js`. GSAP mengelola teks dan garis progres. Lenis menghasilkan posisi gulir. Sumber motion operasional berada di `frontend/operations.js`. Ia hanya dimuat pada dashboard, pemulihan, simulasi dan perencanaan. Form biasa dan halaman laporan berbagi `app.js` serta CSS lokal. Pemisahan ini mempertahankan navigasi native di ruang kerja. Hindari menganimasikan properti yang sama dari dua pustaka. [GSAP ScrollTrigger](https://gsap.com/docs/v3/Plugins/ScrollTrigger/) · [Lenis](https://github.com/darkroomengineering/lenis) · [Motion animate](https://motion.dev/docs/animate)

Gunakan Node.js 24 dan npm untuk mengubah bundel. Dari akar repo jalankan perintah berikut, tinjau diff berkas di `static/motion/`, lalu commit sumber, lockfile dan bundle terkait. Pemakai aplikasi menjalankan launcher Python yang biasa.

```sh
npm ci
npm run build
python scripts/motion_review.py --chromium /usr/bin/chromium --output test-results/motion
```

Dependensi runtime build adalah GSAP 3.15.1, Motion 15.0.1 dan Lenis 1.3.30. esbuild 0.28.2 adalah bundler dan axe-core 4.14.1 dipakai untuk audit. Pengujian browser memerlukan Playwright Python serta Chromium. Jalur browser pada perintah di atas adalah contoh untuk Linux. Aset yang sudah dibangun termasuk dalam paket Python. Instalasi awal dependensi Python dan pembaruan perangkat pengembang dapat memerlukan internet.
