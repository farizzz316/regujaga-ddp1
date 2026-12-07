# Antigravity / Engineering Handoff Checkpoint

**Tanggal pembaruan:** 7 Desember 2026
**Project root tervalidasi:** `regujaga-ddp1-main (7) (1)/regujaga-ddp1-main (7)/regujaga-ddp1-main (7)/regujaga-ddp1-main`

## 1. Baseline source code & checkpoint sebelumnya
- **Baseline ZIP:** `regujaga-ddp1-main (7) (1).zip` (dievaluasi pada workspace lokal).
- **Status checkpoint sebelumnya (Antigravity):** 5 dari 6 kelompok pekerjaan selesai sebelum terhenti karena quota (`media.py`, `maps.py`, `dashboard.py`, avatar presets `avatar-01..08.png`, 7 map presets, `dashboard-motion.js`, `qa_browser.py`, `test_accuracy_and_media_v3.py`), sementara regression test & browser QA akhir belum selesai dijalankan.
- **Kekurangan audit awal:**
  - `docs/ANTIGRAVITY_HANDOFF.md` dan `CONTRIBUTING.md` belum tersedia.
  - `.venv` bawaan ZIP menunjuk ke path interpreter mesin penulis sebelumnya (`C:\Users\User\...`) sehingga tidak portabel.
  - `src/regujaga/web/media.py` baru memeriksa magic bytes + header dimensi tanpa dekode penuh piksel gambar (dan fixture `make_jpeg()` hanya menghasilkan header SOF0 tanpa data piksel).

## 2. Kondisi baseline test (sebelum perbaikan)
Dijalankan dengan virtual environment Python 3.14.6 bersih (`Flask 3.1.3`, `openpyxl 3.1.5`, `defusedxml 0.7.1`):
- `python -m unittest discover -s tests -v`: **155 tes ditemukan, 153 lulus, 2 gagal** (13.275s):
  1. `test_cancellation_assignment_solver_and_recovery_consistency`: `board_lab.html` membandingkan `state.benchmark_rev != rev`, padahal `board.py` / `store.save_event` menaikkan `rev` menjadi `rev + 1` saat menyimpan hasil benchmark, sehingga peringatan kedaluwarsa muncul meski data operasional tidak berubah.
  2. `test_upload_replace_persist_backup_restore_delete_and_security`: fixture edit relawan `V008` mengubah keahlian menjadi `Registrasi:2`, padahal `V008` sedang ditugaskan di `P008` (`Logistik`), sehingga validator server menolak dengan HTTP 400.

## 3. Pekerjaan yang sedang berjalan & langkah berikutnya
- **Milestone aktif:** Membuat checkpoint awal (selesai), lalu memperbaiki dua test failure + bug `benchmark_stale` di `board.py`/`board_lab.html` serta implementasi dekode gambar penuh menggunakan Pillow di `media.py`.
- **File target berikutnya:**
  - `src/regujaga/web/board.py` & `src/regujaga/web/templates/board_lab.html`
  - `src/regujaga/web/media.py` & `requirements.txt` / `pyproject.toml`
  - `tests/test_accuracy_and_media_v3.py`
- **Next executable step:** Instal `Pillow`, perbaiki `media.py` dengan dekode gambar nyata + re-encoding/strip EXIF aman, perbaiki logika `benchmark_stale`, dan jalankan ulang seluruh 155+ regression tests.

## Verifikasi kandidat publikasi

Kandidat memakai isi `a.zip` di dalam empat volume 7z. Arsip 7z berukuran 102.279.573 byte, cocok dengan SHA-256 `c273cef4b7538ceb804d47f27f09ad327df37ef00b9f264c02b01e448049867b`, dan kedua lapisan arsip lolos pemeriksaan integritas. Suite awal kandidat lulus 156/156 pada Linux, Python 3.14.10, dengan Xvfb untuk Tkinter.
