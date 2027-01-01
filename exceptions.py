"""
exceptions.py
Kumpulan Custom Exception Class untuk validasi aturan bisnis Aplikasi Kasir (POS UMKM).
Seluruh exception kustom merupakan turunan dari class Exception.
"""


class KasirError(Exception):
    """Base custom exception untuk seluruh kesalahan bisnis pada aplikasi Kasir."""

    def __init__(self, pesan: str):
        super().__init__(pesan)
        self.pesan = pesan


class ValidasiInputError(KasirError):
    """Dilemparkan ketika input kosong, tidak sesuai format, atau tidak valid."""


class NilaiNegatifError(KasirError):
    """Dilemparkan ketika nilai harga, stok, jumlah, atau diskon bernilai negatif atau nol tidak sah."""


class StokTidakCukupError(KasirError):
    """Dilemparkan ketika jumlah pembelian melebihi stok produk yang tersedia."""


class DataTidakDitemukanError(KasirError):
    """Dilemparkan ketika kode produk atau data transaksi tidak ditemukan."""


class PembayaranKurangError(KasirError):
    """Dilemparkan ketika nominal uang pembayaran kurang dari total belanja."""
