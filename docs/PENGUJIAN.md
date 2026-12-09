# Pengujian ReguJaga

## Hasil terintegrasi · 9 Desember 2026

Basis implementasi `212f2550b97c06503a61a0b051dfafffeb12063f` sudah mencakup PR #18–#21. Pengukuran dijalankan kembali pada checkout dokumentasi yang memakai kode, templat, workflow, dan tes dari basis tersebut.

| Pemeriksaan | Prosedur dan hasil aktual | Lingkup bukti |
|---|---|---|
| Unit dan integrasi | `xvfb-run -a python -m unittest discover -s tests -v`, Linux x86_64, Python 3.14.10. **162/162 lulus**, 7,164 detik, tanpa skip. | Termasuk Tkinter dengan layar virtual, jalur Flask, validasi solver, rollback SQLite, FK komposit dan media. |
| Browser | `python scripts/browser_smoke.py --chromium /usr/bin/chromium`. Playwright 1.65.3, Chromium 156, database sementara. **Lulus**. | Event Map (unggah, geser, simpan, baca media), papan jadwal, N−1, profil cadangan, penerapan insiden, CSV/XLSX, restore, navigasi keyboard seluler dan console. |
| Solver | Empat dataset × lima metode × tiga ulangan. **60 jadwal lolos validator**. | Pada kasus tujuh kursi, optimized dan backtracking sama-sama membuktikan optimum 5/7. Status dan anggaran tiap run tercantum dalam [benchmark](BENCHMARK_V3.md). |
| Risiko dan insiden | Keterampilan Langka, empat orang, seed 42. **Empat skenario diuji**, tiga memperoleh saksi dan satu terbukti kurang. | Pembatalan V001 mengosongkan P003 dan P005. Dua rencana pemulihan lolos validator, satu cadangan berprofil V001 cukup untuk target Critical. |
| GitHub Actions basis | Run `48224941385` pada SHA basis. Keempat job **success** di Ubuntu 3.10/3.14 dan Windows 3.10/3.14. | Workflow menjalankan unittest. Smoke browser dan benchmark dijalankan terpisah pada Linux. [Detail empat job](https://github.com/farizzz316/regujaga-ddp1/actions/runs/48224941385) |

Oracle independen di [test_engine.py](../tests/test_engine.py) memeriksa jadwal yang dipilih kedua metode pencarian terhadap enumerasi pada 65 kasus sintetis kecil. [Tes store](../tests/test_store.py) memaksa rollback sesudah penulisan snapshot, memeriksa dua penulis yang bersaing, dan mencoba struktur FK yang keliru. Perilaku di Windows dengan dialog berkas asli serta kemudahan penggunaan oleh koordinator perlu diperiksa oleh anggota. [Prosedur penerimaan Windows](UJI_PENERIMAAN_WINDOWS.md)

## Arsip hasil versi sebelumnya

Suite Botanical Command memuat 146 uji, termasuk batas interval, gabungan pencarian dan prioritas, serta pemuatan contoh atas pilihan pengguna. Pengujian browser memakai database sementara terpisah. [Prosedur reproduksi dan hasil](MOTION_QA_REPORT.md)

## Catatan pengujian versi sebelumnya

Hasil pengujian branch antarmuka, bukti responsif, motion, reduced motion dan perintah reproduksi tersedia dalam laporan V3. [Verifikasi antarmuka V3](VERIFIKASI_ANTARMUKA_V3.md)


Dari folder yang berisi `run.py`, jalankan seluruh suite. Pada Windows, ganti `python` dengan `py` bila perlu.

```bash
python -m unittest discover -s tests -v
```

Uji integrasi membuat jendela Tk dan menekan tombol lewat `invoke()`. Uji mengganti dialog pemilih berkas dan kotak pesan agar bisa berjalan otomatis. Di desktop Linux, gunakan sesi grafis biasa. Di Linux tanpa monitor, gunakan `xvfb-run -a python -m unittest discover -s tests -v` jika Xvfb terpasang. Periksa jumlah `skipped` pada ringkasan. Tanpa Tk atau layar, tiga uji GUI akan dilewati.

## Pengujian antarmuka koordinator

Baseline a6bef8b memiliki 140 uji lulus. Pada branch antarmuka, 141 uji lulus di Linux pada Python 3.12.14 dan 3.14.10, termasuk tiga uji Tkinter di layar virtual. Uji tambahan membaca hasil graf pada halaman matriks dan memeriksa tiga sisi ke satu relawan, tepat satu pasangan matching, dan tabel pendamping. Startup Flask dan Tkinter dijalankan dari salinan bersih. Wheel berhasil dipasang dan memuat templat, enam CSV demo serta 26 modul. Untuk hasil Ubuntu/Windows pada revisi PR, lihat [GitHub Actions](https://github.com/farizzz316/regujaga-ddp1/actions/workflows/test.yml).

Eksekusi benchmark yang sama tetap memvalidasi hard constraints untuk setiap keluaran. Empat dataset × lima metode × tiga ulangan menghasilkan **60 jadwal sah**. Dengan seed 42, 3.000 node dan 0,5 detik per run, metode MRV/LCV menghasilkan 5/7, 10/10, 32/32 dan 82/82 posisi terisi. Median waktunya berturut-turut 3,050, 65,828, 184,520 dan 500,123 ms di host uji. Hanya kasus pertama selesai dengan status optimal terbukti. Kasus kedua/ketiga berhenti pada batas node dan kasus keempat pada batas waktu. Perubahan antarmuka tidak mengubah fungsi objektif. [Benchmark V2 dan perencanaan](BENCHMARK_V3.md)

Benchmark N−1 menggunakan anggaran 1 detik global, 1.200 node dan 0,05 detik per skenario, dengan tiga ulangan. Pada 8, 30, 80 dan 200 relawan, run yang dilaporkan sempat mencoba 8, 30, 60 dan 18 skenario. Median durasi 2,269, 88,821, 1.001,294 dan 1.002,023 ms. Pada contoh satu kursi interpreter, satu salinan profil yang sesuai cukup dan minimumnya terbukti. Tanpa kemampuan yang diperlukan, tiga tambahan masih kurang. Waktu dan jumlah percobaan sebelum cutoff akan bervariasi menurut mesin.

Untuk mereproduksi smoke dan audit visual, dari lingkungan virtual proyek:

```bash
python -m pip install playwright
python -m playwright install chromium
python scripts/browser_smoke.py
python scripts/visual_review.py --output output/ui
```

Untuk mengaktifkan pemeriksaan aksesibilitas yang sama, siapkan Node.js/npm pada komputer penguji dan jalankan:

```bash
npm install --prefix output/ui-tools axe-core@4.14.1
python scripts/visual_review.py --output output/ui --axe output/ui-tools/node_modules/axe-core/axe.min.js
```

Berikan `--chromium /path/ke/chromium` jika memakai browser yang telah terpasang. Kedua skrip membuat database sementara. Output PNG dan JSON tersimpan di folder output lokal. Smoke operasional, tujuh viewport dan uji media cetak dijelaskan di [laporan QA](VISUAL_QA.md).

## Pengujian cabang perencanaan

Pada Linux dengan Xvfb, 140 uji lulus di Python 3.12.14 dan 3.14.10, termasuk tiga uji Tkinter. Snapshot pengujian menggunakan basis data sementara. Smoke Chromium memeriksa formulir acara, analisis N−1, cadangan, persetujuan pembatalan, unduhan CSV dan navigasi dengan keyboard. Lebar layar yang diuji adalah 320, 375, 768 dan 1280 piksel. Perintah Playwright di bawah menjalankan alur tersebut.

Untuk mendalami satu kegagalan potensial, jalankan `python -m unittest discover -s tests -p test_integrity_v3.py -v` atau ganti pola dengan `test_capacity.py`. Periksa hasil per metode dan ukuran acara pada laporan terpisah. [Matriks uji algoritma](V3_COMPLIANCE_MATRIX.md) · [Benchmark](BENCHMARK_V3.md)

## Pengujian baseline web 2.0

Audit akhir menjalankan 86 uji pada awal pemeriksaan dan menambahkan satu uji regresi untuk batas parameter benchmark. Pada 2 Desember 2026 seluruh 87 uji lulus di Linux dengan Python 3.12.14 dan 3.14.10. X11 virtual memungkinkan ketiga uji Tkinter ikut berjalan. Gunakan lingkungan virtual yang sudah dipasangi dependensi. Konfigurasi CI menjalankan unittest pada Ubuntu dan Windows dengan Python 3.10 dan 3.14. Periksa hasil untuk commit yang hendak dikumpulkan di [GitHub Actions](https://github.com/farizzz316/regujaga-ddp1/actions/workflows/test.yml).

- Uji mesin membandingkan kedua pencarian eksak dengan enumerasi independen untuk 65 kasus kecil. Pengujian terarah memeriksa prioritas, waktu, kapasitas, kunci, pemecah seri dan penghentian pencarian.
- Uji integrasi memakai Flask test client dan SQLite sementara. Contohnya transaksi gagal, pekerja dengan revisi lama, pemulihan draf, preview CSV/JSON, isolasi acara, ekspor, CSRF, kehadiran, persetujuan insiden dan simulasi tanpa mutasi.
- Smoke test Chromium membuat acara dari UI, menerapkan optimasi, memeriksa bahwa pratinjau insiden belum mengubah data, menerapkan pemulihan, menjalankan simulasi, membaca hasil unduhan CSV, dan membuka papan melalui navigasi seluler. Uji menggunakan database sementara.
- Pada pemeriksaan tata letak, dashboard ditinjau pada 1440 × 1000 dan 14 rute acara diperiksa pada 390 × 844. [Tangkapan layar](dashboard-v2.png)

Untuk mengulang uji browser dengan Playwright (dependensi pengembangan opsional, lisensi Apache-2.0):

```bash
python -m pip install playwright
python -m playwright install chromium
python scripts/browser_smoke.py
```

Jika Chromium sudah ada, berikan path melalui `--chromium`. CI standar menjalankan unittest. Smoke test browser dijalankan terpisah. Uji file picker Windows di laptop anggota, tampilan saat scaling berbeda dan pembukaan CSV di Excel memerlukan pemeriksaan pengguna.

## Hasil versi desktop 1.x

Pada baseline desktop `8a56a99`, seluruh 39 uji lulus. Pengujian di Debian Linux mencakup ketiga uji GUI pada Python 3.12.14 dengan Tk 9.0 dan Python 3.13.5 dengan Tk 8.6. Keduanya memakai layar virtual X11 pada mesin yang sama. Paket wheel juga berhasil dipasang di lingkungan virtual baru dan GUI memuat kedua posisi contoh.

| Percobaan dengan data demo | Greedy | Solver | Beban maksimum solver |
|---|---:|---:|---:|
| 01, semua hadir | 1/2 | 2/2 | 1 |
| 01, Bima (V02) batal | 1/2 | 1/2 | 1 |
| 02, jadwal berimbang | 6/6 | 6/6 | 2 |
| 03, kandidat terbatas | 2/4 | 2/4 | 1 |
| 01, batas node 0 | 1/2 | 1/2, belum terbukti optimal | 1 |

Untuk mereproduksi tabel dan memeriksa CSV hasil pembatalan, jalankan:

```bash
python demo.py
python demo.py --cancel V02 --export output/pembatalan.csv
python demo.py --scenario 2
python demo.py --scenario 3
python demo.py --limit 0
```

- **Algoritma.** Oracle menguji semua kombinasi penugasan pada 35 kasus kecil acak dengan seed tetap, memeriksa aturan secara mandiri, lalu membandingkan jadwal pilihan, cakupan, dan beban maksimum. Uji lain mencakup ID Unicode dan 1.100 posisi kosong dalam satu pencarian.
- **GUI.** Uji memeriksa data awal, greedy, optimasi, pembatalan, ekspor, pemulihan, batas node saat impor dan ID yang mengandung pemisah tampilan. Jika batas node salah saat pemulihan, daftar pembatalan dan hasil terakhir tetap konsisten.
- **CSV.** Uji membaca kembali berkas yang diekspor, termasuk status KOSONG dan ID serta nama relawan yang kosong. Uji kegagalan penggantian berkas memeriksa bahwa isi berkas tujuan sebelumnya tetap utuh.
- **Pemeriksaan kelompok.** Ulangi di desktop Windows anggota, gunakan dialog asli untuk memilih dan menyimpan berkas, lalu buka CSV di Excel. Catat versi Python, hasil suite, dan temuan aktual untuk laporan.
