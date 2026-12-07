# Panduan Kontribusi ReguJaga (DDP1 Fasilkom UI)

Dokumen ini menjelaskan cara menyiapkan lingkungan lokal, menjalankan pengujian, membangun aset frontend, dan menjaga mutu repositori untuk proyek kelompok mata kuliah Dasar-Dasar Pemrograman 1 (CSGE601020), Fakultas Ilmu Komputer Universitas Indonesia.

## 1. Lingkungan pengembangan lokal

Aplikasi dirancang berjalan penuh secara lokal tanpa server publik atau layanan berbayar:

- **Python:** 3.10 atau lebih baru (`Flask`, `openpyxl`, `defusedxml`, `Pillow`).
- **Node.js & npm:** hanya diperlukan saat mengubah berkas sumber animasi di `frontend/src/`. Bundel hasil build (`src/regujaga/web/static/motion/`) sudah disertakan sehingga pengguna akhir tidak memerlukan Node.js.

### Penyiapan Python

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run_web.py --open
```

Di Linux/macOS:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python run_web.py
```

Aplikasi desktop legacy (Tkinter) tetap tersedia melalui:

```bash
python run.py
```

## 2. Pengujian wajib sebelum commit

Setiap perubahan harus lolos seluruh suite pengujian dari akar repositori (folder yang memuat `run_web.py` dan `requirements.txt`):

```bash
python -m unittest discover -s tests -v
```

Untuk pengujian browser end-to-end, aksesibilitas (`axe-core`), dan tangkapan visual (memerlukan Chrome/Chromium lokal):

```bash
python scripts/qa_browser.py
```

Untuk build ulang bundel frontend setelah mengubah berkas di `frontend/src/`:

```bash
npm ci
npm run build
```

## 3. Aturan mutu dan integritas

1. **Integritas algoritma:** Jangan mengubah fungsi objektif leksikografis, batas node/waktu, atau kendala keras penjadwalan tanpa bukti regresi dan pembaruan dokumentasi algoritma.
2. **Akurasi data dan klaim:** Setiap metrik UI wajib konsisten dengan sumber data SQLite dan rumus yang terdokumentasi (misalnya Cakupan Kritis dihitung per kursi Critical terisi dibagi total kursi Critical; hasil batas waktu/node tidak boleh dilaporkan sebagai optimal terbukti).
3. **Keamanan media & masukan:** Unggahan gambar (avatar maupun denah acara) wajib melewati dekode penuh di `src/regujaga/web/media.py`, batas ukuran & dimensi, validasi MIME/ekstensi, perlindungan decompression bomb, serta penghapusan metadata sensitif (EXIF).
4. **Identitas visual:** Pertahankan sistem desain *Organic Intelligence* (`organic.css`, `botanical.css`, `app.css`), hindari emoji sebagai ikon antarmuka, dan pertahankan dukungan `prefers-reduced-motion` serta aksesibilitas WCAG 2.2 AA.
5. **Kebersihan repositori:** Jangan menyertakan `.venv/`, `node_modules/`, `__pycache__/`, berkas database pribadi (`instance/*.sqlite3`), atau kredensial ke dalam commit maupun arsip distribusi.

## 4. Transparansi kolaborasi & alat bantu

Proyek ini merupakan karya kelompok mahasiswa DDP1 Fasilkom UI (`https://github.com/farizzz316/regujaga-ddp1`). Dalam pengembangannya, asisten rekayasa AI (Codex dan Antigravity) digunakan secara transparan untuk membantu audit kode, penulisan pengujian regresi, penyempurnaan antarmuka, serta dokumentasi. Setiap perubahan tetap diverifikasi melalui eksekusi suite pengujian dan pemeriksaan browser nyata.
