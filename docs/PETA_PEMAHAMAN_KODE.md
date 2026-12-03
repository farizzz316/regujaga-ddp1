# Peta pemahaman kode ReguJaga

Mulailah dari tindakan koordinator, lalu telusuri perpindahan data melalui formulir, aturan dan penyimpanan. Nama modul pada tabel berawal di `src/regujaga/`.

## Dari klik ke jadwal baru

| Tindakan | Fungsi yang dibaca | Pertanyaan yang harus bisa dijawab |
|---|---|---|
| Mulai aplikasi lokal | `run_web.py`, `web/__init__.py · create_app` | Di mana host lokal, database, blueprint dan pemeriksaan CSRF dikonfigurasi? |
| Muat acara seminar sintetis | `datasets.py · demo_state`, `web/roster.py · events`, `web/store.py · create_event` | Mengapa dua acara bisa sama-sama mempunyai V001 tanpa mencampur penugasan? |
| Tambah relawan dan posisi | `web/roster.py · volunteers, positions`, `web/roster_fields.py · parse_skills, availability` | Di mana level keahlian dan interval diterjemahkan dari formulir ke data terstruktur? |
| Periksa kekurangan sebelum optimasi | `web/board.py · matrix_data`, `engine.py · reasons` | Mengapa dua calon lokal pada tiap kursi belum menjamin semua kursi terisi serentak? |
| Jalankan algoritma | `web/board.py · _submit, _run`, `engine.py · solve, objective, validate` | Kapan jadwal parsial boleh disebut terbukti optimal? Apa yang diperiksa lagi sebelum menyimpan hasil worker? |
| Tetapkan dan kunci secara manual | `web/board.py · seat`, `engine.py · reasons, validate` | Bagaimana validator menguji pengganti pada kursi yang sudah berpenghuni? |
| Tangani pembatalan | `operations.py · incident_state, recovery, compare, record_recovery` dan `web/operations.py · incidents` | Mengapa satu perubahan status dapat berdampak pada beberapa kursi? Bagian mana menghasilkan pratinjau dan bagian mana menyimpan persetujuan? |
| Catat kehadiran | `operations.py · mark_attendance`, `web/operations.py · attendance` | Apa perbedaan jam penugasan terencana dan durasi check-in/check-out aktual? |
| Simulasikan pembatalan | `operations.py · simulate`, `web/operations.py · simulate` | Bagaimana salinan data dan seed menjaga acara aktif serta memungkinkan pengulangan? |
| Bandingkan revisi atau restore | `web/history.py · timeline`, `web/store.py · version, assignment_diff, restore_schedule` | Jika aturan hari ini berbeda, apa yang terjadi ketika mencoba mengembalikan jadwal kemarin? |
| Lihat ringkasan dan ekspor | `web/dashboard.py · summarize, report_data, reports`; `web/history.py · backup` | Dari data apa jumlah kursi kosong berasal? Apa perbedaan CSV laporan dengan backup JSON? |

**Latihan menelusuri satu penugasan.** Pilih kursi Critical pada papan. Catat rentang waktunya, keterampilan minimum, kandidat yang ditolak dan penyebabnya. Bandingkan jadwal sebelum dan sesudah satu pembatalan lewat Incident Center. Periksa perubahan versi dan satu baris hasil ekspor yang terkait. Jelaskan setiap angka menggunakan data acara.

## Membaca mesin pencarian

1. Gambar dua shift di garis waktu. Hitung `gap` pada `_workload` untuk interval bertemu persis, beririsan, dan cukup berjeda untuk perpindahan lokasi.
2. Ambil dua jadwal feasible. Gunakan `objective` untuk menunjukkan komponen pertama yang membedakan keduanya. Tambahkan `previous` dan jelaskan apakah urutannya berubah.
3. Bandingkan iterasi improved greedy, percobaan tetangga hill climbing, kemudian DFS optimized. Pada DFS, generator anak berhenti saat `yield`. Parent melanjutkan undo setelah anak selesai. Pada hill climbing, hanya solusi sah yang lebih baik yang dipertahankan.
4. Cocokkan hasil solver dengan `tests/test_engine.py · oracle`. Oracle memakai produk Kartesius, mengecek pasangan shift sendiri, lalu menghitung biaya pemerataan dari selisih kuadrat antarpasangan. Ia dapat mendeteksi kesalahan bersama pada skor atau validator solver.
5. Baca pengukuran dan batasannya pada [benchmark](BENCHMARK.md). Bedakan waktu perhitungan dari waktu pengguna menyelesaikan pekerjaan.

## Desktop dan CLI generasi pertama

| Modul | Peran yang dipelajari |
|---|---|
| `models.py` | Dataclass `Volunteer`, `Position`, `ScheduleResult`. Pada versi desktop, `None` menandai kursi kosong. |
| `csv_io.py`, `rules.py` | Muat CSV, periksa slot diskret, kapasitas dan peran lalu verifikasi hasil. Ekspor juga menangani sel yang berpotensi dibaca spreadsheet sebagai formula. |
| `baseline.py`, `solver.py` | Greedy urutan masukan dibanding DFS dengan MRV, batas cakupan dan stack eksplisit. |
| `ui.py`, `app.py`, `run.py` | Callback Tk untuk membatalkan relawan, menghitung ulang dan memperbarui tabel. |
| `demo.py` | Jalur terminal untuk skenario lama, batas node, pembatalan dan ekspor. |

```powershell
py demo.py --cancel V02
py demo.py --limit 0
py scripts/benchmark_v2.py
py -m unittest discover -s tests -v
```

Untuk hubungan dengan konsep kuliah, lihat [pemetaan materi DDP1](PEMETAAN_MATERI_DDP1.md). Untuk kontrak algoritma web, lihat [mesin penjadwalan interval](ALGORITMA_V2.md).
