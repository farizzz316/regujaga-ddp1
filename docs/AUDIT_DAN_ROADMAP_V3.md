# Audit, keputusan pengembangan dan roadmap

**4 Desember 2026 WIB.** Baseline publik adalah commit `95e902a1170bb958bea94c418f8a733fa8abc24b`, berisi 97 berkas terlacak dan paket 2.0.0. Sebelum implementasi, pemeriksaan remote menemukan tiga branch dan dua PR yang telah digabung. Skrip publikasi awal telah dihapus melalui PR #2. Branch perencanaan dibangun dari hasil merge tersebut. Dua lampiran arahan V2/V3 dan arsip commit GitHub tersedia untuk audit. ZIP pribadi dari percakapan lain dan dokumen “Riset 15 Ide” belum dapat dicocokkan. [Baseline](https://github.com/farizzz316/regujaga-ddp1/tree/95e902a1170bb958bea94c418f8a733fa8abc24b) · [PR cleanup](https://github.com/farizzz316/regujaga-ddp1/pull/2)

## Temuan yang mengubah implementasi

| Perilaku teramati di V2 | Perbaikan dan bukti |
|---|---|
| Jadwal sintetis 82/82 menjadi 0/82 dan revisi bertambah ketika papan diberi anggaran nol detik. Jadwal kosong secara teknis lolos validator. | Papan menyertakan jadwal sah saat ini sebagai incumbent. Uji melalui worker dengan anggaran nol mempertahankan 82 penempatan dan nomor revisi. Lihat `test_board.py` dan `test_resilience.py`. |
| Petugas menyelesaikan shift 60 menit, lalu absen pada shift berikutnya. Pemulihan lama turut mencatat absen untuk shift yang sudah selesai. | Checkout membekukan pasangan kursi–orang dan mempertahankan beban historis. Insiden dapat dibatasi ke satu shift. Uji memeriksa CSV kehadiran dan agenda setelah pembatalan. |
| ID yang sudah dihapus bisa dipakai orang baru. Pemulihan revisi lama serta riwayat profil dapat menyatukan dua orang. | Catat ID pensiun per acara, periksa kontinuitas identitas saat memulihkan jadwal lama, tampilkan riwayat sepanjang masa pendaftaran orang saat ini. |
| Slot S2 pada dua impor berturut-turut dapat merujuk ke dua jam berbeda. | Simpan pemetaan dalam acara. Acara lama yang telah memiliki data meminta jam eksplisit jika belum memiliki pemetaan. |
| Kursi yang ditarik dapat menahan insiden tetap terbuka. Basis data lain dengan nomor skema sama lolos startup. | Insiden membedakan kebutuhan yang pulih dan ditarik. Startup memeriksa struktur tabel dan kolom. `test_integrity_v3.py` mencakup kedua kasus. |

Baseline lulus 87 uji pada Linux dengan GUI virtual, smoke Chromium, dan empat job CI sebelumnya. Hal itu menunjukkan perlunya uji regresi yang melewati alur koordinator serta oracle kecil yang menghitung jawaban dengan cara berbeda. Pada cabang ini uji mencakup matching, enumerasi absensi, cadangan, serah terima, dominasi dua usulan, pemilihan portofolio, trace dan transaksi impor. [Pengujian](PENGUJIAN.md) · [Hasil benchmark per dataset](BENCHMARK_V3.md)

## Prioritas dan keputusan teknis

1. **Keputusan sebelum acara.** Koordinator perlu mengetahui siapa yang dapat absen tanpa mengosongkan kursi Critical. N−1, diagnosis perebutan kandidat, dan perbandingan satu profil cadangan menjawab tiga pertanyaan yang dapat diperagakan dengan dataset yang sama. Saksi jadwal dapat diperiksa oleh validator lama.
2. **Keputusan saat terjadi insiden.** Solver lama sudah dapat menemukan pertukaran berantai. Pengembangan difokuskan pada menjaga kerja yang sudah selesai, menjelaskan siapa pindah ke mana, dan menunjukkan kapan salah satu usulan mengorbankan pemerataan atau menambah gangguan.
3. **Pemilihan metode dan pembelajaran.** Lab membandingkan jadwal aktif dengan lima metode yang sudah dipakai. Pemeringkatan memakai data percobaan. Jejak MRV/LCV yang dibatasi memberi anggota contoh yang bisa mereka telusuri sendiri.
4. **Lingkup waktu.** Multi-hari mengubah asumsi interval, riwayat, impor, dan perhitungan istirahat. Optimasi rekrutmen campuran memerlukan biaya serta profil yang disetujui koordinator. Keduanya menunggu bukti kebutuhan. [Status 17 kandidat](V3_COMPLIANCE_MATRIX.md)

## Pustaka yang memengaruhi keputusan

| Sumber | Penerapan dan batas |
|---|---|
| Gordon & Erkut, *Improving Volunteer Scheduling for the Edmonton Folk Festival* (2004) | Studi satu tim sekitar 35 relawan mendukung penggunaan benchmark berskala tim. Ukuran festival secara keseluruhan tidak dipakai untuk menyatakan kapasitas solver. [DOI](https://doi.org/10.1287/inte.1040.0097) |
| Hall, *On Representatives of Subsets* (1935) | Jika beberapa kursi serentak memiliki lebih sedikit kandidat berbeda daripada jumlah kursinya, setidaknya selisihnya akan kosong. Sertifikat pada Matriks memuat kedua himpunan tersebut. [DOI](https://doi.org/10.1112/jlms/s1-10.37.26) |
| Hopcroft & Karp, *An n⁵ᐟ² Algorithm for Maximum Matchings in Bipartite Graphs* (1973) | Menjelaskan jalur penambah. Implementasi DDP1 menggunakan pencarian jalur satu demi satu. Batas waktu algoritma berfase dalam makalah tidak digunakan sebagai klaim kinerja aplikasi. [DOI](https://doi.org/10.1137/0202019) |
| *A preventive-reactive approach for nurse scheduling considering absenteeism and nurses’ preferences* (2023) | Mendasari pemisahan keputusan sebelum gangguan dan penggantian setelah gangguan. Perencanaan memakai asumsi terpilih. Peluang pembatalan relawan kampus belum diukur. [DOI](https://doi.org/10.1016/j.orhc.2023.100389) |
| Miller, *Explanation in artificial intelligence: Insights from the social sciences* (2019) | Perbandingan dua usulan dan dua kebutuhan cadangan menampilkan perubahan serta konsekuensinya. Pemahaman koordinator harus diuji langsung. [DOI](https://doi.org/10.1016/j.artint.2018.07.007) |

## Penggunaan alat dan skill

| Tahap | Alat yang dipakai | Hasil yang digunakan |
|---|---|---|
| Audit terdahulu, sumber akademik | Google Drive, Consensus, SciSpace, pengecekan DOI dan sumber primer | Panduan kelompok DDP1 serta studi yang disebut di atas. Sebagian artikel diperiksa melalui abstrak. |
| Audit terdahulu, produk dan tampilan | Firecrawl Search/Scrape/Developer Search, skill audit dan UI, Chromium/Playwright | 12 halaman produk/dokumentasi dan satu referensi pengembang. Temuan dipakai untuk memilih alur insiden dan menilai navigasi. Akses Figma hanya diperiksa pada tingkat akun. |
| Implementasi | Skill Cloud Runtime, Git, GitHub CLI, Python, Flask test client dan SQLite sementara | Checkout dari SHA publik, branch terpisah, pengujian aturan, revisi dan alur data aktual. |
| Verifikasi | unittest, Xvfb/Tk, Playwright dengan Chromium, benchmark Python dan GitHub Actions | Uji GUI desktop, smoke web termasuk ponsel, perbandingan V2 dan pengujian Windows/Ubuntu. Bukti hasil terikat pada commit di PR. |

## Roadmap kelompok sampai penyerahan

| Kapan (WIB) | Siapa dan pekerjaan nyata | Bukti selesai |
|---|---|---|
| 4–6 Desember | Koordinator kelompok memilih satu acara nyata dengan izin. Anggota data menguji impor pada spreadsheet anonim bersama panitia. | Catatan izin, aturan operasional, satu skenario pembatalan dan umpan balik anonim. |
| 4–7 Desember | Anggota algoritma mereproduksi contoh matching dan N−1 di atas kertas. Anggota antarmuka menjalankan launcher, Tk dan Excel di laptop Windows serta mencoba formulir pada ponsel. | Hasil dan temuan dari perangkat mereka, perbaikan atau pengujian yang benar-benar mereka tulis. |
| 7–9 Desember | Anggota meninjau PR satu sama lain, menjelaskan seluruh modul, lalu merekam dan meninjau demo. | Review asli, riwayat kontribusi per mahasiswa, video YouTube maksimum 15 menit. |
| 10 Desember sebelum 23.59 WIB | Kelompok memeriksa akses tautan lalu menyerahkan repo dan video melalui kanal kelas. | Bukti pengumpulan oleh anggota. |

Peran merupakan usulan untuk 3–4 mahasiswa. Bukti manfaat operasional, kontribusi tiap mahasiswa, video, dan penyerahan hanya dapat dicatat setelah dilaksanakan. [Panduan proyek DDP1](https://docs.google.com/document/d/1weLelsjELiYSsst2rBeRFCXSRMtf8zhJ/edit) · [Lembar validasi](VALIDASI_PENGGUNA.md) · [Skenario demo](SKENARIO_DEMO.md)
