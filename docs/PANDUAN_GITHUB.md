# Bekerja di repositori ReguJaga

Repositori publik kelompok sudah tersedia di [farizzz316/regujaga-ddp1](https://github.com/farizzz316/regujaga-ddp1). Ketua mengundang anggota melalui **Settings → Collaborators**. Setiap anggota menerima undangan dengan akun sendiri.

## Mengambil kode dan mengirim perubahan

1. Clone repositori. Gunakan branch `main`. Buka folder yang berisi `run_web.py` (web V2) dan `run.py` (desktop V1).
2. Periksa identitas Git di komputer sendiri. Mulai branch dengan nama yang sesuai pekerjaan. Contoh berikut memakai tugas pengujian dataset.

   ```bash
   git clone https://github.com/farizzz316/regujaga-ddp1.git
   cd regujaga-ddp1
   git config user.name
   git config user.email
   git switch -c uji/dataset-acara
   ```

3. Kerjakan tugas yang disepakati. Simpan ekspor CSV dan cadangan JSON di `output/` atau di luar repositori. Hanya tambahkan data contoh yang diizinkan untuk dipublikasikan.
4. Siapkan lingkungan virtual dan dependensi sesuai [README](../README.md). Dari lingkungan itu, jalankan `python -m unittest discover -s tests -v`. Periksa `git diff`, tambahkan berkas yang dikerjakan dengan `git add <berkas>`, lalu periksa `git diff --cached`.
5. Buat commit dengan pesan yang menjelaskan perubahan aktual, lalu `git push -u origin HEAD`. Buka pull request dengan tujuan `main`. Minta rekan memeriksa perubahan dan hasil GitHub Actions sebelum merge.
6. Tautkan PR atau commit pada catatan tugas anggota. Untuk memeriksa riwayat gunakan `git log --all --oneline --graph`.

## Penyerahan

Ketua memeriksa akses tautan repositori dan video dari jendela privat. Anggota menautkan bukti pekerjaan masing-masing. Lihat [rencana kerja](RENCANA_KERJA.md) dan [skenario video](SKENARIO_DEMO.md).
