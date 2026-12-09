# Finalisasi bukti DDP1 · 9 Desember 2026

**Basis yang diperiksa** ialah `main` publik pada `212f2550b97c06503a61a0b051dfafffeb12063f`, setelah PR #18–#21 tergabung. Perubahan pada branch `docs/final-rubric-evidence` mencakup dokumentasi dan satu grafik hasil eksperimen. Kode Python, desain, skema SQLite, dependensi serta riwayat author tetap pada basis tersebut. [Basis GitHub](https://github.com/farizzz316/regujaga-ddp1/commit/212f2550b97c06503a61a0b051dfafffeb12063f) · [CI main, empat job berhasil](https://github.com/farizzz316/regujaga-ddp1/actions/runs/48224941385)

| Selesai | Bukti yang tersimpan |
|---|---|
| Cocokkan enam kriteria, bobot dan ketentuan video dengan lembar Rubrik Penilaian. | [Matriks rubrik](docs/MATRIKS_RUBRIK_DDP1.md) dan [README 17 bagian](README.md). |
| Periksa metadata dan metode tujuh sumber. Studi konferensi Indonesia dan studi relawan olahraga merupakan bukti empiris terbitan. Tiga abstrak Elsevier tersedia melalui RePEc. Panduan Sport England merupakan acuan praktis. | [Kajian dan tautan penerbit](docs/LANDASAN_MASALAH.md), [register penulis, tahun dan DOI](docs/REFERENSI.md). |
| Bandingkan empat pendekatan melalui dokumentasi resmi. | [Analisis kompetitif](docs/ANALISIS_KOMPETITIF.md), termasuk batas informasi publik vendor dan contoh spreadsheet manual. |
| Telusuri alur Flask/Jinja/SQLite dan keputusan solver sampai pratinjau insiden. | [Arsitektur](docs/ARSITEKTUR.md), [pemetaan implementasi](docs/PEMETAAN_MATERI_DDP1.md), [naskah 14 menit](docs/SKENARIO_DEMO.md). |
| Jalankan benchmark solver dan perencanaan, uji pembatalan V001, suite terintegrasi dan smoke Chromium. | [Tabel dan reproduksi](docs/BENCHMARK_V3.md), [grafik](docs/benchmark-penjadwalan.png), [pengujian](docs/PENGUJIAN.md). |
| Cocokkan launcher dan empat dependensi dengan petunjuk instalasi. Periksa aturan Git untuk database, virtual environment, hasil pengujian dan konfigurasi lokal. | [Instalasi Windows](docs/INSTALASI_WINDOWS.md), [dependensi](requirements.txt), [.gitignore](.gitignore). |

Pemeriksaan tautan Markdown menemukan seluruh target lokal. Tujuh DOI yang halaman penerbitnya membatasi akses otomatis dikonfirmasi melalui metadata Crossref. Akses tamu ke prototipe Figma historis belum terverifikasi dari lingkungan ini. Tangkapan aplikasi dan grafik pada repositori dapat dibuka secara lokal. Identitas author dan committer efektif di checkout ini adalah Codex dengan konfigurasi lokal `user.useConfigOnly=true`.

## Serah terima kepada anggota

| Anggota | Pekerjaan yang perlu dilakukan sendiri | Bukti yang dapat diterima |
|---|---|---|
| Fariz | Jalankan kasus interpreter, jelaskan mengapa 468 node cukup pada jebakan greedy dan mengapa batas node pada festival membatasi klaim optimum. Cocokkan diagram dengan jalur transaksi. | Komentar review atau koreksi substantif dari akun sendiri. Rekam segmen algoritma menggunakan hasil yang dipahami. |
| Adam | Periksa empat pendekatan dalam matriks terhadap sumber resminya. Ikuti alur graf kursi → N−1 → cadangan sebagai koordinator, periksa keterbacaan saat direkam. | Review dengan temuan spesifik, atau catatan validasi nyata dan berizin jika tersedia. |
| Hanif | Cocokkan penulis, tahun acara versus publikasi dan ukuran sampel. Coba launcher di Windows, buka CSV, periksa rollback dan hasil CI. | Catat tanggal, versi, hasil aktual dan kendala pada [prosedur Windows](docs/UJI_PENERIMAAN_WINDOWS.md) atau review. |
| Kelompok | Tinjau perubahan, rekam tiga bagian, unggah dan uji URL YouTube tanpa login, masukkan ke README dan serahkan sesuai kanal kelas. | URL dapat dibuka oleh penilai, durasi akhir diperiksa, bukti pengumpulan disimpan kelompok. |

Pembaruan dokumen dan pengukuran ini dikerjakan dengan Codex. Usulan tugas di atas menunggu pelaksanaan dan pemeriksaan oleh orang yang bersangkutan. Hasil wawancara dan waktu kerja pengguna hanya dapat dicatat setelah benar-benar diukur. [Lembar validasi](docs/VALIDASI_PENGGUNA.md)
