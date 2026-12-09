# ReguJaga · Organic Intelligence

## 1. Gambaran proyek

**Resilient Volunteer Scheduling & Decision Support System.** ReguJaga membantu koordinator acara memilih siapa yang dapat mengisi suatu kursi, menguji apa yang terjadi jika satu orang absen, lalu memutuskan penyesuaian jadwal. Aplikasi web berjalan pada komputer koordinator. Proyek kelompok DDP1 (CSGE601020), Fasilkom UI, semester gasal 2026/2027.

![Pusat operasi ReguJaga pada acara sintetis](docs/ui/final/command-center.png)

## 2. Masalah yang diteliti

Dalam studi konferensi ASEAN For The People 2025, seorang koordinator dan empat relawan menjelaskan penempatan berdasarkan pengalaman dan kemampuan bahasa, perubahan jadwal pembicara, serta kelelahan. Peneliti mengusulkan personel cadangan dan jeda terstruktur. ReguJaga mengambil satu keputusan dari masalah itu. Bila tiga sesi serentak membutuhkan interpreter dan hanya satu orang memenuhi syarat, koordinator perlu tahu kursi mana yang harus didahulukan serta profil siapa yang perlu dicari. Studi tersebut merupakan bukti lapangan dari peneliti lain. [Studi kasus](https://doi.org/10.61696/juparita.v4i3.1224) · [Kajian tujuh sumber dan batas penerapannya](docs/LANDASAN_MASALAH.md)

## 3. Pengguna sasaran

Koordinator relawan acara kampus satu hari memasukkan syarat dan ketersediaan, memilih jadwal, lalu menyetujui perubahan. Ketua panitia dapat membaca laporan kursi kosong dan kebutuhan cadangan. Koordinator tetap perlu mengonfirmasi kesediaan orang yang ditugaskan.

## 4. Nilai tambah

Dari satu snapshot acara, koordinator dapat mengikuti kekurangan dari kursi yang berebut kandidat, ke nama orang yang absensinya mengganggu tugas Critical, sampai ke percobaan penambahan cadangan. Hasil membedakan jadwal pengganti yang sudah ditemukan, kekurangan yang dapat dibuktikan, dan pencarian yang belum selesai.

## 5. Fitur utama

| Saat digunakan | Keputusan dan keluaran |
|---|---|
| Menyiapkan acara | Impor CSV/XLSX dengan pratinjau, kelola profil, cek benturan interval dan kebutuhan keterampilan dalam matriks kapasitas. |
| Menetapkan jadwal | Bandingkan lima metode dalam Lab optimasi, periksa alasan penempatan, kunci kursi dan terapkan draf ke papan jadwal. |
| Menyiapkan cadangan | Uji N−1 dan bandingkan jumlah salinan profil yang dapat memulihkan kursi Critical. |
| Menangani acara | Gunakan Event Map, catat kehadiran, pratinjau insiden, lihat orang yang perlu diberi tahu, ekspor CSV atau pulihkan versi jadwal. |

[Panduan pengguna](docs/PANDUAN_PENGGUNA.md) · [Atlas Penugasan](docs/ATLAS_PENUGASAN.md) · [Desain antarmuka](DESIGN.md) · [Matriks fitur dan keterbatasan](docs/V3_COMPLIANCE_MATRIX.md)

## 6. Perbandingan solusi

SignUpGenius mendokumentasikan tautan pendaftaran dan pengingat, VolunteerLocal menghubungkan jobs/shifts dengan kehadiran, dan Better Impact menyediakan portal penjadwalan mandiri. Tabel manual fleksibel untuk daftar sederhana. ReguJaga berfokus pada keputusan koordinator ketika keterampilan langka, waktu bertabrakan, atau satu orang batal. Fitur vendor yang belum terkonfirmasi ditandai dalam matriks. [Perbandingan dan dokumentasi resmi](docs/ANALISIS_KOMPETITIF.md)

## 7. Arsitektur

Browser mengirim formulir ke blueprint Flask. Rute memuat snapshot dan nomor revisi dari SQLite. Mesin Python menghitung pada data di memori. Koordinator memeriksa hasil melalui template Jinja, lalu menerapkan perubahan melalui transaksi yang memeriksa revisi. Tkinter memakai model slot V1 dan tetap dapat dijalankan terpisah. [Diagram arsitektur dan alur data](docs/ARSITEKTUR.md) · [Skema database](docs/DATABASE_SCHEMA.md)

Kode aplikasi berada di `src/regujaga/`, dengan rute, templat dan aset di `web/` di dalamnya. `data/demo/` memuat CSV sintetis, `scripts/` berisi eksperimen dan smoke test, sedangkan `tests/` berisi suite unittest.

## 8. Teknologi di luar fondasi DDP1

Dua integrasi terlihat langsung saat demo. Pada matriks kapasitas, *bipartite matching* menghubungkan kursi dan kandidat yang benar-benar tersedia bersamaan. Pada penjadwalan, DFS memakai MRV, LCV serta branch and bound untuk membandingkan jadwal sah. Flask/Jinja, SQLite berversi, uji oracle independen dan CI melengkapi jalur dari formulir sampai hasil yang tersimpan. [Pemetaan konsep, fungsi, contoh dan batas](docs/PEMETAAN_MATERI_DDP1.md)

## 9. Desain algoritma

Solver memeriksa keterampilan, ketersediaan, batas beban, waktu istirahat, perjalanan, penugasan terkunci dan tugas selesai. Di antara jadwal sah, ia mengutamakan Critical, High, lalu total kursi terisi. Pada pemulihan, meminimalkan perubahan terhadap jadwal lama menjadi pertimbangan berikutnya. Greedy dan local search menghasilkan kandidat. Backtracking dan optimized dapat membuktikan optimum ketika pencarian tuntas. [Objektif dan kendala](docs/ALGORITMA_V2.md) · [Pemulihan insiden](docs/PEMULIHAN_DAN_SIMULASI.md)

## 10. Hasil benchmark

Pada jebakan greedy sintetis dengan lima relawan dan tujuh kursi, greedy mengisi empat kursi, improved greedy dan optimized mengisi lima. Optimized menelusuri 468 node untuk membuktikan hasil, sedangkan backtracking menelusuri 1.309. Cakupan yang sama pada metode heuristik belum membuktikan optimalitas. Tabel lengkap mencakup empat dataset, waktu median, pelanggaran, risiko N−1 dan perubahan saat insiden. [Benchmark dan grafik](docs/BENCHMARK_V3.md)

## 11. Instalasi

Gunakan Python 3.10 atau lebih baru. Pada Windows ekstrak repositori dan klik **JALANKAN_REGUJAGA.bat**. Untuk memasang dan menjalankan dari PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run_web.py --open
```

Pada Linux atau macOS:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python run_web.py
```

Buka **http://127.0.0.1:5000**. Gunakan `--port 5050` untuk port alternatif dan Ctrl+C untuk berhenti. Flask menyediakan server web, openpyxl dan defusedxml mendukung impor workbook, Pillow menangani gambar. SQLite disediakan Python. Aset frontend sudah disertakan. Jalur desktop lama memakai `python run.py` dan memerlukan Tcl/Tk. [Panduan Windows](docs/INSTALASI_WINDOWS.md) · [Panduan Tkinter](docs/DESKTOP.md) · [Build frontend](docs/MOTION_DESIGN_SYSTEM.md)

## 12. Penggunaan pertama

1. Pada **Daftar acara**, muat **Keterampilan Langka**, empat relawan, seed 42. Buka **Matriks kapasitas** pukul 08.00–09.30 dan periksa kandidat P001–P003.
2. Optimalkan dan terapkan jadwal dari **Papan jadwal**. Di **Perencanaan cadangan**, jalankan **Uji ketahanan N−1** dan buka baris V001.
3. Bandingkan absen V001 dengan penambahan satu orang berprofil V001. Baca cakupan Critical dan batas minimum profil.
4. Di **Pusat insiden**, pratinjau pembatalan V001. Periksa perubahan penghuni, terapkan usulan, lalu buka riwayat dan laporan CSV.
5. Untuk data sendiri, unduh templat dari **Impor data** dan periksa pratinjau sebelum konfirmasi. Database lokal berada di `instance/regujaga.sqlite3`. Simpan backup sebelum memindahkan instalasi.

## 13. Pengujian

Dari akar proyek dengan virtual environment aktif:

```bash
python -m unittest discover -s tests -v
python scripts/benchmark_v2.py
python scripts/benchmark_planning.py
```

Linux tanpa layar memerlukan Xvfb untuk mengikutsertakan pengujian Tkinter. Playwright dan Chromium hanya diperlukan untuk smoke test browser. [Bukti pengujian](docs/PENGUJIAN.md) · [CI main terintegrasi](https://github.com/farizzz316/regujaga-ddp1/actions/runs/48224941385)

## 14. Keterbatasan

Waktu dimodelkan pada satu hari. Matching menjelaskan kekurangan lokal per interval. N−1 menguji satu absensi pada satu waktu. Percobaan cadangan memakai profil hipotetis dan anggaran pencarian terbatas. Data demo bersifat sintetis. Manfaat waktu kerja, retensi, dan penerimaan panitia kampus memerlukan pengukuran lapangan. [Lembar validasi pengguna](docs/VALIDASI_PENGGUNA.md)

## 15. Kontribusi kelompok

Pada basis `212f255` terdapat 57 commit yang dapat dijangkau dari main, termasuk merge. Fariz 26, Adam 7, Hanif 7, serta Codex/OpenAI Codex 17. Fariz tercatat sebagai author integrasi Organic Intelligence (`d3f4199`), Adam sebagai author Atlas Penugasan (`482aab0`). Pada PR #18–#21, misalnya, Hanif menggabungkan perubahan database dan tes media, Adam menggabungkan perubahan Actions dan smoke Event Map, sedangkan commit implementasinya beratribusi Codex. Pengembangan juga menggunakan Antigravity. Analisis, penulisan dan pengujian pembaruan dokumentasi ini dibantu Codex. [Riwayat basis](https://github.com/farizzz316/regujaga-ddp1/commits/212f2550b97c06503a61a0b051dfafffeb12063f/) · [Aturan kontribusi](CONTRIBUTING.md)

Fariz diusulkan memeriksa algoritma dan benchmark, Adam kebutuhan pengguna dan perbandingan produk, Hanif sumber, instalasi dan catatan pengujian. Pemeriksaan anggota dicatat setelah dilaksanakan. [Pembagian tugas dan bukti yang masih dibutuhkan](CHECKPOINT.md)

## 16. Referensi

Studi konferensi Indonesia memberi konteks penempatan dan cadangan. Kaur dkk. membahas preferensi, Sperling dan Schryen membahas urutan tujuan, dan Wickert dkk. membahas ketahanan jadwal. [Bibliografi lengkap dan DOI](docs/REFERENSI.md) · [Metode, populasi dan temuan](docs/LANDASAN_MASALAH.md)

## 17. Video demonstrasi

Naskah 14 menit membagi layar antara latar belakang, demo langsung dan penelusuran kode. Tautan YouTube final belum tercantum pada saat pemeriksaan. Kelompok perlu merekam, memeriksa durasi serta akses penonton, kemudian menambahkan tautannya di bagian ini. [Naskah dan checklist rekaman](docs/SKENARIO_DEMO.md) · [Kesiapan menurut enam kriteria rubrik](docs/MATRIKS_RUBRIK_DDP1.md)
