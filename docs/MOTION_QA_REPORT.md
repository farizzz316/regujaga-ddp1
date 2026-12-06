# Pengujian browser, gerak dan performa

**6 Desember 2026.** Chromium 156.0.8078.79, Python 3.12.14, Linux dan SQLite sementara. Baseline Antigravity lulus 141 uji Python, Codex 143 dan Immersive Edition 146. Uji desktop Tkinter memakai layar virtual. Benchmark penjadwalan menghasilkan empat dataset × lima metode × tiga ulangan. Benchmark perencanaan juga dijalankan dengan seed 42. [Hasil penjadwalan](ui/botanical/benchmark-jadwal.txt) · [Hasil perencanaan](ui/botanical/benchmark-perencanaan.txt)

| Pemeriksaan | Hasil lokal |
|---|---|
| Pengujian alur kerja | Membuat acara, optimasi/draf/kunci, pemulihan yang disetujui, simulasi, N−1, cadangan, CSV/cetak, impor XLSX, kehadiran, backup dan restore lulus. |
| Responsif | 26 keadaan × 7 lebar dari 360 sampai 1920 px. Setiap halaman memiliki satu h1 dalam main dan nol overflow horizontal dokumen. Wilayah tabel dan linimasa dapat digulir sendiri. |
| Aksesibilitas otomatis | axe-core 4.14.1 berjalan pada 13 keadaan di lebar 360 dan 1440. Nol pelanggaran ditemukan untuk aturan WCAG A/AA terpilih. |
| Gerak dan keyboard | Panduan, sesi → detail → kembali, interval gabungan, graf, ketahanan, perbandingan cadangan, tempo jejak dan replay insiden lulus. Preferensi sistem yang berubah mematikan Lenis dan mengembalikan heading utuh. |
| Aset dan fallback | Nol exception JS dan nol permintaan lintas origin pada sesi motion. Menu HTML di 360 px dapat dipakai saat JS dimatikan maupun bundel sengaja diblokir. |
| Bukti | [Rekaman interaksi](ui/botanical/demonstrasi.webm) · [Audit per halaman](ui/botanical/audit.json) · [Log pengukuran motion](ui/botanical/motion.json) |

## Perbandingan biaya muat

Median tiga konteks Chromium baru per halaman, mode Penuh, desktop 1440 × 900. Sumber daya disajikan oleh Flask di loopback tanpa throttling. LCP dalam milidetik, CLS tanpa satuan, kolom terakhir berisi jumlah byte body aset yang dicatat Resource Timing di luar dokumen utama. Sampel ditutup 1,5 detik setelah browser melaporkan LCP awal dan font siap. Pengukuran lab dapat berubah menurut beban host. [Sampel mentah](ui/botanical/performa.json)

| Versi | Halaman | LCP | CLS | Byte aset |
|---|---|---:|---:|---:|
| Antigravity | Pembuka | 472 | 0,0040 | 378.585 |
| Codex | Pembuka | 396 | 0,0043 | 246.292 |
| Immersive | Pembuka | 784 | 0,0032 | 407.736 |
| Antigravity | Dashboard | 412 | 0,0010 | 230.133 |
| Codex | Dashboard | 476 | 0,0005 | 131.147 |
| Immersive | Dashboard | 724 | 0,0009 | 260.529 |

Satu ulangan terpisah dengan perekaman dan pengujian lain bersamaan mencapai LCP 2.704 ms di panduan. Font editorial lokal dan modul ekspresif menambah biaya unduh awal. Belum ada pengukuran Core Web Vitals persentil ke-75 dari pengguna nyata ataupun hasil INP lapangan.

## Mengulangi

Dari akar checkout, pasang Python 3.10+, dependensi aplikasi, dan Playwright untuk pengembangan. Node hanya digunakan untuk build dan audit axe. Chromium dapat dikelola Playwright atau ditentukan melalui `--chromium /path/ke/chromium`. Di Linux tanpa desktop, jalankan suite Python dengan `xvfb-run -a`.

```sh
python -m pip install -r requirements.txt
python -m pip install playwright
python -m playwright install chromium
npm ci
npm run build
python -m unittest discover -s tests -v
python scripts/benchmark_v2.py
python scripts/benchmark_planning.py
python scripts/browser_smoke.py
python scripts/motion_review.py --record --output test-results/motion
python scripts/visual_review.py --output test-results/audit --axe node_modules/axe-core/axe.min.js
python scripts/compare_interfaces.py --checkout . --output test-results/screens
python scripts/compare_interfaces.py --checkout . --output test-results/performa --timings-only
```

Untuk mengulang galeri, jalankan perintah perbandingan pada masing-masing folder arsip hasil ekstraksi yang berisi `src/`. Berikan direktori output berbeda. Hasil diambil dari server baru dan tidak membaca berkas database arsip. [Galeri dan batas verifikasi](BOTANICAL_COMMAND.md)
