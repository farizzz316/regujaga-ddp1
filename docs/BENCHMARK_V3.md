# Benchmark perencanaan dan regresi solver

Pengukuran memakai acara sintetis dalam memori pada Linux x86_64, Python 3.12.14. Angka waktu mengukur pemanggilan fungsi Python. Pembuatan data, render browser, akses database dan pekerjaan koordinator berada di luar pengukuran. Jalankan dari lingkungan virtual proyek.

```powershell
py scripts/benchmark_v2.py
py scripts/benchmark_planning.py
```

## Sebelum dan sesudah pada lima metode

Pembanding adalah `main` pada commit `95e902a`. Kedua versi dijalankan dengan skrip benchmark solver yang sama, seed 42, 3.000 node, 0,5 detik per metode dan tiga pengulangan. Setiap hasil diperiksa dengan validator. Tabel memuat median waktu per metode. Pada semua 20 pasangan, cakupan, Critical terisi, puncak tugas, node, jumlah pangkasan dan status yang dilaporkan sama. Perubahan waktu mencakup pengaruh beban mesin, termasuk pada run yang lebih lambat. Tiga pengulangan ini mendeskripsikan satu lingkungan pengujian.

| Dataset (relawan/kursi) | Metode | Terisi | Critical | Node | Status | V2 ms | V3 ms |
|---|---|---:|---:|---:|---|---:|---:|
| greedy (5/7) | greedy | 4 | 0 | 0 | heuristic | 0.118 | 0.078 |
| greedy (5/7) | improved | 5 | 0 | 0 | heuristic | 0.069 | 0.068 |
| greedy (5/7) | backtracking | 5 | 0 | 1309 | optimal | 7.033 | 6.748 |
| greedy (5/7) | optimized | 5 | 0 | 468 | optimal | 3.003 | 3.110 |
| greedy (5/7) | local | 5 | 0 | 0 | heuristic | 0.092 | 0.091 |
| seminar (8/10) | greedy | 10 | 2 | 0 | heuristic | 0.118 | 0.104 |
| seminar (8/10) | improved | 10 | 2 | 0 | heuristic | 0.122 | 0.122 |
| seminar (8/10) | backtracking | 10 | 2 | 3000 | node_limit | 28.153 | 26.241 |
| seminar (8/10) | optimized | 10 | 2 | 3000 | node_limit | 37.330 | 30.809 |
| seminar (8/10) | local | 10 | 2 | 0 | heuristic | 0.745 | 0.726 |
| festival (30/32) | greedy | 32 | 8 | 0 | heuristic | 1.149 | 1.017 |
| festival (30/32) | improved | 32 | 8 | 0 | heuristic | 1.179 | 1.285 |
| festival (30/32) | backtracking | 32 | 8 | 3000 | node_limit | 126.327 | 90.238 |
| festival (30/32) | optimized | 32 | 8 | 3000 | node_limit | 183.667 | 237.548 |
| festival (30/32) | local | 32 | 8 | 0 | heuristic | 115.281 | 70.984 |
| bentrok (80/82) | greedy | 82 | 20 | 0 | heuristic | 22.371 | 11.679 |
| bentrok (80/82) | improved | 82 | 20 | 0 | heuristic | 11.707 | 18.415 |
| bentrok (80/82) | backtracking | 82 | 20 | 3000 | node_limit | 454.663 | 313.866 |
| bentrok (80/82) | optimized | 82 | 20 | 3000 | node_limit | 305.402 | 303.905 |
| bentrok (80/82) | local | 82 | 20 | 0 | node_limit | 133.667 | 120.061 |

Kasus jebakan greedy tetap membedakan metode. Greedy mengisi 4/7, optimized mengisi 5/7 dan menuntaskan bukti optimal dalam 468 simpul. Pada dataset 80 relawan seluruh kursi terisi; penelusuran exact berhenti pada batas node. Kolom node menghitung simpul DFS. Jumlah percobaan perubahan hill climbing menggunakan penghitung terpisah.

## Absensi tunggal dan cadangan

Skrip memulai festival dari jadwal improved greedy. Uji N−1 mengubah satu orang aktif menjadi batal per skenario. Satu saksi yang lolos validator cukup untuk menyatakan bahwa semua kursi Critical dapat terisi setelah gangguan itu. Jika heuristic belum menemukan saksi, DFS berbatas mencoba menyelesaikannya. Tabel menampilkan statistik dari pengulangan dengan waktu tengah, termasuk kasus yang terlewat ketika anggaran global habis.
Python 3.12.14, Linux x86_64. Seed 42, 3 pengulangan, 1200 node, 0.05 dtk/kasus dan 1.0 dtk global N−1.

| Relawan/kursi | Dicoba | Ada saksi | Kurang terbukti | Belum pasti | Belum diuji | Median ms |
|---|---:|---:|---:|---:|---:|---:|
| 8/10 | 8 | 8 | 0 | 0 | 0 | 1.613 |
| 30/32 | 30 | 30 | 0 | 0 | 0 | 43.417 |
| 80/82 | 80 | 80 | 0 | 0 | 0 | 760.091 |
| 200/202 | 20 | 20 | 0 | 0 | 180 | 1002.085 |

| Dataset cadangan | K | Status | Batas bawah | Batas atas | Median ms |
|---|---:|---|---:|---:|---:|
| Interpreter · profil sesuai | 3 | minimum_proven | 1 | 1 | 0.094 |
| Interpreter · profil lain | 3 | insufficient | 4 | — | 0.102 |
| Festival · 30 orang | 3 | minimum_proven | 0 | 0 | 98.592 |

- Pada festival 80 relawan, ditemukan saksi untuk semua 80 kemungkinan absensi tunggal dalam pengulangan tengah. Pada 200 relawan, 180 skenario belum dikerjakan. Kesimpulan untuk 20 orang pertama tidak berlaku bagi 180 orang sisanya.
- Pada profil interpreter, hilangnya satu-satunya orang dengan keterampilan bahasa membuat satu kursi Critical kosong. Satu salinan profil yang sesuai menghasilkan saksi. Nol salinan terbukti kurang sehingga batas minimum adalah satu untuk target dan model tersebut. Profil lain tidak memiliki keterampilan wajib; hingga tiga salinan tetap terbukti kurang. Batas bawah 4 dalam tabel menyatakan semua nilai 0–3 sudah dikesampingkan, tanpa menyatakan bahwa empat orang akan cukup.
- Pada contoh festival, kursi Critical masih dapat terisi setelah V001 batal. Untuk absensi ini kebutuhan tambahan minimum adalah nol. Skenario ini tidak menentukan jumlah cadangan yang harus direkrut untuk melindungi semua acara.
- Batas waktu diperiksa secara kooperatif. Validasi saksi dan penyelesaian operasi yang sedang berlangsung dapat menambah beberapa milidetik. Banyaknya kasus yang dicoba dapat berbeda antarproses meskipun seed sama. Penghitungan cadangan memakai batas per pencarian untuk k = 0…K. N−1 memiliki batas tambahan untuk keseluruhan enumerasi.
- Skala yang diukur adalah hingga 200 relawan dan 202 kursi pada dataset sintetis ini. Perubahan pola keterampilan, banyaknya kunci, dan tingkat tumpang-tindih dapat mengubah hasil dan biaya komputasi.

Untuk mengisolasi pengaruh batas pada perangkat sendiri, gunakan `py scripts/benchmark_planning.py --sizes 8 30 80 200 --seed 42 --repeat 3 --nodes 1200 --case-seconds 0.05 --total-seconds 1`. Gunakan `--total-seconds 0` untuk mereproduksi seluruh skenario N−1 belum diuji. Skrip membandingkan snapshot awal dan akhir untuk mendeteksi perubahan data oleh perhitungan.
