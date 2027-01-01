"""
models.py
Definisi entitas OOP untuk Aplikasi Kasir (POS UMKM).

Pilar OOP yang diterapkan:
1. Abstraction  : Abstract Base Class Produk(ABC) dengan @abstractmethod.
2. Inheritance  : ProdukMakanan, ProdukMinuman, dan ProdukSnack mewarisi Produk (super()).
3. Polymorphism : Method overriding hitung_harga_akhir(), get_info_tambahan(), get_label_tipe().
4. Encapsulation: Atribut private (__) disertai @property (getter & setter) dengan validasi.
5. Dunder Method: Implementasi __str__ dan __repr__ pada class model.
"""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import List

from exceptions import (
    NilaiNegatifError,
    StokTidakCukupError,
    ValidasiInputError,
)


def format_rupiah(nominal: float) -> str:
    """Mengubah angka menjadi format mata uang Rupiah, contoh: Rp 15.000."""
    return f"Rp {int(round(nominal)):,}".replace(",", ".")


class Produk(ABC):
    """Abstract Base Class (ABC) sebagai kelas induk seluruh produk kasir."""

    def __init__(
        self,
        kode: str,
        nama: str,
        harga: float,
        stok: int,
        kategori: str = "Umum",
    ):
        self.kode = kode
        self.nama = nama
        self.harga = harga
        self.stok = stok
        self.kategori = kategori

    # --- Encapsulation: Private attributes dengan @property (getter & setter) ---

    @property
    def kode(self) -> str:
        return self.__kode

    @kode.setter
    def kode(self, nilai: str) -> None:
        if not nilai or not str(nilai).strip():
            raise ValidasiInputError("Kode produk tidak boleh kosong.")
        self.__kode = str(nilai).strip().upper()

    @property
    def nama(self) -> str:
        return self.__nama

    @nama.setter
    def nama(self, nilai: str) -> None:
        if not nilai or not str(nilai).strip():
            raise ValidasiInputError("Nama produk tidak boleh kosong.")
        self.__nama = str(nilai).strip()

    @property
    def harga(self) -> float:
        return self.__harga

    @harga.setter
    def harga(self, nilai: float) -> None:
        try:
            angka = float(nilai)
        except (TypeError, ValueError) as exc:
            raise ValidasiInputError("Harga produk harus berupa angka.") from exc
        if angka <= 0:
            raise NilaiNegatifError("Harga produk harus lebih dari Rp 0.")
        self.__harga = angka

    @property
    def stok(self) -> int:
        return self.__stok

    @stok.setter
    def stok(self, nilai: int) -> None:
        try:
            angka = int(nilai)
        except (TypeError, ValueError) as exc:
            raise ValidasiInputError("Stok produk harus berupa bilangan bulat.") from exc
        if angka < 0:
            raise NilaiNegatifError("Stok produk tidak boleh bernilai negatif.")
        self.__stok = angka

    @property
    def kategori(self) -> str:
        return self.__kategori

    @kategori.setter
    def kategori(self, nilai: str) -> None:
        self.__kategori = str(nilai).strip() if nilai and str(nilai).strip() else "Umum"

    # --- Method Abstrak (WAJIB di-override oleh seluruh subclass) ---

    @abstractmethod
    def hitung_harga_akhir(self, qty: int) -> float:
        """Menghitung total harga akhir untuk kuantitas tertentu (polymorphism)."""

    @abstractmethod
    def get_info_tambahan(self) -> str:
        """Mengembalikan ringkasan atribut khusus produk."""

    @abstractmethod
    def get_label_tipe(self) -> str:
        """Mengembalikan label tipe produk (Makanan / Minuman / Snack)."""

    @abstractmethod
    def get_atribut_khusus(self) -> tuple[str, str]:
        """Mengembalikan tuple (atribut_1, atribut_2) untuk penyimpanan database."""

    # --- Method Bisnis Bersama ---

    def validasi_qty(self, qty: int) -> int:
        try:
            jumlah = int(qty)
        except (TypeError, ValueError) as exc:
            raise ValidasiInputError("Jumlah (Qty) harus berupa bilangan bulat.") from exc
        if jumlah <= 0:
            raise NilaiNegatifError("Jumlah (Qty) minimal 1.")
        return jumlah

    def kurangi_stok(self, qty: int) -> None:
        jumlah = self.validasi_qty(qty)
        if jumlah > self.__stok:
            raise StokTidakCukupError(
                f"Stok '{self.__nama}' tidak cukup! Tersedia: {self.__stok}, diminta: {jumlah}."
            )
        self.__stok -= jumlah

    def tambah_stok(self, qty: int) -> None:
        jumlah = self.validasi_qty(qty)
        self.__stok += jumlah

    def hitung_harga_satuan_efektif(self) -> float:
        """Mengembalikan harga efektif untuk 1 unit produk."""
        return self.hitung_harga_akhir(1)

    def to_dict(self) -> dict:
        attr1, attr2 = self.get_atribut_khusus()
        return {
            "kode": self.__kode,
            "nama": self.__nama,
            "tipe": self.get_label_tipe(),
            "harga": self.__harga,
            "stok": self.__stok,
            "kategori": self.__kategori,
            "atribut_1": attr1,
            "atribut_2": attr2,
        }

    # --- Dunder Methods ---

    def __str__(self) -> str:
        return (
            f"[{self.__kode}] {self.__nama} ({self.get_label_tipe()}) - "
            f"{format_rupiah(self.__harga)} | Stok: {self.__stok}"
        )

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}(kode={self.__kode!r}, nama={self.__nama!r}, "
            f"harga={self.__harga!r}, stok={self.__stok!r})"
        )


class ProdukMakanan(Produk):
    """Subclass untuk produk kategori Makanan dengan dukungan diskon (%) dan porsi."""

    PORSI_VALID = ("Reguler", "Jumbo", "Paket")

    def __init__(
        self,
        kode: str,
        nama: str,
        harga: float,
        stok: int,
        diskon_persen: float = 0.0,
        jenis_porsi: str = "Reguler",
        kategori: str = "Makanan",
    ):
        super().__init__(kode, nama, harga, stok, kategori)
        self.diskon_persen = diskon_persen
        self.jenis_porsi = jenis_porsi

    @property
    def diskon_persen(self) -> float:
        return self.__diskon_persen

    @diskon_persen.setter
    def diskon_persen(self, nilai: float) -> None:
        try:
            angka = float(nilai)
        except (TypeError, ValueError) as exc:
            raise ValidasiInputError("Diskon makanan harus berupa angka (0 - 100).") from exc
        if angka < 0 or angka > 100:
            raise NilaiNegatifError("Diskon makanan harus berada di antara 0% sampai 100%.")
        self.__diskon_persen = angka

    @property
    def jenis_porsi(self) -> str:
        return self.__jenis_porsi

    @jenis_porsi.setter
    def jenis_porsi(self, nilai: str) -> None:
        porsi = str(nilai).strip().capitalize() if nilai else "Reguler"
        if porsi not in self.PORSI_VALID:
            porsi = "Reguler"
        self.__jenis_porsi = porsi

    def hitung_harga_akhir(self, qty: int) -> float:
        jumlah = self.validasi_qty(qty)
        harga_satuan = self.harga * (1 - self.__diskon_persen / 100.0)
        return round(harga_satuan * jumlah, 2)

    def get_info_tambahan(self) -> str:
        diskon_txt = f"Diskon {self.__diskon_persen:g}%" if self.__diskon_persen > 0 else "Tanpa diskon"
        return f"Porsi: {self.__jenis_porsi} | {diskon_txt}"

    def get_label_tipe(self) -> str:
        return "Makanan"

    def get_atribut_khusus(self) -> tuple[str, str]:
        return (str(self.__diskon_persen), self.__jenis_porsi)


class ProdukMinuman(Produk):
    """Subclass untuk produk kategori Minuman dengan tambahan harga berdasarkan ukuran."""

    TAMBAHAN_UKURAN = {
        "Small": 0,
        "Medium": 2000,
        "Large": 4000,
    }
    SUHU_VALID = ("Dingin", "Panas", "Normal")

    def __init__(
        self,
        kode: str,
        nama: str,
        harga: float,
        stok: int,
        ukuran: str = "Medium",
        suhu: str = "Dingin",
        kategori: str = "Minuman",
    ):
        super().__init__(kode, nama, harga, stok, kategori)
        self.ukuran = ukuran
        self.suhu = suhu

    @property
    def ukuran(self) -> str:
        return self.__ukuran

    @ukuran.setter
    def ukuran(self, nilai: str) -> None:
        uk = str(nilai).strip().capitalize() if nilai else "Medium"
        if uk not in self.TAMBAHAN_UKURAN:
            uk = "Medium"
        self.__ukuran = uk

    @property
    def suhu(self) -> str:
        return self.__suhu

    @suhu.setter
    def suhu(self, nilai: str) -> None:
        s = str(nilai).strip().capitalize() if nilai else "Dingin"
        if s not in self.SUHU_VALID:
            s = "Dingin"
        self.__suhu = s

    def hitung_harga_akhir(self, qty: int) -> float:
        jumlah = self.validasi_qty(qty)
        tambahan = self.TAMBAHAN_UKURAN.get(self.__ukuran, 0)
        return round((self.harga + tambahan) * jumlah, 2)

    def get_info_tambahan(self) -> str:
        tambahan = self.TAMBAHAN_UKURAN.get(self.__ukuran, 0)
        info_plus = f"+{format_rupiah(tambahan)}" if tambahan > 0 else "Standar"
        return f"Ukuran: {self.__ukuran} ({info_plus}) | {self.__suhu}"

    def get_label_tipe(self) -> str:
        return "Minuman"

    def get_atribut_khusus(self) -> tuple[str, str]:
        return (self.__ukuran, self.__suhu)


class ProdukSnack(Produk):
    """Subclass untuk produk Snack/Cemilan dengan promo grosir otomatis (beli >= 3 diskon)."""

    def __init__(
        self,
        kode: str,
        nama: str,
        harga: float,
        stok: int,
        isi_per_pack: int = 1,
        diskon_grosir: float = 10.0,
        kategori: str = "Snack",
    ):
        super().__init__(kode, nama, harga, stok, kategori)
        self.isi_per_pack = isi_per_pack
        self.diskon_grosir = diskon_grosir

    @property
    def isi_per_pack(self) -> int:
        return self.__isi_per_pack

    @isi_per_pack.setter
    def isi_per_pack(self, nilai: int) -> None:
        try:
            angka = int(nilai)
        except (TypeError, ValueError) as exc:
            raise ValidasiInputError("Isi per pack harus berupa bilangan bulat.") from exc
        if angka <= 0:
            raise NilaiNegatifError("Isi per pack minimal 1.")
        self.__isi_per_pack = angka

    @property
    def diskon_grosir(self) -> float:
        return self.__diskon_grosir

    @diskon_grosir.setter
    def diskon_grosir(self, nilai: float) -> None:
        try:
            angka = float(nilai)
        except (TypeError, ValueError) as exc:
            raise ValidasiInputError("Diskon grosir harus berupa angka (0 - 50).") from exc
        if angka < 0 or angka > 50:
            raise NilaiNegatifError("Diskon grosir harus antara 0% sampai 50%.")
        self.__diskon_grosir = angka

    def hitung_harga_akhir(self, qty: int) -> float:
        jumlah = self.validasi_qty(qty)
        total = self.harga * jumlah
        if jumlah >= 3 and self.__diskon_grosir > 0:
            total *= 1 - (self.__diskon_grosir / 100.0)
        return round(total, 2)

    def get_info_tambahan(self) -> str:
        promo = f"Beli ≥3 diskon {self.__diskon_grosir:g}%" if self.__diskon_grosir > 0 else "Harga normal"
        return f"Isi {self.__isi_per_pack} pcs | {promo}"

    def get_label_tipe(self) -> str:
        return "Snack"

    def get_atribut_khusus(self) -> tuple[str, str]:
        return (str(self.__isi_per_pack), str(self.__diskon_grosir))


def buat_objek_produk(
    kode: str,
    nama: str,
    tipe: str,
    harga: float,
    stok: int,
    atribut_1: str = "",
    atribut_2: str = "",
    kategori: str = "",
) -> Produk:
    """Factory function untuk membangun subclass Produk sesuai tipe."""
    tipe_norm = str(tipe).strip().capitalize()
    kat = kategori or tipe_norm

    if tipe_norm == "Makanan":
        diskon = float(atribut_1) if str(atribut_1).strip() != "" else 0.0
        porsi = atribut_2 if str(atribut_2).strip() != "" else "Reguler"
        return ProdukMakanan(kode, nama, harga, stok, diskon, porsi, kat)
    elif tipe_norm == "Minuman":
        ukuran = atribut_1 if str(atribut_1).strip() != "" else "Medium"
        suhu = atribut_2 if str(atribut_2).strip() != "" else "Dingin"
        return ProdukMinuman(kode, nama, harga, stok, ukuran, suhu, kat)
    elif tipe_norm == "Snack":
        isi = int(float(atribut_1)) if str(atribut_1).strip() != "" else 1
        diskon_grosir = float(atribut_2) if str(atribut_2).strip() != "" else 10.0
        return ProdukSnack(kode, nama, harga, stok, isi, diskon_grosir, kat)
    else:
        raise ValidasiInputError(
            f"Tipe produk '{tipe}' tidak dikenali. Pilih Makanan, Minuman, atau Snack."
        )


class ItemKeranjang:
    """Merepresentasikan satu baris item produk di dalam keranjang belanja."""

    def __init__(self, produk: Produk, qty: int):
        self.__produk = produk
        self.qty = qty

    @property
    def produk(self) -> Produk:
        return self.__produk

    @property
    def qty(self) -> int:
        return self.__qty

    @qty.setter
    def qty(self, nilai: int) -> None:
        jumlah = self.__produk.validasi_qty(nilai)
        if jumlah > self.__produk.stok:
            raise StokTidakCukupError(
                f"Stok '{self.__produk.nama}' hanya tersisa {self.__produk.stok}."
            )
        self.__qty = jumlah

    @property
    def harga_satuan_efektif(self) -> float:
        return self.__produk.hitung_harga_satuan_efektif()

    @property
    def subtotal(self) -> float:
        # Memanggil method polymorphic hitung_harga_akhir sesuai jenis subclass Produk
        return self.__produk.hitung_harga_akhir(self.__qty)

    def __str__(self) -> str:
        return (
            f"{self.__produk.nama} x{self.__qty} = {format_rupiah(self.subtotal)}"
        )

    def __repr__(self) -> str:
        return f"ItemKeranjang(kode={self.__produk.kode!r}, qty={self.__qty!r})"


class Transaksi:
    """Menampung kumpulan ItemKeranjang (list of objects) dalam satu nota transaksi."""

    def __init__(
        self,
        items: List[ItemKeranjang],
        kasir: str = "Kasir Umum",
        metode_bayar: str = "Tunai",
        dibayar: float = 0.0,
        no_nota: str = "",
        tanggal: str = "",
    ):
        if not items:
            raise ValidasiInputError("Keranjang belanja masih kosong.")
        self.__items: List[ItemKeranjang] = list(items)
        self.__kasir = kasir.strip() if kasir and kasir.strip() else "Kasir Umum"
        self.__metode_bayar = metode_bayar.strip() if metode_bayar else "Tunai"
        self.__dibayar = float(dibayar)
        self.__tanggal = tanggal or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.__no_nota = no_nota or f"TRX-{datetime.now().strftime('%Y%m%d%H%M%S')}"

    @property
    def no_nota(self) -> str:
        return self.__no_nota

    @property
    def tanggal(self) -> str:
        return self.__tanggal

    @property
    def kasir(self) -> str:
        return self.__kasir

    @property
    def metode_bayar(self) -> str:
        return self.__metode_bayar

    @property
    def items(self) -> List[ItemKeranjang]:
        return list(self.__items)

    @property
    def total_qty(self) -> int:
        return sum(item.qty for item in self.__items)

    @property
    def total(self) -> float:
        return round(sum(item.subtotal for item in self.__items), 2)

    @property
    def dibayar(self) -> float:
        return self.__dibayar

    @property
    def kembalian(self) -> float:
        return round(self.__dibayar - self.total, 2)

    @property
    def ringkasan_item(self) -> str:
        return ", ".join(f"{it.produk.nama} ({it.qty})" for it in self.__items)

    def buat_struk(self) -> str:
        garis = "=" * 42
        garis_tipis = "-" * 42
        baris = [
            garis,
            "          KASIRKU POS - UMKM          ".center(42),
            "     Solusi Kasir Praktis & Cepat     ".center(42),
            garis,
            f"No. Nota : {self.__no_nota}",
            f"Tanggal  : {self.__tanggal}",
            f"Kasir    : {self.__kasir}",
            f"Metode   : {self.__metode_bayar}",
            garis_tipis,
        ]
        for item in self.__items:
            baris.append(f"{item.produk.nama} [{item.produk.get_label_tipe()}]")
            kiri = f"  {item.qty} x {format_rupiah(item.harga_satuan_efektif)}"
            kanan = format_rupiah(item.subtotal)
            spasi = max(1, 42 - len(kiri) - len(kanan))
            baris.append(f"{kiri}{' ' * spasi}{kanan}")
        baris.extend([
            garis_tipis,
            self._baris_rata("Total Item", f"{self.total_qty} pcs"),
            self._baris_rata("TOTAL", format_rupiah(self.total)),
            self._baris_rata("Dibayar", format_rupiah(self.__dibayar)),
            self._baris_rata("Kembalian", format_rupiah(self.kembalian)),
            garis,
            "  Terima kasih telah berbelanja!  ".center(42),
            garis,
        ])
        return "\n".join(baris)

    @staticmethod
    def _baris_rata(label: str, nilai: str, lebar: int = 42) -> str:
        spasi = max(1, lebar - len(label) - len(nilai))
        return f"{label}{' ' * spasi}{nilai}"

    def __str__(self) -> str:
        return (
            f"Transaksi {self.__no_nota} | {self.__tanggal} | "
            f"{len(self.__items)} jenis item | Total: {format_rupiah(self.total)}"
        )

    def __repr__(self) -> str:
        return (
            f"Transaksi(no_nota={self.__no_nota!r}, total={self.total!r}, "
            f"metode={self.__metode_bayar!r})"
        )
