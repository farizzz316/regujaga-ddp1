# Riset desain Botanical Command

| Sumber terpilih | Masalah ReguJaga dan keputusan | Penggunaan |
|---|---|---|
| [Timeline, Aceternity](https://21st.dev/community/components/aceternity/timeline/default) | Pengguna perlu mengikuti satu kursi yang kehilangan petugas. Urutan keadaan memakai nama dan hasil solver di dalam HTML. | Katalog mencantumkan MIT. Pola urutan diadaptasi dengan Jinja dan CSS. |
| [Number Ticker](https://21st.dev/community/components/magicui/number-ticker/default) dan [Bento Grid](https://21st.dev/community/components/magicui/bento-grid/default) | Persentase sendiri menyembunyikan penyebut. Cincin dipasangkan dengan jumlah posisi dan indeks yang membuka kursi. | Katalog mencantumkan MIT. Implementasi Antigravity dipertahankan dan diberi navigasi. |
| [Text Generate Effect](https://21st.dev/community/components/aceternity/text-generate-effect/default) | Judul muncul sekali dalam nama aksesibel yang tetap utuh. Versi Minimal langsung menampilkan pertanyaan. | Referensi MIT. Pemisahan judul ditangani SplitText sesuai lisensi standar GSAP. |
| [Deputy scheduling](https://www.deputy.com/features/scheduling-software) dan [Carbon data table](https://carbondesignsystem.com/components/data-table/usage/) | Jam, cakupan dan pemeriksaan identitas perlu berdekatan. Tautan sesi membuka interval yang tepat. Pemilih kursi melengkapi hover pada graf. | Referensi perilaku produk. Aset dan merek tetap milik pemiliknya. |
| [Task list](https://design-system.service.gov.uk/components/task-list/) dan [Pause, Stop, Hide](https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html) | Tindakan berikut dan keterangan hasil tetap terbaca tanpa gerak. Tombol jeda dan mode Minimal tersedia selama demonstrasi. | Pedoman desain dan aksesibilitas, tanpa distribusi aset rujukan. |
| [Motion AI Kit](https://motion.dev/docs/ai-kit), [ScrollTrigger](https://gsap.com/docs/v3/Plugins/ScrollTrigger/) dan [Rough Notation](https://roughnotation.com/) | Efek masuk dipisah dari tindakan server. Toolkit pengembang proyek dan dokumentasi MCP dipakai saat meninjau mode Minimal. Anotasi hanya untuk keputusan utama. | Motion dan Rough Notation MIT, GSAP menggunakan lisensi standar. Runtime menggunakan bundel lokal. |

Pertimbangan lain meliputi border bergerak, tombol magnetis, shimmer, menu radial, Lottie dan WebGL. Pada papan yang padat, gerakan serentak mempersulit perbandingan jam. Pilihan akhir memakai tooltip, penanda terisi/kosong, tombol yang tetap pada tempatnya dan feedback hanya selama pekerjaan nyata. Ilustrasi daun dibuat khusus untuk tiga tahap penanganan absensi. Rujukan produk profesional menjadi inspirasi alur, tanpa salinan aset galeri maupun perpindahan ke React.

Pola pencarian Linear dan dialog Command di shadcn/ui membantu membedakan perpindahan halaman dari tindakan cepat. Ctrl+K membuka dialog, tombol panah memilih hasil dan Escape menutupnya. Jinja menghasilkan tautan yang menuju formulir yang benar. Durasi transisi pendek pada ruang operasi mengikuti kebutuhan perpindahan fokus saat membaca tabel. Referensi ini digunakan untuk perilaku, tanpa menyalin sumber komponen atau aset produk. [Linear Search](https://linear.app/docs/search) · [Command](https://ui.shadcn.com/docs/components/command) · [Durasi gerak, Nielsen Norman Group](https://www.nngroup.com/articles/animation-duration/)

## Arsip keputusan versi Codex

Pada baseline `bbc51ed`, pusat operasi sudah dapat menunjukkan enam kursi terisi dari sepuluh dan langkah berikutnya. Grafik sesi belum membawa koordinator ke kursi pada interval tersebut. Pemeriksaan saksi di matriks memerlukan pencocokan manual antara label kursi dan garis. Halaman awal menawarkan formulir sebelum menjelaskan masalah yang dapat dicoba. Temuan ini berasal dari inspeksi produk dan data sintetis. [Baseline](https://github.com/farizzz316/regujaga-ddp1/tree/bbc51edab1cb673d9639271487c5d91a52927990) · [Audit sebelumnya](UX_AUDIT.md)

| Arah yang dievaluasi | Aplikasi pada kasus interpreter | Keputusan |
|---|---|---|
| Kinetic Precision | Waktu mulai, ID kursi dan cakupan dapat dipindai dalam satu bidang. Filter sesi membawa pengguna ke blok yang sebenarnya. | Arah utama ruang kerja. Tipografi angka tabular, navigasi biru tua dan batas antarkolom mendukung data padat serta cetak. |
| Immersive Operations | Pengunjung mengikuti shift pukul 08.00 dan melihat tiga kursi yang membutuhkan interpreter. | Dipakai pada panduan opsional. Judul per kata dan progres gulir membagi cerita menjadi pengenalan dan percobaan. Beban GSAP serta Lenis terisolasi pada satu rute. |
| Tactile Enterprise | Menekan tombol, memilih kursi atau membuka rincian memberi respons pendek. | Dipakai pada kontrol. Tombol tetap bisa diaktifkan dengan keyboard. Pelacakan penunjuk, pantulan dan latar bergerak terus-menerus tidak diperlukan untuk pekerjaan ini. |

**Komposisi.** Dua bidang pertama dashboard menjawab berapa posisi terisi dan apa yang perlu dikerjakan. Di ponsel, prioritas penempatan muncul sebelum grafik. Ukuran kartu mengikuti tugasnya. Lembar shift pada panduan merender posisi pertama dari `demo_state("langka", 8, 42)`. Formulir tombol demo mengirim parameter yang sama setelah dipilih. Angka pada produk dapat ditelusuri ke kursi, revisi atau hasil pencarian. Label demo sintetis tetap terlihat.

## Komponen yang dipelajari

| Referensi | Prinsip dan interaksi | Adaptasi, biaya dan aksesibilitas |
|---|---|---|
| Bento Grid, Dillion Verma, lisensi MIT pada katalog | Pengelompokan asimetris membuat keputusan utama lebih menonjol. | Dua bidang ringkasan disusun dengan CSS Grid. Indeks posisi memakai tautan HTML asli. Kartu informasi statis mempertahankan posisi saat disentuh. Tanpa React, Tailwind atau salinan kode. [Komponen](https://21st.dev/community/components/magicui/bento-grid/default) |
| Text Generate Effect, Manu Arora, lisensi MIT pada katalog | Kata masuk berurutan dalam satu judul. | Pada `/panduan`, GSAP membagi teks asli menjadi span, ScrollTrigger memicu sekali saat judul masuk layar. Nama aksesibel tetap satu kalimat. Teks lengkap disajikan oleh Flask. Motion berkurang menonaktifkan pemisahan kata. [Komponen](https://21st.dev/community/components/aceternity/text-generate-effect/default) |
| GOV.UK Task list | Tahap persiapan perlu memiliki tujuan dan status yang dapat diperiksa. | Persiapan acara mengarah ke data asli. Impor menandai tahap pemilihan dan pratinjau dengan semantik langkah. [Panduan](https://design-system.service.gov.uk/components/task-list/) |
| IBM Carbon Data table | Pemilihan baris, filter dan rincian mendukung pemeriksaan data padat. | Pilihan relawan massal diberi latar, jumlah terpilih dan label. Bukti graf tetap tersedia sebagai tabel. [Panduan](https://carbondesignsystem.com/components/data-table/usage/) |

Grain berupa titik CSS statis di kertas panduan. Permukaan tabel dan kontrol memakai warna solid demi kontras. Glassmorphism dan WebGL Vanta menambah biaya komposit tanpa menjelaskan konflik jadwal. Lottie dan Rough Notation menambah aset untuk informasi yang telah disampaikan blok jadwal serta garis matching. Menu radial memperpanjang lintasan keyboard pada lima kelompok menu. Ketiganya dievaluasi sebagai alternatif desain. Pengukuran performa hanya mencakup implementasi yang benar-benar dijalankan.

## Perangkat dan lisensi

Cloud Environment Runtime digunakan untuk checkout, jaringan, dependensi dan pengujian. Git, GitHub CLI, npm, esbuild, Python, Chromium, Playwright, axe-core dan FFmpeg digunakan untuk implementasi serta bukti. Motion AI Kit 14.5.0 dipasang untuk Codex dalam scope proyek. Konfigurasi server gratis berada di `.codex/config.toml`. Panduan `motion`, `animate`, CSS versus Motion, dan vanilla JS dibaca dari server Motion melalui MCP. Instalasi kit bersifat alat pengembang. Menjalankan aplikasi lokal tidak menghubungi server tersebut. Figma, Firecrawl, Miro dan plugin penelitian tidak digunakan dalam revisi ini. Artefak Figma pada dokumentasi lama berasal dari pengembangan sebelumnya. [Motion AI Kit](https://motion.dev/docs/ai-kit) · [Referensi awal](DESIGN_REFERENCES.md)

GSAP dan ScrollTrigger memakai lisensi standar GSAP. Motion dan Lenis memakai MIT. DM Sans menyertakan SIL OFL lokal. Bundel menyertakan pemberitahuan GSAP dan teks lisensi pustaka yang didistribusikan. [Lisensi GSAP](https://gsap.com/standard-license/) · [Lisensi bundel](../src/regujaga/web/static/motion/LICENSES.txt)
