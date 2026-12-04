# Penyimpanan SQLite

Aplikasi memakai satu berkas SQLite lokal. Setiap acara mempunyai nomor internal dan revisi aktif. Identitas relawan atau kursi, misalnya V001, hanya berlaku di dalam acara tersebut. Versi historis menyimpan nama dan aturan pada waktu perubahan sehingga penugasan lama tetap dapat dibaca setelah roster diedit. Implementasi ada di [store.py](../src/regujaga/web/store.py).

```mermaid
erDiagram
    events ||--|{ versions : memiliki
    versions ||--o{ schedule_drafts : mendasari
    versions ||--o{ import_previews : mendasari
    events {
        integer id PK
        integer rev FK
        text name
        text status
    }
    versions {
        integer event_id PK, FK
        integer rev PK
        text reason
        text created
        text payload
    }
    schedule_drafts {
        integer id PK
        integer event_id FK
        integer base_rev FK
        text reason
        text payload
    }
    import_previews {
        text token PK
        integer event_id FK
        integer base_rev FK
        integer expires
        text payload
    }
```

| Tabel | Isi dan aturan |
|---|---|
| `events` | Nama dan status untuk daftar acara. Pasangan `(id, rev)` menunjuk ke satu versi milik acara yang sama. |
| `versions` | Satu snapshot JSON utuh per perubahan yang disimpan. Kunci gabungan `(event_id, rev)` unik. Waktu pembuatan dicatat dalam UTC. |
| `schedule_drafts` | Penugasan dan kunci yang diusulkan untuk acara pada revisi dasar tertentu. Persetujuan mengubah draf menjadi revisi aktif dan menghapus draf dalam satu transaksi. |
| `import_previews` | Usulan pemulihan JSON atau impor roster CSV/XLSX yang sudah divalidasi. Token acak hanya berlaku untuk acara dan revisi dasar yang sesuai, kedaluwarsa dalam 15 menit, dan dihapus setelah digunakan. |

## Isi snapshot

- Identitas acara, lokasi, tanggal, jam operasional, divisi, kategori dan waktu perpindahan antarlokasi.
- Kamus relawan memetakan ID ke keterampilan beserta level, interval ketersediaan, kapasitas, preferensi, status kehadiran dan status cadangan.
- Kamus posisi memetakan ID kursi ke interval, divisi, lokasi, prioritas dan keterampilan wajib. Kebutuhan beberapa petugas menghasilkan beberapa kursi.
- `assignments` dan `locks` masing-masing memetakan ID kursi ke ID relawan. Kursi yang tidak memiliki entri penugasan masih kosong. Setiap kunci wajib cocok dengan penugasan.
- Saat relawan check-out dari penempatan yang masih cocok, `completed` merekam pemilik aktual kursi. Pemilik ini tetap tercantum di papan dan dihitung dalam beban saat menyusun tugas berikutnya. Waktu, lokasi, dan rekaman check-out dilindungi ketika menyimpan revisi. Snapshot V2 yang belum memiliki `completed` memakai pasangan kursi/relawan dari check-out yang masih cocok dengan jadwal versi tersebut.
- `retired_ids` mencatat kode relawan dan posisi yang pernah dihapus dari acara. Ketika kode baru dimasukkan, penyimpanan juga memeriksa revisi lama, termasuk data dari V2 sebelum penanda arsip tersedia. Untuk membuat penugasan atau draf dari arsip, kode yang digunakan harus ada secara terus-menerus sejak revisi sumber.
- `legacy_slots` menyimpan jam hasil pemetaan label slot CSV versi pertama. Pemetaan 60 menit per label dipakai kembali saat mengimpor roster tambahan.
- Catatan kehadiran dan insiden menyimpan ID ketika kejadian berlangsung. No-show dapat dibatasi pada interval satu shift. Pembatalan menyeluruh memengaruhi penugasan yang belum selesai. Shift yang sudah check-in tetap mempunyai bukti hadir, termasuk ketika perlu berganti petugas sebelum check-out. Saat insiden ditutup, `recovered` menyimpan kursi yang terisi, sedangkan `withdrawn` menyimpan kebutuhan yang telah dihapus panitia. Hasil solver dan benchmark terakhir disimpan ketika perhitungan dijalankan.

SQLite memeriksa integritas antar-revisi melalui foreign key. Python memeriksa bentuk snapshot, referensi ke kursi/relawan, dan kendala jadwal sebelum penyimpanan. Snapshot memudahkan audit dan pemulihan di skala satu acara kampus. Biayanya adalah pertumbuhan disk sebanding dengan jumlah revisi dikalikan ukuran snapshot rata-rata. Pengolahan lintas ribuan acara akan lebih sesuai dengan skema operasional terpisah dan penyimpanan perubahan inkremental.

## Transaksi, draf, dan pemulihan

1. Formulir atau pekerjaan solver membawa nomor revisi yang dibaca bersama data.
2. Penulis membuka `BEGIN IMMEDIATE`. Jika revisi saat ini sudah berubah, operasi ditolak dan pengguna diminta memuat ulang.
3. Repository memvalidasi data, menyisipkan snapshot, memperbarui penunjuk revisi aktif dan melakukan commit. Kegagalan di tengah operasi me-rollback kedua perubahan.
4. Versi lama otomatis menjadi arsip. Di halaman **Riwayat jadwal**, pilih dua revisi untuk membandingkan penugasan dan kunci. Memulihkan jadwal mengambil penempatan lama, mempertahankan aturan kehadiran saat ini, dan memeriksa seluruh kunci aktif. Hasil yang valid disimpan sebagai revisi baru. Usulan yang bertentangan ditolak dengan penyebabnya.
5. Draf yang belum disetujui dapat diperiksa dan dihapus. Persetujuan draf yang revisi dasarnya sudah berubah akan ditolak.

`PRAGMA user_version=1` mencatat versi skema. Startup berulang membuka database tanpa menginisialisasi ulang data. Startup memeriksa versi serta kehadiran keempat tabel inti dan kolom wajib. File SQLite lain dengan nomor versi yang sama tetapi struktur yang berbeda ditolak sebelum halaman pertama dibuka.

## Cadangan dan pengembalian

**Satu acara.** Dari **Cadangan data**, unduh berkas JSON yang berisi keadaan aktif. Untuk memulihkan, pilih acara tujuan, unggah berkas, periksa pratinjau lalu konfirmasikan. Pemulihan membuat revisi baru pada acara tujuan. Jika kode penempatan pernah dihapus di acara tujuan, atau nama pada kode yang sama berbeda di backup dan data aktif, pulihkan ke acara kosong agar riwayat identitas tetap terpisah. Berkas JSON tidak berisi draf atau riwayat seluruh revisi. Simpan berkas cadangan di lokasi privat.

**Seluruh database.** Dari akar proyek gunakan SQLite Online Backup API melalui skrip berikut. Nama tujuan harus baru.

```powershell
py scripts/backup_db.py instance/regujaga.sqlite3 salinan-regujaga.sqlite3
```

Untuk mengembalikan semua acara, draf dan versi, tutup aplikasi, pindahkan berkas basis data lama ke lokasi arsip, lalu buat salinan dari cadangan ke lokasi basis data kosong.

```powershell
py scripts/backup_db.py salinan-regujaga.sqlite3 instance/regujaga.sqlite3
```

Skrip memeriksa versi skema, struktur SQLite dan foreign key pada salinan, serta menolak penimpaan berkas. Gunakan path database sesuai konfigurasi peluncur jika berbeda.
