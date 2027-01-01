"""
database.py
Pengelola koneksi database SQLite dan operasi CRUD lengkap untuk Aplikasi Kasir (POS UMKM).
Data disimpan secara persisten di file 'kasir_pos.db' pada folder aplikasi.
"""

import os
import sqlite3
import sys
from datetime import datetime
from typing import Dict, List

from exceptions import (
    DataTidakDitemukanError,
    StokTidakCukupError,
    ValidasiInputError,
)
from models import Produk, Transaksi, buat_objek_produk


class DatabaseManager:
    """Class pengelola SQLite untuk entitas Produk dan Transaksi."""

    def __init__(self, db_name: str = "kasir_pos.db"):
        if getattr(sys, "frozen", False):
            # Saat dijalankan sebagai file .exe (PyInstaller), simpan DB di sebelah .exe agar persisten
            base_dir = os.path.dirname(sys.executable)
        else:
            base_dir = os.path.dirname(os.path.abspath(__file__))
        self.db_path = db_name if os.path.isabs(db_name) else os.path.join(base_dir, db_name)
        self._inisialisasi_tabel()
        self.seed_data_awal()

    def _get_koneksi(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def _inisialisasi_tabel(self) -> None:
        conn = self._get_koneksi()
        try:
            with conn:
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS produk (
                        kode TEXT PRIMARY KEY,
                        nama TEXT NOT NULL,
                        tipe TEXT NOT NULL,
                        harga REAL NOT NULL CHECK(harga > 0),
                        stok INTEGER NOT NULL CHECK(stok >= 0),
                        kategori TEXT NOT NULL DEFAULT 'Umum',
                        atribut_1 TEXT DEFAULT '',
                        atribut_2 TEXT DEFAULT '',
                        updated_at TEXT NOT NULL
                    )
                    """
                )
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS transaksi (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        no_nota TEXT UNIQUE NOT NULL,
                        tanggal TEXT NOT NULL,
                        kasir TEXT NOT NULL,
                        metode_bayar TEXT NOT NULL,
                        total REAL NOT NULL,
                        dibayar REAL NOT NULL,
                        kembalian REAL NOT NULL,
                        ringkasan_item TEXT NOT NULL
                    )
                    """
                )
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS detail_transaksi (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        transaksi_id INTEGER NOT NULL,
                        kode_produk TEXT NOT NULL,
                        nama_produk TEXT NOT NULL,
                        tipe TEXT NOT NULL,
                        qty INTEGER NOT NULL,
                        harga_satuan REAL NOT NULL,
                        subtotal REAL NOT NULL,
                        FOREIGN KEY (transaksi_id) REFERENCES transaksi(id) ON DELETE CASCADE
                    )
                    """
                )
        finally:
            conn.close()

    def seed_data_awal(self) -> None:
        """Mengisi data contoh otomatis saat database masih kosong agar langsung siap pakai."""
        conn = self._get_koneksi()
        try:
            total = conn.execute("SELECT COUNT(*) FROM produk").fetchone()[0]
            if total > 0:
                return
            data_awal = [
                ("MKN01", "Nasi Goreng Spesial", "Makanan", 22000, 30, "0", "Reguler", "Makanan"),
                ("MKN02", "Mie Ayam Bakso", "Makanan", 18000, 25, "10", "Jumbo", "Makanan"),
                ("MKN03", "Ayam Geprek Sambal", "Makanan", 20000, 20, "0", "Paket", "Makanan"),
                ("MKN04", "Nasi Campur Ayam", "Makanan", 25000, 15, "5", "Reguler", "Makanan"),
                ("MNM01", "Es Teh Manis", "Minuman", 5000, 50, "Medium", "Dingin", "Minuman"),
                ("MNM02", "Es Kopi Susu Gula Aren", "Minuman", 15000, 40, "Large", "Dingin", "Minuman"),
                ("MNM03", "Jeruk Hangat", "Minuman", 8000, 35, "Small", "Panas", "Minuman"),
                ("MNM04", "Matcha Latte", "Minuman", 18000, 25, "Medium", "Dingin", "Minuman"),
                ("SNK01", "Kentang Goreng Crispy", "Snack", 12000, 30, "1", "10", "Snack"),
                ("SNK02", "Risoles Mayo (Pack)", "Snack", 15000, 24, "3", "10", "Snack"),
                ("SNK03", "Pisang Coklat Keju", "Snack", 13000, 20, "4", "15", "Snack"),
                ("SNK04", "Keripik Singkong Balado", "Snack", 10000, 40, "1", "10", "Snack"),
            ]
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            with conn:
                conn.executemany(
                    """
                    INSERT INTO produk (kode, nama, tipe, harga, stok, atribut_1, atribut_2, kategori, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    [(*row, now) for row in data_awal],
                )
        finally:
            conn.close()

    # --- Helper Konversi Baris SQL -> Object Subclass Produk ---

    @staticmethod
    def _row_ke_produk(row: sqlite3.Row) -> Produk:
        return buat_objek_produk(
            kode=row["kode"],
            nama=row["nama"],
            tipe=row["tipe"],
            harga=row["harga"],
            stok=row["stok"],
            atribut_1=row["atribut_1"],
            atribut_2=row["atribut_2"],
            kategori=row["kategori"],
        )

    # --- CRUD Produk ---

    def tambah_produk(self, produk: Produk) -> None:
        """Create: Menambahkan objek Produk baru ke database."""
        data = produk.to_dict()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        conn = self._get_koneksi()
        try:
            with conn:
                conn.execute(
                    """
                    INSERT INTO produk (kode, nama, tipe, harga, stok, kategori, atribut_1, atribut_2, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        data["kode"],
                        data["nama"],
                        data["tipe"],
                        data["harga"],
                        data["stok"],
                        data["kategori"],
                        data["atribut_1"],
                        data["atribut_2"],
                        now,
                    ),
                )
        except sqlite3.IntegrityError as exc:
            raise ValidasiInputError(
                f"Kode produk '{data['kode']}' sudah terdaftar. Gunakan kode lain."
            ) from exc
        finally:
            conn.close()

    def ambil_semua_produk(self, kata_kunci: str = "", filter_tipe: str = "") -> List[Produk]:
        """Read: Memuat data produk dari database menjadi List of Objects."""
        query = "SELECT * FROM produk WHERE 1=1"
        params: list = []

        if kata_kunci and kata_kunci.strip():
            pola = f"%{kata_kunci.strip()}%"
            query += " AND (kode LIKE ? OR nama LIKE ? OR kategori LIKE ?)"
            params.extend([pola, pola, pola])

        if filter_tipe and filter_tipe.strip() and filter_tipe != "Semua":
            query += " AND tipe = ?"
            params.append(filter_tipe.strip())

        query += " ORDER BY tipe ASC, kode ASC"

        conn = self._get_koneksi()
        try:
            rows = conn.execute(query, params).fetchall()
            daftar_produk: List[Produk] = [self._row_ke_produk(row) for row in rows]
            return daftar_produk
        finally:
            conn.close()

    def ambil_dict_produk(self) -> Dict[str, Produk]:
        """Read: Memuat seluruh produk ke dalam Dictionary of Objects (key = kode)."""
        return {p.kode: p for p in self.ambil_semua_produk()}

    def ambil_produk_by_kode(self, kode: str) -> Produk:
        """Read: Mengambil satu objek Produk berdasarkan kode."""
        conn = self._get_koneksi()
        try:
            row = conn.execute(
                "SELECT * FROM produk WHERE kode = ?", (str(kode).strip().upper(),)
            ).fetchone()
            if row is None:
                raise DataTidakDitemukanError(f"Produk dengan kode '{kode}' tidak ditemukan.")
            return self._row_ke_produk(row)
        finally:
            conn.close()

    def ubah_produk(self, produk: Produk) -> None:
        """Update: Memperbarui data produk di database."""
        data = produk.to_dict()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        conn = self._get_koneksi()
        try:
            with conn:
                cursor = conn.execute(
                    """
                    UPDATE produk
                    SET nama = ?, tipe = ?, harga = ?, stok = ?, kategori = ?,
                        atribut_1 = ?, atribut_2 = ?, updated_at = ?
                    WHERE kode = ?
                    """,
                    (
                        data["nama"],
                        data["tipe"],
                        data["harga"],
                        data["stok"],
                        data["kategori"],
                        data["atribut_1"],
                        data["atribut_2"],
                        now,
                        data["kode"],
                    ),
                )
                if cursor.rowcount == 0:
                    raise DataTidakDitemukanError(
                        f"Produk dengan kode '{data['kode']}' tidak ditemukan."
                    )
        finally:
            conn.close()

    def hapus_produk(self, kode: str) -> None:
        """Delete: Menghapus produk dari database berdasarkan kode."""
        kode_clean = str(kode).strip().upper()
        if not kode_clean:
            raise ValidasiInputError("Pilih produk yang ingin dihapus terlebih dahulu.")
        conn = self._get_koneksi()
        try:
            with conn:
                cursor = conn.execute("DELETE FROM produk WHERE kode = ?", (kode_clean,))
                if cursor.rowcount == 0:
                    raise DataTidakDitemukanError(
                        f"Produk dengan kode '{kode_clean}' tidak ditemukan."
                    )
        finally:
            conn.close()

    # --- Transaksi & Riwayat ---

    def simpan_transaksi(self, transaksi: Transaksi) -> int:
        """Menyimpan transaksi, detail item, dan memotong stok secara atomik."""
        conn = self._get_koneksi()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            with conn:
                # Verifikasi ulang stok di database sebelum memotong
                for item in transaksi.items:
                    row = conn.execute(
                        "SELECT stok, nama FROM produk WHERE kode = ?",
                        (item.produk.kode,),
                    ).fetchone()
                    if row is None:
                        raise DataTidakDitemukanError(
                            f"Produk '{item.produk.kode}' sudah tidak ada di database."
                        )
                    if row["stok"] < item.qty:
                        raise StokTidakCukupError(
                            f"Stok '{row['nama']}' tidak mencukupi (sisa {row['stok']})."
                        )

                cursor = conn.execute(
                    """
                    INSERT INTO transaksi (
                        no_nota, tanggal, kasir, metode_bayar,
                        total, dibayar, kembalian, ringkasan_item
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        transaksi.no_nota,
                        transaksi.tanggal,
                        transaksi.kasir,
                        transaksi.metode_bayar,
                        transaksi.total,
                        transaksi.dibayar,
                        transaksi.kembalian,
                        transaksi.ringkasan_item,
                    ),
                )
                transaksi_id = cursor.lastrowid

                for item in transaksi.items:
                    conn.execute(
                        """
                        INSERT INTO detail_transaksi (
                            transaksi_id, kode_produk, nama_produk, tipe,
                            qty, harga_satuan, subtotal
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            transaksi_id,
                            item.produk.kode,
                            item.produk.nama,
                            item.produk.get_label_tipe(),
                            item.qty,
                            item.harga_satuan_efektif,
                            item.subtotal,
                        ),
                    )
                    conn.execute(
                        "UPDATE produk SET stok = stok - ?, updated_at = ? WHERE kode = ?",
                        (item.qty, now, item.produk.kode),
                    )
                return transaksi_id
        finally:
            conn.close()

    def ambil_riwayat_transaksi(self, limit: int = 150) -> List[dict]:
        """Mengambil daftar riwayat transaksi terbaru."""
        conn = self._get_koneksi()
        try:
            rows = conn.execute(
                "SELECT * FROM transaksi ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()

    def ambil_detail_transaksi(self, transaksi_id: int) -> List[dict]:
        """Mengambil rincian item untuk satu transaksi tertentu."""
        conn = self._get_koneksi()
        try:
            rows = conn.execute(
                "SELECT * FROM detail_transaksi WHERE transaksi_id = ? ORDER BY id ASC",
                (transaksi_id,),
            ).fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()

    def hitung_statistik_hari_ini(self) -> dict:
        """Menghitung ringkasan KPI jumlah produk, transaksi hari ini, dan total omzet."""
        tgl_hari_ini = datetime.now().strftime("%Y-%m-%d") + "%"
        conn = self._get_koneksi()
        try:
            jml_produk = conn.execute("SELECT COUNT(*) FROM produk").fetchone()[0]
            row_all = conn.execute(
                "SELECT COUNT(*) AS cnt, COALESCE(SUM(total), 0) AS omzet FROM transaksi"
            ).fetchone()
            row_today = conn.execute(
                "SELECT COUNT(*) AS cnt, COALESCE(SUM(total), 0) AS omzet FROM transaksi WHERE tanggal LIKE ?",
                (tgl_hari_ini,),
            ).fetchone()
            return {
                "total_produk": int(jml_produk),
                "total_transaksi": int(row_all["cnt"]),
                "total_omzet": float(row_all["omzet"]),
                "transaksi_hari_ini": int(row_today["cnt"]),
                "omzet_hari_ini": float(row_today["omzet"]),
            }
        finally:
            conn.close()
