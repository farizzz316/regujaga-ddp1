# ReguJaga · Organic Intelligence

Bila satu-satunya interpreter batal hadir, apakah kursi kritis masih bisa diisi? ReguJaga membantu koordinator memeriksa kapasitas pada tiap interval, menguji ketidakhadiran satu relawan, dan membandingkan profil cadangan sebelum mengubah jadwal. Saat insiden benar-benar terjadi, koordinator melihat perubahan per kursi dan per orang, menyetujui rencana, lalu memeriksa riwayatnya.

Proyek kelompok DDP1 (CSGE601020), Fasilkom UI, semester gasal 2026/2027. Aplikasi web berjalan di komputer koordinator dengan Python, Flask, Pillow, dan SQLite. Contoh acara bersifat sintetis. Pengembangan teknis dibantu secara transparan oleh Codex dan Antigravity.

![Command Center Organic Intelligence pada acara sintetis](docs/ui/final/command-center.png)

[Perbandingan visual, rekaman gerak, dan hasil pengujian V3](docs/ATLAS_PENUGASAN.md) · [Alasan desain dan prototipe](DESIGN.md) · [Bukti visual final](docs/ui/final/command-center.png)

## Menjalankan aplikasi

Gunakan Python 3.10 atau lebih baru. Gunakan checkout yang memuat versi antarmuka ini. Di Windows, ekstrak folder proyek lalu klik **JALANKAN_REGUJAGA.bat**. Launcher membuat lingkungan virtual, memeriksa dependensi dan membuka browser. Untuk PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run_web.py --open
```

Di Linux atau macOS:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python run_web.py
```

Buka **http://127.0.0.1:5000**. Unduh dependensi pada instalasi pertama. Setelah itu server, antarmuka dan data bekerja lokal. Untuk port lain gunakan `--port 5050`. Hentikan server dengan Ctrl+C. Aplikasi desktop lama tersedia lewat `python run.py`. [Panduan Windows](docs/INSTALASI_WINDOWS.md) · [Panduan Tkinter](docs/DESKTOP.md)

Untuk melihat contoh sebelum membuat acara, buka **Panduan ReguJaga** di navigasi atau kunjungi `http://127.0.0.1:5000/panduan`. Pilih **Hitung contoh pemulihan** untuk menghitung tiga keadaan shift tanpa menyimpan acara. Tombol **Buat acara demo** membuat acara sintetis Keterampilan Langka dengan delapan relawan. Aset disertakan dalam repositori. Node.js hanya diperlukan untuk membangun ulang animasi. [Build frontend](docs/MOTION_DESIGN_SYSTEM.md)

## Percobaan pertama

1. Di **Daftar acara**, muat **Keterampilan Langka** dengan 4 relawan dan seed 42. Pada **Matriks kapasitas**, buka kelompok kursi pukul 08.00–09.30. Tiga kursi interpreter memerlukan tiga orang sekaligus, sementara hanya V001 menguasai Interpretasi tingkat 3.
2. Di **Papan jadwal**, optimalkan dan terapkan jadwal. Periksa kursi kritis P003. Total enam kursi tidak semuanya dapat diisi meski P003 memperoleh petugas.
3. Di **Perencanaan cadangan**, jalankan **Uji ketahanan N−1**. Periksa baris V001. Bandingkan hasil tanpa tambahan dengan satu calon cadangan hipotetis yang memiliki profil V001. Bukti jumlah minimum berlaku untuk profil serta target Critical pada percobaan tersebut.
4. Di **Pusat insiden**, pratinjau pembatalan relawan. Periksa kursi terdampak dan siapa yang berpindah sebelum menyetujui. Di **Simulasi**, bandingkan gangguan acak menggunakan seed tetap.
5. Untuk data sendiri, buat acara kosong lalu unduh templat dari **Impor data**, isi sepasang CSV atau satu workbook XLSX, periksa pratinjau, dan konfirmasi.

## Panduan proyek

| Kebutuhan | Dokumen |
|---|---|
| Mempelajari rancangan dan bukti visual | [Sistem desain](docs/DESIGN_SYSTEM.md) · [Audit UX](docs/UX_AUDIT.md) · [Perubahan per halaman](docs/UI_UX_IMPROVEMENTS.md) |
| Mengenal alur aplikasi dan membaca laporan | [Panduan pengguna](docs/PANDUAN_PENGGUNA.md) |
| Memahami model, objektif dan batas pencarian | [Algoritma](docs/ALGORITMA_V2.md) · [Perbandingan dengan V2 dan benchmark N−1](docs/BENCHMARK_V3.md) |
| Memeriksa fitur dan keterbatasan | [Matriks kandidat V3](docs/V3_COMPLIANCE_MATRIX.md) · [Audit dan roadmap](docs/AUDIT_DAN_ROADMAP_V3.md) · [Changelog](CHANGELOG.md) |
| Menelusuri implementasi | [Arsitektur](docs/ARSITEKTUR.md) · [Skema database](docs/DATABASE_SCHEMA.md) · [Pemetaan DDP1](docs/PEMETAAN_MATERI_DDP1.md) |
| Mengulang pemeriksaan | [Pengujian](docs/PENGUJIAN.md) · [Validasi dengan koordinator](docs/VALIDASI_PENGGUNA.md) |
| Menyiapkan penyerahan | [Pekerjaan anggota](docs/RENCANA_KERJA.md) · [Kontribusi](CONTRIBUTING.md) · [Skenario video](docs/SKENARIO_DEMO.md) |

Jalankan seluruh suite dari akar proyek dengan interpreter virtual environment:

```bash
python -m unittest discover -s tests -v
python scripts/benchmark_v2.py
python scripts/benchmark_planning.py
```

Data tersimpan di `instance/regujaga.sqlite3`. Simpan backup sebelum mengganti komputer atau folder instalasi. Simpan data peserta di luar Git. Pengujian otomatis memvalidasi perilaku aplikasi. Pengukuran manfaat operasional memerlukan uji dengan koordinator dan persetujuan penggunaan data mereka.
