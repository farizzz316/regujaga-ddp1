# ReguJaga 2.0

ReguJaga membantu koordinator menjawab dua pertanyaan saat ada relawan berhalangan. Posisi mana yang kehilangan petugas, dan perubahan jadwal apa yang dapat memulihkannya? Aplikasi membandingkan beberapa penempatan, memperlihatkan siapa yang akan berpindah, dan menyimpan keputusan koordinator beserta riwayatnya.

Proyek kelompok DDP1 (CSGE601020), Fasilkom UI, semester gasal 2026/2027. Aplikasi web berjalan di komputer koordinator dengan Python, Flask dan SQLite. Contoh acara bersifat sintetis. Pengembangan teknis dibantu Codex.

![Dashboard acara sintetis ReguJaga](docs/dashboard-v2.png)

## Menjalankan aplikasi

Gunakan Python 3.10 atau lebih baru. Ambil proyek dari [branch main](https://github.com/farizzz316/regujaga-ddp1/tree/main). Di Windows, ekstrak folder proyek lalu klik **JALANKAN_REGUJAGA_V2.bat**. Launcher membuat lingkungan virtual, memeriksa dependensi dan membuka browser. Untuk PowerShell:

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

## Percobaan pertama

1. Pada halaman acara, muat demo **Jebakan Greedy**. Pilih ukuran kecil agar seluruh pohon pencarian mudah diperiksa.
2. Buka **Lab optimasi**. Bandingkan algoritma pada snapshot yang sama. Lihat apakah memakai relawan multikeahlian di kursi pertama mengosongkan kursi kedua.
3. Buka **Papan jadwal**. Periksa alasan kandidat untuk satu kursi dan jalankan optimasi. Di matriks kapasitas, cocokkan hasil dengan keterampilan serta jam tersedia.
4. Buka **Pusat insiden**. Coba pembatalan relawan yang bertugas. Periksa dua alternatif dan perubahan penghuni kursi sebelum menerapkan pilihan.
5. Di **Simulasi**, ulangi percobaan gangguan dengan seed tetap. Bandingkan cakupan dan kerentanan kursi dengan jadwal aktif. Ekspor laporan atau tinjau perubahan lewat riwayat.

## Panduan proyek

| Kebutuhan | Dokumen |
|---|---|
| Mengenal alur aplikasi dan membaca laporan | [Panduan pengguna](docs/PANDUAN_PENGGUNA.md) |
| Memahami model, objektif dan batas pencarian | [Algoritma](docs/ALGORITMA_V2.md) · [Benchmark](docs/BENCHMARK.md) |
| Memeriksa fitur dan keterbatasan | [Kebutuhan produk](docs/PRODUCT_REQUIREMENTS.md) · [Changelog](CHANGELOG.md) |
| Menelusuri implementasi | [Arsitektur](docs/ARSITEKTUR.md) · [Skema database](docs/DATABASE_SCHEMA.md) · [Pemetaan DDP1](docs/PEMETAAN_MATERI_DDP1.md) |
| Mengulang pemeriksaan | [Pengujian](docs/PENGUJIAN.md) · [Validasi dengan koordinator](docs/VALIDASI_PENGGUNA.md) |
| Menyiapkan penyerahan | [Pekerjaan anggota](docs/RENCANA_KERJA.md) · [Kontribusi](CONTRIBUTING.md) · [Skenario video](docs/SKENARIO_DEMO.md) |

Jalankan seluruh suite dari akar proyek dengan interpreter virtual environment:

```bash
python -m unittest discover -s tests -v
python scripts/benchmark_v2.py
```

Data tersimpan di `instance/regujaga.sqlite3`. Simpan backup sebelum mengganti komputer atau folder instalasi. Simpan data peserta di luar Git. Pengujian otomatis memvalidasi perilaku aplikasi. Pengukuran manfaat operasional memerlukan uji dengan koordinator dan persetujuan penggunaan data mereka.
