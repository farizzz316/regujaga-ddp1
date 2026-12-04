# Benchmark penjadwalan interval

Jalankan `python scripts/benchmark_v2.py` dari lingkungan virtual proyek. Skrip membuat snapshot sintetis berseed tetap. Setiap metode membaca snapshot yang sama, memakai kunci, aturan, dan fungsi objektif yang sama. Tidak ada perubahan pada acara di database. Setiap hasil diperiksa oleh validator. Waktu menggunakan `perf_counter` dan tidak mencakup pembuatan data, rendering, akses database atau verifikasi setelah proses pencarian.

## Hasil pengukuran

Python 3.12.14, Linux x86_64. Seed 42, 3000 node, 0.5 detik per eksekusi, 3 pengulangan.

| Dataset (relawan/kursi) | Metode | Terisi | Critical | Puncak tugas | Node | Pangkas | Status | Median ms |
|---|---|---:|---:|---:|---:|---:|---|---:|
| greedy (5/7) | greedy | 4 | 0 | 1 | 0 | 0 | heuristic | 0.057 |
| greedy (5/7) | improved | 5 | 0 | 1 | 0 | 0 | heuristic | 0.051 |
| greedy (5/7) | backtracking | 5 | 0 | 1 | 1309 | 0 | optimal | 5.054 |
| greedy (5/7) | optimized | 5 | 0 | 1 | 468 | 95 | optimal | 2.250 |
| greedy (5/7) | local | 5 | 0 | 1 | 0 | 0 | heuristic | 0.067 |
| seminar (8/10) | greedy | 10 | 2 | 2 | 0 | 0 | heuristic | 0.155 |
| seminar (8/10) | improved | 10 | 2 | 2 | 0 | 0 | heuristic | 0.097 |
| seminar (8/10) | backtracking | 10 | 2 | 2 | 3000 | 0 | node_limit | 20.440 |
| seminar (8/10) | optimized | 10 | 2 | 2 | 3000 | 165 | node_limit | 23.668 |
| seminar (8/10) | local | 10 | 2 | 2 | 0 | 0 | heuristic | 0.613 |
| festival (30/32) | greedy | 32 | 8 | 2 | 0 | 0 | heuristic | 0.784 |
| festival (30/32) | improved | 32 | 8 | 2 | 0 | 0 | heuristic | 0.919 |
| festival (30/32) | backtracking | 32 | 8 | 2 | 3000 | 0 | node_limit | 59.597 |
| festival (30/32) | optimized | 32 | 8 | 2 | 3000 | 11 | node_limit | 80.502 |
| festival (30/32) | local | 32 | 8 | 2 | 0 | 0 | heuristic | 15.322 |
| bentrok (80/82) | greedy | 82 | 20 | 2 | 0 | 0 | heuristic | 5.025 |
| bentrok (80/82) | improved | 82 | 20 | 2 | 0 | 0 | heuristic | 5.933 |
| bentrok (80/82) | backtracking | 82 | 20 | 2 | 3000 | 0 | node_limit | 150.186 |
| bentrok (80/82) | optimized | 82 | 20 | 2 | 3000 | 3 | node_limit | 208.094 |
| bentrok (80/82) | local | 82 | 20 | 2 | 0 | 0 | node_limit | 81.060 |

Kolom node menunjukkan simpul DFS. Greedy dan hill climbing tidak mengunjungi simpul DFS. Hill climbing menghitung percobaan tetangga melalui `moves_tested`, dengan batas yang sama seperti anggaran node DFS. Seluruh 60 hasil pada pengukuran ini lolos validasi.

## Interpretasi

- **Jebakan greedy.** Greedy mengisi 4 dari 7 kursi. Backtracking membuktikan optimum 5. Dengan MRV, LCV dan bound, jumlah simpul turun dari 1.309 menjadi 468.
- **Kasus penuh yang mudah ditemukan.** Pada festival, kelima metode mengisi 32 dari 32 kursi. Greedy menyelesaikan pencocokan di bawah 1 ms pada mesin uji. Menyatakan optimal menurut seluruh kriteria, termasuk pemerataan, preferensi dan pemecah seri, tetap memerlukan pencarian lebih lanjut.
- **Perbaikan lokal.** Pada festival dengan 30 relawan, improved greedy dan hill climbing sama-sama mengisi 8 kursi Critical, 8 High dan 32 kursi total. Hill climbing menerima dua pergantian yang memangkas total jeda antarshift dari 300 menjadi 60 menit. Skor dari komponen Critical sampai jumlah perpindahan lokasi tetap sama.
- **Anggaran habis.** Pada acara 80 relawan, solver optimized mencapai 3.000 simpul dengan 82 kursi terisi tanpa bukti optimalitas penuh. Percobaan tambahan pada festival 30 relawan, `solve(state, "optimized", time_limit=0)`, memberi `time_limit`, nol posisi terisi dan `optimal=False`. Kunci sah akan tetap dikembalikan bila ada.
- **Skalabilitas.** Waktu berbanding ukuran dan struktur input. Saat banyak kandidat setara, memeriksa setiap pemecah seri membutuhkan waktu. LCV juga membayar biaya evaluasi per pilihan. Operasi yang dibatasi waktu dapat berhenti pada titik yang berbeda di laptop lain.

Untuk menambahkan satu dataset festival, jalankan `python scripts/benchmark_v2.py --stress 120 --seed 7 --nodes 10000 --seconds 1 --repeat 3`. Opsi `--stress` menerima 2–500 relawan, dan `--repeat` menerima 1–100 pengulangan. Anggaran node dan waktu boleh nol. Gunakan jumlah pengulangan ganjil agar waktu median dan metrik penjadwalan pada satu baris berasal dari percobaan yang sama. Pengukuran waktu koordinasi manusia memerlukan uji lapangan terpisah.

Perbandingan dari commit baseline ke cabang perencanaan, termasuk uji N−1 sampai 200 relawan dan eksperimen cadangan, tersedia pada [benchmark pengembangan](BENCHMARK_V3.md).
