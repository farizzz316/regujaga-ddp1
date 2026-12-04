# Skenario video ReguJaga · 13 menit 30 detik

**Pertanyaan pembuka.** Tiga sesi memerlukan interpreter pada jam yang sama. Panitia memiliki satu interpreter berpengalaman. Jika ia absen, bagaimana koordinator membedakan kekurangan yang sudah ada dengan risiko tambahan, lalu menentukan profil cadangan yang dibutuhkan?

Siapkan dua acara sintetis baru, **Keterampilan Langka** dan **Jebakan Greedy**, masing-masing dengan **4 relawan, seed 42**. Beri label tab browser agar jelas data acara mana yang sedang dipakai. Siapkan hasil uji dari komputer kelompok dan satu templat impor sebelum merekam.

| Waktu | Tindakan di layar | Hal yang dijelaskan |
|---|---|---|
| 00:00–00:45 | Buka Pusat operasi Keterampilan Langka. | Kenalkan koordinator dan keputusan yang harus diambil. Sebutkan data sintetis dan batas satu hari per acara. |
| 00:45–01:45 | Buka profil V001 dan templat pada Impor data. Tunjukkan relawan, keahlian Interpretasi tingkat 3, ketersediaan, dan kursi Critical. | Terangkan persetujuan pratinjau. Jam, level keterampilan dan kapasitas menjadi masukan validator. |
| 01:45–03:10 | Lihat Matriks kapasitas 08.00–09.30 dan buka kelompok kursi. | P001, P002 dan P003 bersaing untuk V001. Sekurangnya dua kursi dari kelompok ini kosong. Interval setelahnya perlu dianalisis tersendiri. |
| 03:10–04:35 | Pada tab Jebakan Greedy jalankan Lab optimasi dengan input yang sama. | Pada data persiapan, greedy mengisi 3 dari 6 kursi dan solver tuntas mengisi 4 dari 6. Nara dapat mengisi Dokumentasi jika Bima menangani Registrasi. Baca status, node, dan waktu aktual. |
| 04:35–06:00 | Kembali ke Keterampilan Langka, optimalkan papan jadwal dan terapkan hasil aktif. Lalu jalankan uji N−1 di Perencanaan cadangan. | Solver dapat menempatkan V001 pada P003. Setelah itu lihat skenario yang mencapai semua kursi kritis serta skenario kehilangan V001. Saat ada batas waktu, sebutkan perbedaan kekurangan terbukti dan hasil belum pasti. |
| 06:00–07:25 | Pilih V001 sebagai relawan yang absen dan profil yang bisa direkrut. Tetapkan batas tambahan dua orang, lalu bandingkan cadangan. | Dalam dataset ini satu tambahan berprofil V001 dapat memulihkan kursi Critical. Jumlah minimum hanya berlaku untuk profil tersebut, target tersebut dan kondisi yang ditampilkan. Calon ini hipotetis. |
| 07:25–09:15 | Pilih Pusat insiden, pratinjau pembatalan V001 dan bandingkan perubahan minimum dengan penjadwalan global. Sebutkan siapa melepas atau menerima kursi, pilih satu usulan, lalu setujui. | Tidak ada orang baru yang direkrut oleh simulasi. Perubahan aktual hanya terjadi ketika disetujui. Kedua mode dapat menemukan hasil yang sama. Tunjukkan satu revisi di Riwayat jadwal. |
| 09:15–10:20 | Pada acara lain, jalankan Simulasi dengan pembatalan acak, seed tetap dan jumlah pengulangan kecil. | Baca input, denominasi dan frekuensi keluaran aktual. Uji N−1 menilai tiap orang secara terpisah, sementara simulasi bergantung asumsi gangguan dan pengulangan. |
| 10:20–11:10 | Buka Laporan, unduh CSV jadwal atau cetak HTML. Tunjukkan satu kursi kosong atau sudah terisi. | Terangkan keputusan yang bisa dibawa ke rapat panitia dan langkah mengecek ketersediaan pengganti. |
| 11:10–12:40 | Ikuti satu jalur Flask → layanan penjadwalan → validator → SQLite. Tampilkan uji oracle kecil, uji transaksi impor, dan hasil suite tim. | Tunjukkan penggunaan list/dict, fungsi, perulangan serta konsep di luar kelas berupa matching dan optimasi leksikografis. Jelaskan batas waktu pencarian. |
| 12:40–13:30 | Tutup dengan satu keputusan koordinator, temuan validasi nyata jika ada, dan riwayat PR yang benar-benar dikerjakan anggota. | Bedakan bukti kelayakan matematis dari bukti manfaat bagi pengguna. Sebutkan pekerjaan lanjutan yang didukung umpan balik. |

Pada segmen matriks, buka **Periksa hubungan kursi dan kandidat**. Tunjuk satu garis utuh dan dua garis putus-putus pada saksi tiga kursi interpreter. Lanjutkan dari baris V001 pada hasil N−1 ke percobaan profil cadangan. Gunakan durasi segmen yang sama.

**Sebelum menyerahkan.** Cek durasi akhir maksimal 15 menit, suara tiap anggota, keterbacaan teks dan akses tautan video. Untuk rekaman ulang, muat kembali demo baru agar percobaan dimulai dari kondisi yang sama. Sembunyikan akun, token, dan data relawan asli.
