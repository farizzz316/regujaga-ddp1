# Audit pengalaman koordinator

Temuan baseline bbc51ed dan tindak lanjutnya dapat ditelusuri melalui tangkapan perbandingan serta ringkasan halaman. [Verifikasi antarmuka V3](VERIFIKASI_ANTARMUKA_V3.md)


Baseline menggunakan `a6bef8b` pada `main`, setelah PR perencanaan cadangan digabung. Perbandingan memakai data *Keterampilan Langka*, delapan relawan dan seed 42. Saat aplikasi dibuka, enam dari sepuluh kursi terisi, satu dari dua kursi kritis kosong.

## Temuan yang mengubah rancangan

- **Mengenali dan menindaklanjuti risiko.** Empat kartu memakai bobot visual yang mirip. Tindakan berikutnya berada di kotak terpisah. Sekarang cakupan dan tautan untuk menangani kursi kosong tampil bersama. Grafik awal mengelompokkan sesi sehingga koordinator dapat menemukan jam yang perlu ditangani.
- **Membandingkan keputusan.** Pada layar kecil, tabel pemulihan mengharuskan pengguna bergeser untuk membandingkan kolom. Setiap usulan sekarang menyajikan metrik dalam urutan yang sama. Bukti per relawan dan konfirmasi tetap tersedia setelah ringkasan.
- **Melanjutkan pekerjaan.** Setelah menemukan satu absensi yang bermasalah, koordinator sebelumnya harus mencari orang yang sama lagi di formulir cadangan. Rincian absensi kini mengisi pilihan tersebut. Tautan kembali dari detail kursi juga mempertahankan tampilan dan filter asal.
- **Membedakan kekurangan dari keterbatasan pencarian.** Status skenario sudah tersedia pada baseline. Hasil kini diurutkan menurut urgensi, bisa difilter dan memiliki distribusi beserta jumlah persisnya. Matriks menghubungkan kursi, kandidat dan contoh pasangan untuk interval dengan kekurangan terbesar.
- **Mengoperasikan kontrol.** Audit baseline mendeteksi dua tautan templat CSV yang terlalu rapat dan satu area hasil pemulihan yang sulit digulir dengan keyboard. Font serta ikon aplikasi dimuat lokal. [Bukti visual](VISUAL_QA.md) · [Pemeriksaan aksesibilitas](ACCESSIBILITY.md)

## Rubrik internal

Skala 1–5 menggunakan 1 untuk hambatan besar, 3 untuk alur berfungsi dengan friksi dan 5 untuk pemenuhan menyeluruh dengan bukti penggunaan. Kontribusi setiap baris adalah bobot × nilai ÷ 5. Nilai berasal dari penelaahan internal terhadap implementasi. Kelompok dan dosen memiliki penilaian akademik tersendiri.

| Kriteria | Bobot | Awal | Kini | Dasar penilaian dan batas |
|---|---:|---:|---:|---|
| Hierarki dan komposisi | 10 | 3 | 4 | Cakupan dan langkah berikutnya dapat dibaca dalam satu area pada kedua ukuran dashboard. |
| Identitas dan orisinalitas | 10 | 2 | 4 | Kartu KPI berulang diganti ringkasan bergaya laporan kerja, pembatas tipis dan warna tinta hijau. |
| Tipografi | 8 | 3 | 4 | Angka tabular, penyebut dan label eksplisit. Ukuran tabel padat masih perlu dinilai di laptop mahasiswa. |
| Warna dan kontras | 7 | 4 | 4 | Status awal sudah berlabel. Palet baru memiliki pasangan terukur dan konflik tetap dibaca dengan teks. |
| Konsistensi komponen | 10 | 3 | 4 | Formulir memakai fieldset, shell dan komponen tabel dibagi antarlayar. Sebagian aturan CSS lama masih bersifat lokal. |
| Arsitektur informasi | 10 | 3 | 4 | Lima kelompok menu mengikuti urutan kerja. Menu arsip berada di bawah pengaturan jadwal. |
| Penyelesaian tugas | 15 | 3 | 4 | Uji browser menyelesaikan optimasi, pemulihan dan pengembalian cadangan beserta pemeriksaan SQLite. Kecepatan manusia belum terukur. |
| Visualisasi data | 10 | 3 | 4 | Linimasa memakai menit aktual, graf memakai pasangan hasil matching, dan grafik N−1 memisahkan status tak pasti. |
| Responsif | 5 | 4 | 4 | Kedua versi lolos pemeriksaan lebar halaman. Usulan pemulihan kini dapat dibaca vertikal di ponsel. |
| Aksesibilitas | 5 | 3 | 4 | Dua jenis hambatan baseline direproduksi dan diperbaiki. Uji pembaca layar manusia masih terbuka. |
| Keadaan dan umpan balik | 5 | 3 | 4 | Jumlah pilihan, pesan dekat kolom, batas penggeser dan pengumuman hasil filter diuji. |
| Kinerja dan keandalan | 5 | 4 | 3 | Suite dan transaksi tetap lulus. Font lokal menambah 78.372 byte pada pemuatan awal. Perangkat kelas rendah belum diukur. |
| **Total tertimbang** | **100** | **61,4** | **79,0** | **Skala 100, dinilai secara internal.** |

Tinjauan visual juga menghapus KPI dekoratif dan label berulang. Aksi pada ringkasan membuka data yang mendasarinya. Penggunaan warna, ikon atau batang selalu memiliki padanan teks. Status kegiatan dan angka kesiapan berasal dari acara yang dipilih. Untuk menilai apakah perubahan ini menghemat waktu pengguna, jalankan tugas sebelum dan sesudah dengan koordinator serta catat waktu, kesalahan dan kebutuhan bantuan. [Protokol validasi](VALIDASI_PENGGUNA.md)
