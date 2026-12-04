# Instalasi Windows

1. Pasang Python 3.14 dari [python.org](https://www.python.org/downloads/windows/). Sertakan Python Launcher dan Tcl/Tk jika ingin mencoba GUI desktop lama. Buka PowerShell baru lalu jalankan `py --version`.
2. Ambil ReguJaga dari [branch antarmuka koordinator](https://github.com/farizzz316/regujaga-ddp1/tree/feature/regujaga-v3-ui-ux-refinement). Pilih **Code → Download ZIP**, lalu **Extract All**. Dengan Git, jalankan `git clone --branch feature/regujaga-v3-ui-ux-refinement https://github.com/farizzz316/regujaga-ddp1.git`.
3. Di folder berisi `run_web.py`, klik dua kali **JALANKAN_REGUJAGA_V2.bat**. Launcher menginstal seluruh isi `requirements.txt` ke `.venv`. Pada instalasi pertama, koneksi internet digunakan untuk Flask, openpyxl, defusedxml, dan dependensinya. Browser dapat dipakai untuk mengunduh templat Excel meski Microsoft Excel tidak terpasang. Tunggu hingga browser membuka alamat lokal.
4. Pilih acara demo kecil di halaman acara. Data tetap tersimpan ketika browser ditutup. Hentikan proses dengan Ctrl+C di jendela terminal setelah selesai.

### PowerShell

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run_web.py --open
```

Perintah menggunakan interpreter langsung sehingga pengaturan eksekusi skrip PowerShell tidak perlu diubah. Bila port 5000 sudah dipakai, tambahkan `--port 5050`. Jika browser tidak terbuka, kunjungi alamat yang dicetak terminal.

### Verifikasi

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe scripts\benchmark_v2.py
```

Untuk uji desktop lama, gunakan `py -m tkinter` lalu `py run.py`. Jika ingin memakai **UJI_WINDOWS.bat**, jalankan setelah memasang dependensi. Untuk memeriksa CSV laporan di Excel, pilih **Data → From Text/CSV**, UTF-8, pemisah koma. Dari halaman laporan, gunakan dialog cetak browser untuk menyimpan PDF.


### Memeriksa impor spreadsheet

Buat acara kosong dan buka **Impor data → Unduh templat Excel**. Isi sheet `volunteers` dan `positions`, simpan sebagai `.xlsx`, lalu pilih **Pratinjau impor**. Pastikan jam, level keterampilan, dan ID sesuai sebelum **Simpan hasil impor**. Simpan ID dengan nol awal sebagai teks di Excel.
