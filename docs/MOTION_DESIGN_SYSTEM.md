# Gerak dan interaksi Botanical Command

Arah antarmuka saat ini memakai Atlas Penugasan. Peta kursi dan interval, graf perubahan, sumber visual, serta pengujian dijelaskan dalam [rancangan Atlas](ATLAS_PENUGASAN.md).

## Riwayat Botanical Command

| Area | Pemicu dan durasi | Kontrol pembaca |
|---|---|---|
| Panduan dan ruang acara kosong | SplitText merangkai judul, GSAP dan Lenis menyelaraskan gulir, canvas bereaksi terhadap penunjuk. | Mode Minimal dan preferensi sistem menampilkan teks langsung. Canvas berhenti di luar viewport. Tahap Susun, Deteksi dan Pulihkan dipilih sendiri. |
| Pusat operasi | Cincin mengikuti persentase dari server. Penghitung bergerak sekitar 600 ms. Garis Rough Notation menandai tautan keputusan. | Angka, pembilang, penyebut dan tujuan setiap tautan tersedia di HTML. |
| Papan dan graf | Fokus atau penunjuk menampilkan detail blok dan hubungan kursi. | Escape menutup tooltip. Pemilih kursi mendukung sentuhan. Tabel memuat pasangan dan alasan. |
| Insiden | Tombol langkah memilih perubahan kursi. Putar mengulang dari awal dengan interval 1,5 detik. | Jeda, langkah manual dan Lihat semua. Menutup rincian atau pindah tab menghentikan pemutaran. Persetujuan disediakan tersendiri. |
| Lab | Jejak MRV/LCV mendukung tempo 0,85, 1,7 dan 2,8 detik per langkah. | Kecepatan bisa diganti selama pemutaran. Penggeser atau langkah manual menghentikan pemutaran. Tanpa JS seluruh langkah bisa dibaca. |
| Pengiriman formulir | Form yang ditandai menampilkan status selama submit. Pengiriman kedua ditahan hingga navigasi. | Validasi server, pemeriksaan revisi dan CSRF tetap menentukan hasil. Kembali lewat riwayat memulihkan kontrol. |

Token mikrointeraksi adalah 100, 160, 240, 380 dan 640 ms. Gerak memakai transform dan opacity pada kartu atau simpul. Fungsi bersama membaca preferensi sistem dan pilihan lokal. Palet Ctrl+K mengarahkan pengguna ke halaman atau formulir. [Sumber motion](../frontend/src/motion-utils.js) · [Shell](../frontend/src/core.js)

## Build dan distribusi

Gunakan Node.js dan npm dari akar repositori. esbuild menghasilkan modul ES untuk shell, panduan, dashboard dan operasi. Berkas bersama berada di subdirektori chunks. Aplikasi Python menyajikan hasil build, font dan lisensi secara lokal.

```sh
npm ci
npm run build
```

Sertakan sumber, lockfile, bundel dan pemberitahuan lisensi dalam perubahan dependensi. GSAP memakai lisensi standar GSAP. Lenis, Motion dan Rough Notation memakai MIT. Instrument Serif dan DM Sans menyertakan lisensi OFL. [Lisensi bundel](../src/regujaga/web/static/motion/LICENSES.txt) · [Hasil uji](MOTION_QA_REPORT.md)
