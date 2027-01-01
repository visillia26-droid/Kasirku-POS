<div align="center">

![Python](https://img.shields.io/badge/PYTHON-3.9+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Tkinter](https://img.shields.io/badge/GUI-TKINTER-1E7E34?style=for-the-badge)
![SQLite](https://img.shields.io/badge/DATABASE-SQLITE-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![License](https://img.shields.io/badge/LICENSE-MIT-6B7280?style=for-the-badge)

# 🛒 Kasirku POS

**Sistem Kasir dan Katalog UMKM**: aplikasi desktop, satu alur transaksi & CRUD lengkap, tanpa login.

[📦 Unduh](#-unduh) • [✨ Fitur](#-fitur) • [🧱 Struktur OOP](#-struktur-oop) • [🚀 Instalasi](#-instalasi) • [🎥 Video Demo](#-video-demo)

---

## 📦 Unduh

[![Download untuk Windows](https://img.shields.io/badge/DOWNLOAD%20UNTUK%20WINDOWS-KASIRKUPOS.EXE-1E7E34?style=for-the-badge)](https://github.com/USERNAME/REPO/releases/latest/download/KasirkuPOS.exe)
[![Download Source Code](https://img.shields.io/badge/DOWNLOAD%20SOURCE%20CODE-ZIP-2E7D32?style=for-the-badge&logo=github)](https://github.com/USERNAME/REPO/archive/refs/heads/main.zip)

</div>

File `.exe` bisa langsung dijalankan tanpa memasang Python. Jika muncul peringatan Windows, baca [SmartScreen dan Antivirus](#smartscreen-dan-antivirus).

> **Catatan:** Ganti `USERNAME/REPO` pada tautan tombol di atas dengan username GitHub dan nama repositori Anda setelah mengunggah ke GitHub.

Nama **"Kasirku POS"** dipilih untuk mencerminkan aplikasi *Point of Sale* sederhana yang dapat langsung digunakan oleh siapa pun pelaku UMKM untuk mengelola katalog produk, menghitung harga secara otomatis, dan mencatat transaksi.

Proyek UAS **Pemrograman Berorientasi Objek**, Teknik Informatika, **Sekolah Tinggi Teknologi Bontang**. Dosen: **Ir. Abadi Nugroho, S.Kom., M.Kom.**

---

## ✨ Fitur

- Tambah, tampil, ubah, dan hapus data produk (tersimpan permanen di **SQLite** `kasir_pos.db`).
- **Perhitungan harga otomatis berbasis Polymorphism** sesuai jenis produk:
  - **Makanan** (`ProdukMakanan`): potongan diskon persentase (%) & pilihan porsi (`Reguler`, `Jumbo`, `Paket`).
  - **Minuman** (`ProdukMinuman`): tambahan biaya berdasarkan ukuran gelas (`Small` +Rp 0, `Medium` +Rp 2.000, `Large` +Rp 4.000) & suhu.
  - **Snack** (`ProdukSnack`): diskon grosir otomatis jika pembelian ≥ 3 unit.
- Keranjang belanja interaktif (tambah via klik 2x atau tombol, ubah qty, hapus item, kosongkan).
- Perhitungan **Grand Total** & **Kembalian** secara *real-time* beserta tombol nominal cepat (`Uang Pas`, `Rp 20.000`, `Rp 50.000`, `Rp 100.000`).
- **Struk pembayaran** rapi yang dapat disimpan ke file `.txt`.
- **Riwayat transaksi** lengkap beserta kartu ringkasan KPI (Total Produk, Transaksi Hari Ini, Omzet Hari Ini, Total Omzet).
- **Validasi bisnis & Custom Exception** dengan blok `try-except-else-finally` sehingga aplikasi tidak pernah *crash* saat input salah.
- **Tanpa login** dan otomatis mengisi 12 data contoh produk saat pertama kali dijalankan.

---

## 🧱 Struktur OOP

Proyek disusun secara modular ke dalam 4 file utama Python (sesuai spesifikasi UAS PBO):

| File | Peran & Konsep OOP |
| :--- | :--- |
| `exceptions.py` | **Custom Exception** turunan `Exception`: `KasirError`, `ValidasiInputError`, `NilaiNegatifError`, `StokTidakCukupError`, `DataTidakDitemukanError`, `PembayaranKurangError`. |
| `models.py` | **Abstraction** (`Produk(ABC)` + `@abstractmethod`), **Encapsulation** (atribut private `__` + `@property` getter/setter), **Inheritance** (`super()`) & **Polymorphism** (Method Overriding pada `ProdukMakanan`, `ProdukMinuman`, `ProdukSnack`), **Dunder Method** (`__str__`, `__repr__`), serta `ItemKeranjang` dan `Transaksi`. |
| `database.py` | **SQLite Database Manager** (`kasir_pos.db`), CRUD lengkap produk, penyimpanan transaksi atomik (potong stok otomatis), dan memuat data ke `list[Produk]` serta `dict[str, Produk]`. |
| `main.py` | **GUI Tkinter berbasis Class** (`class AplikasiKasir(tk.Tk):`) menggunakan `Frame`, `Label`, `Entry`, `Button`, `ttk.Combobox`, `ttk.Notebook`, `ttk.Treeview`, serta penanganan `try-except-else-finally`. |

---

## 🚀 Instalasi

### Cara 1 — Langsung Pakai File `.exe` (Tanpa Python)
1. Unduh **`KasirkuPOS.exe`** melalui tombol pada bagian [Unduh](#-unduh).
2. Letakkan di satu folder khusus (misalnya `Documents\KasirkuPOS`).
3. Klik ganda **`KasirkuPOS.exe`**. File database `kasir_pos.db` akan dibuat otomatis di sebelah file `.exe`.

### Cara 2 — Jalankan dari Source Code (Python 3)
Tidak memerlukan instalasi *library* eksternal (hanya memakai pustaka standar Python: `tkinter`, `sqlite3`, `abc`, `datetime`).

```bash
git clone https://github.com/USERNAME/REPO.git
cd REPO
python main.py
```

Atau di Windows, cukup klik ganda **`Jalankan_Aplikasi.bat`**.

### Cara 3 — Build Ulang `.exe` dengan PyInstaller
```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "KasirkuPOS" main.py
```
Hasil file `.exe` akan berada di folder `dist/KasirkuPOS.exe`.

---

## 🎥 Video Demo

> **Tautan YouTube:** *(Tempel tautan video demo YouTube Unlisted/Public di sini)*

### Daftar Timestamp Wajib
| Timestamp | Segmen Pembahasan |
| :--- | :--- |
| `00:00` | Perkenalan (Nama, NIM, studi kasus) dan Struktur Folder Modular (`models`, `exceptions`, `database`, `main`) |
| `00:45` | Bedah Class, Inheritance, Abstraction, Encapsulation (getter/setter), dan Dunder Method |
| `10:00` | Bedah Collections (`list`/`dict of objects`) dan Custom Exception (`try-except-else-finally`) |
| `15:00` | Bedah GUI Tkinter dan Database (alur CRUD dari class GUI ke `DatabaseManager`) |
| `20:15` | Demo Aplikasi dan Uji Error (*Live Run*: Tambah, Ubah, Hapus, serta pemicu Custom Exception) |

---

## SmartScreen dan Antivirus

File `.exe` yang dibuat dengan PyInstaller tidak memiliki *code-signing certificate* berbayar, sehingga Windows SmartScreen terkadang menampilkan peringatan **"Windows protected your PC"**:
1. Klik **More info** (Info selengkapnya).
2. Klik **Run anyway** (Tetap jalankan).

File `.exe` ini dibangun langsung dari *source code* terbuka di repositori ini.

---

## 📄 Lisensi

Proyek ini dirilis di bawah [MIT License](LICENSE).
