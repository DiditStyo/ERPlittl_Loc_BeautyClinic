# Product Requirements Document (PRD) - MyisengProjejt/BBideal/V5

## 1. Tujuan Aplikasi
Aplikasi desktop berbasis Python dan SQLite untuk menghitung, memantau, dan mengevaluasi progres berat badan ideal (termasuk target berat badan, BMI/proporsi tubuh, serta log berat badan/asupan harian secara lokal).

## 2. Tech Stack & Lingkungan
- Bahasa: Python 3.x (Windows, VS Code + Cline)
- Database: SQLite lokal (file `.db` / `.sqlite` di folder proyek)
- Antarmuka: [Isi sesuai kode yang ada, misal: CLI / Tkinter / CustomTkinter]

## 3. Struktur Modul & File
- [Isi daftar file `.py` yang ada di `MyisengProjejt/BBideal/V5` dan fungsi masing-masing]

## 4. Skema Database SQLite
- Tabel `user_profile` (jika ada): `id`, `tinggi_cm`, `berat_awal_kg`, `berat_target_kg`, `updated_at`
- Tabel `weight_logs` (jika ada): `id`, `tanggal`, `berat_kg`, `kalori_harian`, `catatan`
*(Sesuaikan nama tabel dan kolom dengan kode asli di folder `V5`)*

## 5. Aturan & Batasan (Non-Goals)
- Data tetap tersimpan secara lokal (SQLite); tidak wajib mengirim data ke server eksternal.
- Dilarang mengubah fungsi perhitungan yang sudah berjalan atau menambah library baru tanpa persetujuan user.