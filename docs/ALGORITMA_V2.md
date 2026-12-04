# Mesin penjadwalan interval

`src/regujaga/engine.py` memecahkan penempatan relawan dalam satu hari acara. Setiap kursi mempunyai ID. Kebutuhan tiga petugas direpresentasikan sebagai tiga kursi sehingga penugasan bersifat satu orang per kursi. Jadwal adalah dictionary dari ID kursi ke ID relawan. Kursi tanpa entri berarti kosong. Mesin membaca snapshot dan mengembalikan dictionary baru.

## Aturan yang diperiksa

- Rentang menit memakai interval setengah terbuka `[mulai, selesai)`. Shift 08.00–10.00 dan 09.00–11.00 bertabrakan. Shift 08.00–10.00 dan 10.00–12.00 dapat diisi orang yang sama jika jeda yang diwajibkan nol. Aplikasi mengelola satu tanggal per acara.
- Seluruh interval shift harus tercakup oleh ketersediaan relawan. Dua jendela ketersediaan yang bertemu atau beririsan dianggap bersambung. Satu menit kosong di antaranya sudah memutus cakupan.
- Relawan harus memenuhi **setiap** keterampilan pada level minimum. Status batal atau tidak hadir menutup seluruh pilihan untuk relawan tersebut.
- Hitung jumlah dan total menit semua tugas relawan. Untuk perpindahan ke lokasi berbeda, jarak antarshift harus setidaknya istirahat minimum relawan ditambah waktu perjalanan acara. Untuk lokasi sama, cukup istirahat minimum.
- `reasons(state, pid, vid, assignment)` menjelaskan uji penggantian lokal dengan mengabaikan penghuni lama kursi target. `validate` memeriksa seluruh penugasan termasuk kewajiban kunci. Jika kunci sudah tidak layak, solver mengembalikan kesalahan yang merinci masalah. Koordinator perlu meninjau kunci itu.
- Mesin memakai fungsi `_eligible` dan `_workload` yang juga digunakan validator penugasan manual. Jalur otomatis mengevaluasi tugas yang sudah ditempatkan dan setiap pilihan calon. Oracle pada pengujian membangun ulang aturan secara independen.

## Urutan keputusan

Semua komponen berikut dibandingkan dari kiri ke kanan. Perbaikan pada komponen awal selalu menang.

| Urutan | Keputusan | Definisi |
|---|---|---|
| 1–3 | Maksimalkan Critical, High, lalu total terisi | Hitung kursi, termasuk tiap kursi tambahan pada peran yang sama |
| 4 | Minimalkan gangguan | Banyak ID kursi dengan penghuni berbeda antara versi awal dan usulan, termasuk pergantian dari/ke kosong. Komponen ini bernilai nol pada penghitungan global |
| 5–6 | Ratakan distribusi jumlah dan menit tugas | Untuk N orang (semua relawan aktif serta petugas nonaktif yang sudah menyelesaikan tugas), hitung N × Σx² − (Σx)², setara dengan jumlah kuadrat selisih semua pasangan. Nol untuk N=0 |
| 7 | Maksimalkan kecocokan preferensi | Satu poin untuk penugasan yang nama peran atau salah satu keterampilannya disukai relawan |
| 8–10 | Minimalkan pemakaian cadangan, perpindahan lokasi, lalu waktu tunggu | Hitung penugasan cadangan, perubahan lokasi antarshift berurutan, dan total menit jeda antarshift bagi tiap relawan |
| Terakhir | Pecahkan seri | Baca kursi menurut ID terurut. Prioritaskan kursi terisi, lalu ID relawan terkecil menurut urutan Unicode Python |

`objective` mengembalikan biaya untuk diminimalkan. Cakupan dan preferensi diberi tanda negatif. Satu orang dengan dua kursi Normal berturut-turut dan satu kursi Critical yang meliputi kedua interval akan ditempatkan di kursi Critical. Total terisinya bisa turun dari dua menjadi satu. Contoh tersebut diuji di `test_critical_can_cost_two_noncritical_seats`.

## Cara mencari

```mermaid
flowchart TD
    A[Periksa kunci] -->|sah| B[Bangun domain kandidat setiap kursi]
    A -->|gagal| X[Beritahu koordinator]
    B --> C[Susun jadwal greedy sebagai incumbent]
    C -->|heuristik| H[Laporkan hasil feasible]
    C -->|DFS| D[Pilih kursi]
    D --> E[Coba satu kandidat atau cabang kosong]
    E --> F[Propagasi domain dan periksa batas cakupan]
    F -->|masih mungkin| D
    F -->|daun| G[Bandingkan skor dan simpan jadwal terbaik]
    G --> I[Undo lalu coba pilihan lain]
    I --> D
    D -->|stack habis| J[Optimal terbukti]
    D -->|batas tercapai| H
```

- **Greedy** membaca kursi dalam urutan snapshot dan mengambil kandidat sah pertama menurut ID. Ia dapat menghabiskan kandidat multikeahlian pada kursi yang lebih mudah.
- **Improved greedy** mengurutkan kursi menurut prioritas, ukuran domain awal, dan ID. Pilihan relawan mengutamakan kesinambungan saat recovery, beban saat ini, preferensi, status cadangan, dan ID.
- **Hill climbing** memulai dari improved greedy, kemudian mencoba satu pergantian relawan atau satu pengisian kursi kosong per langkah. Hanya perbaikan biaya yang ketat dan sah yang diterima. Satu putaran tanpa perbaikan berarti optimum lokal untuk tetangga yang diperiksa. Kunci dipertahankan. Batas node pada mode ini membatasi jumlah calon perubahan yang diuji (`moves_tested`).
- **Backtracking** mengawali dengan incumbent improved greedy, lalu mencoba setiap pilihan sah dan cabang kosong menggunakan urutan kursi snapshot. Karena kursi boleh kosong, setiap penempatan parsial yang legal bisa dilengkapi dengan membiarkan kursi lain kosong.
- **Optimized backtracking** memilih kursi dengan domain dinamis terkecil (MRV). Untuk setiap relawan calon, ia menghitung domain kursi lain yang akan kehilangan calon itu. Pilihan dengan opsi hilang paling sedikit dicoba dulu (LCV).
- **Forward checking** meneruskan domain yang diperbarui ke anak. Penugasan baru hanya mengubah kapasitas, beban, atau bentrok relawan yang dipilih. Kursi dengan domain kosong dipastikan kosong di seluruh cabang itu dan dikeluarkan dari pencarian. Inilah propagasi yang digunakan.
- **Branch and bound** menjumlahkan kursi yang telah terisi dan semua kursi yang masih memiliki setidaknya satu calon. Hitungan Critical, High, dan total ini batas atas, karena ia mengabaikan kompetisi kandidat antarkursi. Cabang dipangkas bila tripel batas itu sudah kalah dari incumbent. Seri masih perlu diperiksa untuk objektif berikutnya.
- Setiap generator DFS menyimpan pilihan aktif dan langkah undo. Stack Python eksplisit menelusuri anak hingga selesai. Jadwal terbaik disalin agar tetap tersedia setelah undo. Penetapan anggaran nol node mengembalikan incumbent jika batas waktu mengizinkan penyusunannya.

## Status dan reproduksibilitas

`heuristic` berarti layak tanpa pembuktian optimum. `optimal` hanya muncul bila seluruh pohon yang relevan telah selesai diperiksa. `time_limit` dan `node_limit` menunjukkan penyebab pemotongan. `partial` adalah dimensi terpisah sehingga jadwal dapat **parsial dan terbukti optimal** sekaligus. Pada waktu nol, kunci sah sudah menjadi solusi parsial awal. Batas waktu bersifat kooperatif, diperiksa antarlangkah; validasi kunci dan satu langkah Python yang sedang berjalan dapat melewati ambang singkat.

Percobaan dengan batas node tetap dan waktu memadai deterministik pada snapshot dan urutan input yang sama. Batas waktu dinding bisa menghentikan pencarian pada node yang berbeda antarpercobaan. `nodes` menghitung simpul DFS yang benar-benar dimasuki. Heuristik melaporkan nol simpul DFS. `pruned` mencatat cabang yang berhenti oleh bound. `forced_empty` menghitung kejadian penghapusan domain kosong di seluruh pohon.

## Kompleksitas dan batas penggunaan

Misalkan P banyak kursi, V banyak relawan, T batas banyak tugas per relawan, W banyak interval ketersediaan, dan K banyak keterampilan wajib. Penyusunan domain awal memerlukan hingga O(PV × (W log W + K + T)). Greedy memeriksa calon lalu tugas terdahulu dalam O(PVT) setelah domain siap. Improved greedy menambah pengurutan kursi O(P log P) dan kandidat hingga O(PV log V). Kedua heuristik menyimpan hingga O(PV) kandidat.

DFS memiliki paling banyak (V+1)^P daun. Versi dasar memeriksa kelayakan setiap percabangan. Optimasi menambah biaya per simpul untuk LCV dan propagasi, hingga O(PV × (V+T)) pada simpul dengan banyak calon. Penghematan bergantung pada pruning. Kedalaman stack paling banyak P. Versi dasar menyimpan dictionary domain sisa per tingkat. Versi optimasi menyimpan daftar opsi terpangkas dan daftar domain anak, dengan batas konservatif O(P²V) ruang aktif; ia tidak menyimpan seluruh pohon.

Hill climbing mengevaluasi paling banyak anggaran calon perubahan. Tiap evaluasi memeriksa satu penugasan terhadap jadwal kerja dan menghitung kembali skor jadwal, hingga O(P log P + V) pada data dengan jumlah keterampilan dan jendela waktu terbatas. Satu perpindahan dapat bermanfaat untuk penempatan dengan beban yang setara tetapi jeda tunggu berbeda. Metode ini tidak menjamin peningkatan atas setiap dataset.

Pemodelan menggunakan menit bulat, satu hari acara, waktu perpindahan seragam untuk lokasi berbeda, serta ketersediaan yang diinput koordinator. Tidak ada prediksi keterlambatan. Skenario/lab mengukur hasil pada snapshot aktual. Algoritma matching sederhana tidak memodelkan kapasitas durasi dan istirahat lintas shift. Hasil benchmark tersedia di [benchmark](BENCHMARK.md).

## Analisis setelah pembatalan dan kapasitas serentak

**N−1.** Ambil salinan penugasan untuk satu absensi. Lepas kunci masa depan yang dimiliki orang itu, pertahankan checkout dan kunci lainnya. Gunakan jadwal tersisa sebagai solusi awal. Jika semua Critical masih terisi, validasi jadwal tersebut. Jika belum, gunakan improved greedy lalu pencarian MRV berbatas untuk menemukan saksi atau membuktikan kekurangan. Lakukan untuk setiap relawan aktif sampai anggaran global habis. Biaya paling besar berasal dari pencarian penjadwalan ulang untuk setiap orang. Satu kasus yang belum diuji membuat kesimpulan tentang seluruh acara belum lengkap.

**Jumlah cadangan.** Misalkan k adalah banyak salinan satu profil yang ditambahkan sesudah pembatalan tertentu. Jika k salinan cukup, jadwal saksi yang sama juga sah dengan k+1 salinan. Jika pencarian lengkap membuktikan k belum cukup, minimum setidaknya k+1. Uji 0 sampai batas pilihan koordinator dan berhenti saat batas atas ditemukan, dengan tetap menyiapkan perbandingan 0 vs 1. Minimum terbukti hanya jika batas bawah dan atas sama. Contoh satu-satunya interpreter absen dan satu salinan dapat mengisi kursi Critical. Bukti nol salinan kurang menghasilkan minimum satu interpreter untuk skenario ini.

**Matching dan sertifikat Hall.** Bagi hari pada setiap tepi shift, gunakan interval setengah terbuka. Dalam setiap irisan, bangun graf kursi–relawan menggunakan syarat sepanjang shift serta semua penempatan tetap. Cari jalur penambah sampai matching maksimum. Dari kursi yang tidak terpasang, telusuri sisi secara berselang-seling. Himpunan kursi terjangkau S dengan kandidat N(S) memberikan kekurangan |S| − |N(S)|. Misalnya tiga kursi serentak dan satu interpreter menghasilkan defisit sedikitnya dua. Waktu pencarian untuk satu graf dengan P kursi dan E sisi paling banyak O(P × (P + V + E)), dengan V jumlah relawan. Pembentukan domain dan pengulangan pada irisan lain menambah biaya. Hasil irisan yang terhenti sebelum matching selesai dikecualikan.

**Serah terima dan pemilihan jadwal.** Bandingkan dua penugasan sah. Sisi orang lama → kursi → orang baru membentuk komponen terpisah untuk dijelaskan ke koordinator. Untuk dua usulan insiden, sebuah usulan mendominasi bila setidaknya satu indikator lebih baik dan semua indikator lainnya setara atau lebih baik. Pada Lab, dua risiko sebelum penggantian dihitung langsung dari beban tiap orang. Kurangi cakupan Critical dengan beban Critical yang paling besar jika satu orang absen, dan hitung ulang secara terpisah untuk cakupan total. Keduanya dapat memiliki saksi absensi yang berbeda. Kandidat portofolio dinilai pada skenario yang sama. [Matriks dan batas fitur](V3_COMPLIANCE_MATRIX.md) · [Pengukuran](BENCHMARK_V3.md)
