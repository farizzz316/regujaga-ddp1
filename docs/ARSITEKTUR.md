# Arsitektur ReguJaga · Organic Intelligence

Satu komputer koordinator menjalankan proses Flask di loopback. Setiap URL operasional membawa ID acara. Rute mengambil snapshot acara dan nomor revisinya. Solver dan simulator dapat mengolah snapshot secara terpisah dari koneksi database.

```mermaid
flowchart LR
  Browser -->|form + token sesi| Flask
  Flask --> Roster
  Flask --> Board
  Flask --> Operasi
  Flask --> Laporan
  Roster --> Store
  Board --> Worker --> Engine
  Operasi --> Engine
  Operasi --> Store
  Worker -->|hasil dan revisi sumber| Store
  Store -->|transaksi| SQLite
  SQLite -->|snapshot dan revisi| Store
  Store --> Laporan --> Jinja --> Browser
  Flask --> Perencanaan
  Store -->|snapshot| Perencanaan
  Perencanaan -->|N-1 dan cadangan di memori| Engine
  Engine -->|jadwal saksi dan status| Perencanaan
  Perencanaan -->|hasil baca-saja| Jinja
```

| Modul | Tanggung jawab |
|---|---|
| `run_web.py`, `web/__init__.py` | Startup, pembatasan host, validasi token formulir, konfigurasi dan error HTTP |
| `web/roster.py`, `datasets.py` | Konfigurasi acara, profil, kursi, data demo dan impor slot legacy |
| `engine.py` | Kendala keras, peringkat jadwal, greedy dan pencarian mendalam |
| `web/board.py` | Penyuntingan kursi, worker, matriks kapasitas dan eksperimen |
| `operations.py`, `web/operations.py` | Dampak insiden, pemulihan, simulasi dan pencatatan kehadiran |
| `web/store.py`, `web/history.py` | Validasi agregat acara, revisi, draft, restore dan impor cadangan |
| `resilience.py`, `reserves.py`, `web/planning.py` | Simulasi absensi dan batas kebutuhan profil pada salinan revisi aktif |
| `actuals.py`, `capacity.py`, `handover.py` | Tugas yang sudah selesai, sertifikat kekurangan lokal dan alasan perpindahan petugas |
| `strategy.py`, `web/board.py` | Membandingkan jadwal sah yang sudah dihitung dan meneruskan usulan terpilih ke draf |
| `web/dashboard.py` | Statistik, agregasi laporan dan ekspor dari snapshot aktif |
| `web/templates`, `web/static` | Komponen Jinja, CSS responsif dan interaksi browser |
| `solver.py`, `ui.py` | Jalur desktop terpisah untuk model lama dengan slot diskret |

### Jalur V1 dan impor CSV

`run.py` membuka Tkinter melalui `regujaga.app`. GUI dan `demo.py` menggunakan `models.py`, `rules.py`, `baseline.py`, `solver.py`, serta `csv_io.py`. Importir web di `web/roster_import.py` memakai definisi header dari `csv_io.py`. Ia memetakan slot V1 ke interval, memakai kembali jam yang tersimpan pada acara dan memvalidasi CSV interval maupun workbook dengan aturan formulir bersama di `web/roster_fields.py`. Ekspor web dan desktop juga memakai `csv_io.safe_csv_cell`. Ketiga pasangan CSV di `data/demo/` melayani contoh desktop dan CLI. [Panduan desktop](DESKTOP.md)

### Dari insiden ke jadwal yang disetujui

```mermaid
flowchart TD
  A[Snapshot acara dan nomor revisi] --> B[Terapkan gangguan di memori]
  B --> C[Hitung recovery dengan jadwal awal]
  B --> D[Hitung ulang global]
  C --> E[Bandingkan kursi dan relawan terdampak]
  D --> E
  E --> F{Koordinator menerapkan?}
  F -->|Ya| G{Revisi masih sama dan usulan sah?}
  F -->|Tidak| H[Jadwal aktif tetap tersedia]
  G -->|Ya| I[Transaksi menyimpan insiden dan versi baru]
  G -->|Tidak| J[Muat ulang kondisi terbaru]
```

Revisi mencegah penimpaan ketika koordinator memakai dua tab atau hasil worker tiba sesudah jadwal berubah. Aplikasi menyimpan waktu penugasan sebagai menit lokal sejak tengah malam pada satu tanggal acara. Biaya salin snapshot dan pertumbuhan riwayat merupakan pertukaran untuk kemudahan audit dalam proyek lokal. [ERD dan transaksi](DATABASE_SCHEMA.md) · [Alur DFS dan bound](ALGORITMA_V2.md)
