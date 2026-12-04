# Sumber rancangan dan pembelajaran

Sumber berikut diperiksa pada 1 Desember 2026. Produk komersial dipakai untuk memahami pekerjaan koordinator. Data demo, antarmuka dan mesin pencarian ReguJaga dibuat untuk proyek ini.

| Sumber | Penerapan dalam ReguJaga |
|---|---|
| [VolunteerLocal](https://www.volunteerlocal.com/) | Pemisahan data profil relawan dari kebutuhan shift dan pengelolaan acara. |
| [Better Impact](https://www.betterimpact.com/how-we-help/volunteer-scheduling-software-features) | Kalender, penempatan dan analitik sebagai alur kerja koordinator. |
| [Employee Scheduling](https://developers.google.com/optimization/scheduling/employee_scheduling) | Pemodelan kebutuhan shift, pembagian beban dan preferensi. Solver proyek diimplementasikan dengan Python. |
| [Constraint Optimization](https://developers.google.com/optimization/cp) | Perbedaan kelayakan penempatan dan optimasi. |
| [Dokumentasi Flask](https://flask.palletsprojects.com/en/stable/) | Application factory, blueprint, Jinja dan server lokal. |
| [Flask Database](https://flask.palletsprojects.com/en/stable/tutorial/database/) dan [Python sqlite3](https://docs.python.org/3/library/sqlite3.html) | Database pada satu berkas, serialisasi write dan parameter query. |
| [Flask Testing](https://flask.palletsprojects.com/en/stable/tutorial/tests/) | Isolasi konfigurasi uji dan simulasi permintaan HTTP dengan test client. |
| [HTML dialog](https://developer.mozilla.org/en-US/docs/Web/HTML/Element/dialog) | Acuan interaksi dialog pada browser modern. |

Rujukan matching, penjadwalan cadangan dan penjelasan komparatif tersedia dalam [laporan audit dan pustaka penelitian](AUDIT_DAN_ROADMAP_V3.md). Importir XLSX memakai openpyxl (MIT) dengan defusedxml (PSF).

Flask, Werkzeug, Jinja2, MarkupSafe, itsdangerous, Click, dan Blinker menggunakan lisensi BSD-3-Clause. Paket dipasang melalui pip. SQLite berada di domain publik. Aset CSS, JavaScript dan ikon aplikasi disimpan lokal. OR-Tools dan layanan penjadwalan komersial tidak diperlukan saat menjalankan aplikasi.
