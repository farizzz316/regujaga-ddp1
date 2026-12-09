# Benchmark perencanaan dan regresi solver

## Pengukuran terintegrasi · 9 Desember 2026

Basis kode `212f255`, Python 3.14.10, Linux x86_64. Dua skrip bawaan dijalankan berurutan. Setiap metode menerima snapshot sintetis yang sama untuk dataset tersebut, seed 42, maksimum 3.000 node dan 0,5 detik per eksekusi. Tiga ulangan memberi median waktu per pasangan. Pembangkitan data, akses SQLite, render halaman dan waktu kerja koordinator berada di luar pengukuran. [Skrip solver](../scripts/benchmark_v2.py) · [Skrip analisis N−1](../scripts/benchmark_planning.py)

```bash
python scripts/benchmark_v2.py
python scripts/benchmark_planning.py
```

![Kursi terisi pada jebakan greedy dan median waktu kelima metode pada empat dataset sintetis](benchmark-penjadwalan.png)

Panel kiri memakai skala kursi 0–7. Panel kanan memakai skala log pada kedua sumbu agar waktu submilidetik dan ratusan milidetik tetap terbaca. Setiap ukuran mewakili dataset berbeda, sehingga garis penghubung tidak mengestimasi laju pertumbuhan algoritma.

| Dataset (relawan/kursi) | Metode | Cakupan | Critical | Pelanggaran | Node DFS | Median ms | Status | Optimum terbukti |
|---|---|---:|---:|---:|---:|---:|---|---|
| greedy (5/7) | greedy | 4/7 | 0/0 | 0 | 0 | 0.106 | `heuristic` | belum |
| greedy (5/7) | improved | 5/7 | 0/0 | 0 | 0 | 0.080 | `heuristic` | belum |
| greedy (5/7) | backtracking | 5/7 | 0/0 | 0 | 1309 | 6.874 | `optimal` | ya |
| greedy (5/7) | optimized | 5/7 | 0/0 | 0 | 468 | 3.234 | `optimal` | ya |
| greedy (5/7) | local | 5/7 | 0/0 | 0 | 0 | 0.114 | `heuristic` | belum |
| seminar (8/10) | greedy | 10/10 | 2/2 | 0 | 0 | 0.105 | `heuristic` | belum |
| seminar (8/10) | improved | 10/10 | 2/2 | 0 | 0 | 0.127 | `heuristic` | belum |
| seminar (8/10) | backtracking | 10/10 | 2/2 | 0 | 3000 | 27.951 | `node_limit` | belum |
| seminar (8/10) | optimized | 10/10 | 2/2 | 0 | 3000 | 34.773 | `node_limit` | belum |
| seminar (8/10) | local | 10/10 | 2/2 | 0 | 0 | 1.013 | `heuristic` | belum |
| festival (30/32) | greedy | 32/32 | 8/8 | 0 | 0 | 1.082 | `heuristic` | belum |
| festival (30/32) | improved | 32/32 | 8/8 | 0 | 0 | 1.202 | `heuristic` | belum |
| festival (30/32) | backtracking | 32/32 | 8/8 | 0 | 3000 | 86.157 | `node_limit` | belum |
| festival (30/32) | optimized | 32/32 | 8/8 | 0 | 3000 | 115.268 | `node_limit` | belum |
| festival (30/32) | local | 32/32 | 8/8 | 0 | 0 | 24.689 | `heuristic` | belum |
| bentrok (80/82) | greedy | 82/82 | 20/20 | 0 | 0 | 7.026 | `heuristic` | belum |
| bentrok (80/82) | improved | 82/82 | 20/20 | 0 | 0 | 8.588 | `heuristic` | belum |
| bentrok (80/82) | backtracking | 82/82 | 20/20 | 0 | 3000 | 230.267 | `node_limit` | belum |
| bentrok (80/82) | optimized | 82/82 | 20/20 | 0 | 3000 | 307.068 | `node_limit` | belum |
| bentrok (80/82) | local | 82/82 | 20/20 | 0 | 0 | 130.139 | `node_limit` | belum |

`0/0` berarti dataset tidak memiliki kursi Critical. Seluruh **60 jadwal** melewati validator. Node DFS nol pada local search berarti metode itu menilai perpindahan, dan anggaran node dipakai untuk membatasi banyaknya percobaan perpindahan. Pada jebakan greedy, improved greedy mengisi satu kursi tambahan. Backtracking dan optimized membuktikan optimum yang sama. Optimized memangkas 95 cabang. Pada tiga dataset lainnya DFS mencapai batas node. Walau semua kursi terisi, komponen seperti pemerataan dan preferensi masih mungkin membaik.

### Cakupan analisis N−1 dan cadangan

Kasus festival dibangkitkan untuk tiap ukuran dan jadwal awal memakai improved greedy. Satu orang aktif dihilangkan per skenario. Anggaran per skenario 1.200 node dan 0,05 detik dengan batas global 1 detik untuk N−1. Metrik skenario diambil dari ulangan tengah setelah diurutkan berdasarkan durasi. Target keberhasilan ialah seluruh kursi Critical terisi. Calon cadangan pada tabel kedua merupakan salinan profil dalam memori.

| Relawan/kursi | Dicoba | Ada saksi | Kurang terbukti | Belum pasti | Belum diuji | Median ms |
|---|---:|---:|---:|---:|---:|---:|
| 8/10 | 8 | 8 | 0 | 0 | 0 | 1.480 |
| 30/32 | 30 | 30 | 0 | 0 | 0 | 44.844 |
| 80/82 | 80 | 80 | 0 | 0 | 0 | 742.962 |
| 200/202 | 20 | 20 | 0 | 0 | 180 | 1001.980 |

| Dataset cadangan | K | Status | Batas bawah | Batas atas | Median ms |
|---|---:|---|---:|---:|---:|
| Interpreter · profil sesuai | 3 | minimum_proven | 1 | 1 | 0.098 |
| Interpreter · profil lain | 3 | insufficient | 4 | — | 0.120 |
| Festival · 30 orang | 3 | minimum_proven | 0 | 0 | 100.634 |

Untuk 200 relawan, 20 skenario memperoleh saksi, sedangkan 180 tidak sempat diuji. Kesimpulan ketahanan untuk seluruh acara masih terbuka. Batas bawah 4 pada eksperimen profil tak sesuai berarti jumlah 0–3 telah terbukti kurang. Empat tambahan belum diuji.

### Pembatalan yang dapat diulang dalam demo

Gunakan *Keterampilan Langka*, empat relawan, seed 42, terapkan hasil optimized, lalu batalkan V001. Status awal dan kedua pencarian pemulihan adalah `optimal`. Validator menerima jadwal awal dan kedua usulan. Reproduksi dari akar proyek dengan interpreter virtual environment:

```python
import sys
sys.path.insert(0, "src")
from regujaga.datasets import demo_state
from regujaga.engine import solve, validate
from regujaga.operations import recovery
from regujaga.resilience import analyze_n_minus_one
from regujaga.reserves import compare_reserves

s = demo_state("langka", 4, 42)
s["assignments"] = solve(s, "optimized")["assignment"]
after, impact = recovery(s, {"type": "cancel", "vid": "V001"})
for mode, plan in impact["plans"].items():
    print(mode, plan["changed"], plan["assignment"], validate(after, plan["assignment"]))
print(analyze_n_minus_one(s)["counts"])
print(compare_reserves(s, "V001", "V001", 2)["reserve_plan"])
```

| Kondisi | Cakupan | Critical | Selisih dari jadwal aktif |
|---|---:|---:|---|
| Awal | 4/6 | 1/1 | P003 dan P005 dipegang V001. P004 dipegang V004, P006 dipegang V002. |
| Setelah V001 batal, rencana minimal | 2/6 | 0/1 | P003 dan P005 menjadi kosong. V004 dan V002 tetap di kursi semula. |
| Setelah V001 batal, rencana global | 2/6 | 0/1 | Selisih identik. Kedua usulan mengubah dua kursi dan melibatkan satu orang. |

Dari empat skenario N−1, tiga memperoleh saksi dan satu membuktikan kekurangan. Dengan V001 absen, nol cadangan terbukti kurang dan satu salinan profil V001 mengembalikan cakupan 4/6 serta Critical 1/1. Batas bawah dan atas sama-sama satu. Ini memberi koordinator profil yang dapat diuji kelayakannya saat merekrut orang sungguhan.

## Arsip pengukuran versi sebelumnya

Pengukuran memakai acara sintetis dalam memori pada Linux x86_64, Python 3.12.14. Angka waktu mengukur pemanggilan fungsi Python. Pembuatan data, render browser, akses database dan pekerjaan koordinator berada di luar pengukuran. Jalankan dari lingkungan virtual proyek.

```powershell
py scripts/benchmark_v2.py
py scripts/benchmark_planning.py
```

### Sebelum dan sesudah pada lima metode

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

### Absensi tunggal dan cadangan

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
