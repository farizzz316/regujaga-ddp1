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
## Pustaka kajian masalah

Judul, penulis dan tahun artikel dicocokkan dengan penerbit atau metadata DOI. Untuk tiga artikel Elsevier, uraian metode dan temuan dibatasi pada informasi abstrak terindeks. Sampel dan batas generalisasi dirangkum pada [landasan masalah](LANDASAN_MASALAH.md).

1. 'Ais, Azzah Rihhadatul, & Mochamad Amboro Alfianto (2026). *Analisis Manajemen Volunteer dalam Penyelenggaraan Event: Studi Kasus ASEAN For The People Conference 2025*. Jurnal Pariwisata Tawangmangu, 4(3). Tahun pada judul merujuk ke konferensi. [DOI](https://doi.org/10.61696/juparita.v4i3.1224)
2. Meng, Qingchun, Bo Feng, & Guodong Yu (2025). *Dynamic volunteer assignment: Integrating skill diversity, task variability and volunteer preferences*. Transportation Research Part E, 197, 104068. [DOI](https://doi.org/10.1016/j.tre.2025.104068) · [Abstrak RePEc](https://econpapers.repec.org/RePEc:eee:transe:v:197:y:2025:i:c:s1366554525001097)
3. Kaur, Milan Preet, Safron Smith, Jennifer A. Pazour, & Ana Duque Schumacher (2022). *Optimization of volunteer task assignments to improve volunteer retention and nonprofit organizational performance*. Socio-Economic Planning Sciences, 84, 101392. [DOI](https://doi.org/10.1016/j.seps.2022.101392) · [Abstrak RePEc](https://econpapers.repec.org/RePEc:eee:soceps:v:84:y:2022:i:c:s0038012122001872)
4. Sperling, Martina, & Guido Schryen (2022). *Decision support for disaster relief: Coordinating spontaneous volunteers*. European Journal of Operational Research, 299(2), 690–705. [DOI](https://doi.org/10.1016/j.ejor.2021.08.022) · [Abstrak RePEc](https://econpapers.repec.org/RePEc:eee:ejores:v:299:y:2022:i:2:p:690-705)
5. Wickert, Toni Ismael, Pieter Smet, & Greet Vanden Berghe (2021). *Quantifying and enforcing robustness in staff rostering*. Journal of Scheduling, 24, 347–366. [DOI](https://doi.org/10.1007/s10951-021-00686-7)
6. Power, Gareth, & Olesya Nedvetskaya (2022). *An Empirical Exploration of Volunteer Management Theory and Practice: Considerations for Sport Events in a “Post-COVID-19” World*. Frontiers in Sports and Active Living, 4, 689209. [DOI](https://doi.org/10.3389/fspor.2022.689209)
7. Sport England (tanpa tahun). *Planning and organising*. Panduan institusional untuk klub dan pengelola relawan. [Halaman resmi](https://microsites.sportengland.org/guidance-and-support/volunteering-qa/planning-and-organising)

Dokumentasi produk untuk perbandingan fitur dicantumkan pada baris produk masing-masing di [analisis kompetitif](ANALISIS_KOMPETITIF.md).
