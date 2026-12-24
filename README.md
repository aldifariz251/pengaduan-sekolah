# Sistem Pengaduan & Aspirasi

Aplikasi web pelaporan dan pengaduan berbasis **Django 5.2** dengan dukungan **3 peran (RBAC)**, antarmuka responsif berbasis **Tailwind CSS**, serta pengaturan identitas sistem dinamis (*white-labeling*) sehingga dapat disesuaikan untuk sekolah, kampus, atau instansi lain tanpa mengubah kode template.

## Fitur Utama

* **Manajemen 3 Peran (`user`, `admin`, `superadmin`)**
  * **`user` (Pelapor):** Registrasi, login, membuat aduan baru (dengan unggahan foto), memantau status & tanggapan, serta mengedit atau membatalkan aduan selama status masih `Sent`.
  * **`admin` (Guru / Petugas):** Mengelola seluruh aduan masuk lewat halaman `/manage/reports/`, menyaring berdasarkan kategori/status/kata kunci, memberi tanggapan, dan memperbarui status (`Sent`, `Progress`, `Done`, `Dennied`).
  * **`superadmin`:** Akses penuh ke seluruh sistem termasuk halaman **Pengaturan Aplikasi** (`/manage/settings/`) dan panel **Django Admin** (`/admin/`).
* **Identitas Aplikasi Dinamis (`SiteSetting`)**
  * Nama aplikasi, *tagline*, nama instansi, logo, dan teks *footer* disimpan di database (model singleton `SiteSetting`) dan otomatis diterapkan ke seluruh template melalui *context processor*.
* **Sinkronisasi Otomatis Peran & Flag Django**
  * `Profile.role` diselaraskan otomatis dengan `is_staff` dan `is_superuser` melalui *Django signals* (`app/signals.py`).
* **Keamanan & Validasi**
  * Validasi kekuatan kata sandi saat registrasi menggunakan `validate_password()`.
  * Validasi tipe dan ukuran file gambar (maksimal 5 MB).
  * Penanganan *hash* kata sandi otomatis pada `CustomUserAdmin` saat pembuatan/pengeditan akun dari Django Admin.
  * Isolasi konfigurasi sensitif (`DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`) melalui variabel lingkungan (`.env`).
* **Panel Admin Kustom**
  * Menggunakan `django-jazzmin`, `django-import-export`, dan `django-cleanup`, serta *custom logout* yang langsung mengarahkan kembali ke halaman login utama.

## Tech-Stack

* **Backend:** Python, Django 5.2
* **Frontend:** HTML, Tailwind CSS (CDN), Font Awesome, SweetAlert2
* **Database:** SQLite (default pengembangan)
* **Paket Tambahan:** `django-jazzmin`, `django-import-export`, `django-cleanup`, `Pillow`

## Struktur Proyek

```text
├── app/                    # Aplikasi utama (models, views, admin, signals, decorators, tests)
├── core/                   # Konfigurasi proyek Django (settings.py, urls.py, wsgi.py)
├── static/                 # Aset statis (CSS, JS, gambar default)
├── templates/              # Template HTML (layout, components, pages)
├── manage.py
├── requirements.txt
└── .gitignore