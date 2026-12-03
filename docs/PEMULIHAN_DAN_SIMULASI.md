# Pemulihan saat acara dan simulasi kesiapan

## Dari laporan hingga jadwal disetujui

```mermaid
flowchart TD
    A[Baca acara dan revisi] --> B[Terapkan fakta insiden pada salinan]
    B --> C[Temukan kursi dan kunci terdampak]
    C --> D[Optimasi dengan jadwal lama sebagai referensi]
    C --> E[Optimasi global]
    D --> F[Bandingkan cakupan, perubahan, beban dan kandidat]
    E --> F
    F --> G{Setujui rencana?}
    G -->|Batal| H[Selesai tanpa perubahan]
    G -->|Ya| I[Periksa tanda tangan, usia, acara, revisi dan kendala]
    I -->|Valid| J[Simpan kejadian dan penempatan dalam satu revisi]
    I -->|Kedaluwarsa| A
```

Pembatalan per acara memengaruhi tugas yang belum selesai. Laporan tidak hadir dapat dibatasi ke kursi terpilih. Check-out yang tercatat mempertahankan pemilik dan durasi kerja, termasuk ketika orang yang sama kemudian membatalkan. Terlambat memotong ketersediaan sebelum waktu kedatangan. Pengurangan ketersediaan mengambil irisan antara rentang lama dengan interval baru. Gangguan kebutuhan posisi mencakup pergeseran waktu, penambahan kursi sejenis, atau pembuatan posisi baru dengan keterampilan, prioritas dan lokasi tertentu.

Kedua metode pemulihan memakai peringkat cakupan kritis, tinggi dan total yang sama. Mode perubahan minimum menambahkan jumlah kursi yang berbeda dari penempatan sebelumnya sebagai biaya berikutnya. Untuk kedua mode, anggaran pencarian interaktif terbatas sehingga hasil dapat bersifat sementara. Sistem membandingkan jumlah petugas yang berpindah, waktu proses, selisih jam kerja dalam menit, dan cakupan. Rekomendasi lokal menguji kandidat terhadap penugasan lain di rencana perubahan minimum. Validator mengembalikan penyebab konkret termasuk bentrok interval, batas tugas dan keterampilan yang kurang.

Tanda tangan pratinjau mengikat rencana dengan nomor acara dan revisi selama 30 menit. Menyetujui rencana menyimpan pilihan persis seperti yang ditampilkan. Perubahan lain pada acara membatalkan persetujuan usang. Insiden tetap terbuka jika ada kursi terdampak yang kosong, termasuk kekosongan baru akibat pemindahan relawan. Setelah tiap kursi tersebut terisi, **Periksa dan tutup** mencatat penyelesaiannya sebagai revisi baru.

## Membaca hasil simulasi

Simulator mengulang gangguan pada salinan yang terpisah. Setiap ulangan dimulai dari data asli. Delapan pilihan gangguan meliputi pembatalan acak, pembatalan pilihan, kekurangan pada divisi, penambahan kursi kritis, pergeseran waktu acara, penurunan kapasitas tugas, penambahan cadangan dengan profil contoh, dan lonjakan kebutuhan. Seed menentukan sampel pembatalan dan pilihan profil posisi untuk lonjakan kebutuhan. Pengulangan skenario tanpa komponen acak menghasilkan hasil yang sama.

Pembatalan acak mengambil **ceil(persen × jumlah relawan aktif / 100)** orang, tanpa pengembalian dalam satu percobaan. Simulator memakai improved greedy yang deterministik dan menolak hasil heuristik yang terputus oleh batas waktu. Seluruh hasil berlaku untuk asumsi gangguan dan metode tersebut.

| Indikator | Perhitungan |
|---|---|
| Cakupan per percobaan | 100 × jumlah kursi yang terisi / jumlah kursi setelah gangguan. Simulasi memerlukan minimal satu kursi. |
| Rentang hasil | Rata-rata dan minimum persentase cakupan antarpercobaan. |
| Kegagalan kritis | Jumlah percobaan dengan setidaknya satu posisi kritis kosong / jumlah percobaan. |
| Penggantian rata-rata | Rata-rata jumlah kursi lama yang kini ditempati relawan berbeda. Kursi yang menjadi kosong dilaporkan sebagai kekosongan. |
| Pemakaian cadangan | Jumlah orang berstatus cadangan yang bertugas, dihitung sekali per orang per ulangan. Nilai puncak menggambarkan pemakaian dalam percobaan. |
| Kerentanan posisi | Frekuensi sebuah ID posisi kosong di antara seluruh percobaan. |

Skenario penambahan cadangan menyalin keterampilan, kapasitas dan ketersediaan profil yang dipilih. Kapasitas pengganti bergantung pada profil tersebut. Hasil simulasi tidak menyimpulkan kebutuhan cadangan universal atau probabilitas empiris pembatalan. Seluruh percobaan selesai tanpa menulis basis data.

## Kehadiran per shift

Check-in dan check-out mencatat jam sistem dalam WIB. Durasi berasal dari selisih kedua timestamp, dibulatkan ke bawah ke menit penuh. Check-in ganda dan check-out sebelum masuk ditolak. Jika penugasan terlanjur berganti, petugas yang sudah check-in dapat dicatat keluar melalui riwayat. Tautan **Laporkan tidak hadir** atau **Izin atau batal** membuka pratinjau insiden. Pada tanggal acara, shift yang sedang berjalan dan belum mencatat kedatangan ditandai di halaman Kehadiran.
