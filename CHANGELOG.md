# Riwayat perubahan

## 2.0.0 — branch peninjauan, Desember 2026

- Antarmuka web lokal berbahasa Indonesia untuk pengelolaan beberapa acara. Data, revisi, draf dan transaksi memakai SQLite.
- Penjadwalan berbasis interval nyata dengan prioritas, level keterampilan, ketersediaan, istirahat, perjalanan, batas durasi, kunci dan target pemerataan.
- Lima metode dapat dibandingkan pada data yang sama. Papan menampilkan penempatan manual serta penjelasan kandidat.
- Pemulihan insiden dengan dua alternatif, persetujuan revisi, kehadiran per shift dan simulasi berulang dengan seed.
- Laporan operasional, cetak HTML, CSV, backup JSON per acara dan backup SQLite. Impor CSV dari versi desktop melalui pratinjau.
- Suite menguji inti algoritma, basis data dan alur HTTP. Pemeriksaan browser tambahan tersedia lewat `scripts/browser_smoke.py`.

## Versi desktop

Model slot diskret, tiga dataset CSV, GUI Tkinter dan demo CLI dapat dijalankan melalui entry point lama. [Panduan desktop](docs/DESKTOP.md)
