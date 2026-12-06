# Sistem desain web ReguJaga

## Warna dan tipografi

| Token CSS | Nilai | Penggunaan |
|---|---|---|
| `--bg` / `--surface` | `#F4F4EF` / putih | Kanvas dan permukaan kerja. |
| `--ink` / `--muted` | `#192D49` / `#475873` | Judul, angka utama, teks pendamping. |
| `--action` / `--action-hover` | `#264CA9` / `#16357F` | Tindakan utama, tautan dan umpan balik penunjuk. |
| `--selected` / `--soft` | `#E7EDF9` / `#F0F2F4` | Pilihan aktif dan pengelompokan informasi. |
| `--warning` / `--critical` | `#805319` / `#923926` | Peringatan dan kekurangan, disertai label. |
| `--line` / `--control-line` | `#CDD2D6` / `#8190A2` | Pemisah tabel dan batas kontrol. |
| `--focus` | `#965707` | Garis fokus keyboard. |

DM Sans disajikan sebagai WOFF2 lokal dengan `font-display: swap`. Fallback di Windows memakai Segoe UI. Angka tabular membantu pembaca mengikuti kolom. Sumbu waktu menggunakan monospace. Teks dasar 14 px dengan tinggi baris 1,5. Judul halaman, nilai cakupan dan judul bagian memiliki skala berbeda. Gunakan 4–8 px di dalam kelompok, 12–16 px antarkontrol, dan ruang lebih besar untuk memisahkan bagian. Radius panel ruang kerja 9 px. Aksen kuning-hijau #DAEC84 menandai posisi terisi pada bidang biru tua. [Token ruang kerja](../src/regujaga/web/static/workspace.css) · [Gerak dan interaksi](MOTION_DESIGN_SYSTEM.md) · [Lisensi font](../src/regujaga/web/static/DM-Sans-LICENSE.txt)

## Komponen dan aturan

| Komponen | Perilaku dan keadaan | Sumber |
|---|---|---|
| Navigasi, pencari menu, pemberitahuan | Menu aktif mengikuti lokasi. Drawer ponsel mengembalikan fokus saat ditutup. Pemberitahuan dapat ditutup. | [Shell](../src/regujaga/web/templates/base.html) |
| Ringkasan cakupan | Rasio dan jumlah kursi tampil bersamaan. Langkah berikutnya berasal dari kondisi acara. | [Pusat operasi](../src/regujaga/web/templates/dashboard.html) |
| Tabel, rincian dan linimasa | Identitas kursi dan waktu memakai skala yang sama untuk semua baris. Klik shift untuk memeriksa orang, syarat dan kunci. | [Papan](../src/regujaga/web/templates/board.html) |
| Formulir, pratinjau, perubahan massal | Label terlihat, kelompok berjudul, masalah input dijelaskan di dekat kolom. Server memeriksa ulang sebelum menyimpan. | [Komponen formulir](../src/regujaga/web/templates/roster_macros.html) · [Interaksi](../src/regujaga/web/static/app.js) |
| Hasil N−1 dan usulan pemulihan | Rasio menyertakan penyebut. Risiko terburuk dibaca dahulu. Setiap alternatif menampilkan metrik yang sama. | [Perencanaan](../src/regujaga/web/templates/planning.html) · [Insiden](../src/regujaga/web/templates/ops_incidents.html) |
| Jejak pencarian | Tombol, penggeser dan teks langkah saling mengikuti. Tombol ujung nonaktif. Jika JavaScript mati, langkah dapat dibaca berurutan. | [Jejak](../src/regujaga/web/static/trace.js) |

Untuk menambah halaman, turunkan `base.html`, sediakan satu `h1`, beri setiap kontrol label dan pilih teks tindakan yang menyebut objeknya. Jaga pesan kosong, kesalahan dan hasil agar pengguna dapat melanjutkan. Gunakan tabel HTML untuk angka yang harus dibandingkan. Tabel lebar boleh bergulir di dalam wilayahnya. Ulangi uji keyboard, layar sempit dan cetak untuk tampilan yang terdampak. [Prosedur QA](VISUAL_QA.md)
