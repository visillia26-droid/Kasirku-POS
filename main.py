"""
main.py
Antarmuka GUI Desktop Aplikasi Kasir (POS UMKM) berbasis Python Tkinter & OOP.
Tema visual terinspirasi dari referensi desain merah maroon/crimson & putih bersih.

Dapat diakses langsung oleh siapa pun tanpa login (Single Core-Flow Kasir & CRUD Produk).
"""

import tkinter as tk
from datetime import datetime
from tkinter import filedialog, messagebox, ttk
from typing import Dict, List

from database import DatabaseManager
from exceptions import (
    KasirError,
    NilaiNegatifError,
    PembayaranKurangError,
    StokTidakCukupError,
    ValidasiInputError,
)
from models import (
    ItemKeranjang,
    Produk,
    ProdukMakanan,
    ProdukMinuman,
    ProdukSnack,
    Transaksi,
    buat_objek_produk,
    format_rupiah,
)


class Warna:
    """Palet warna aplikasi (terinspirasi dari referensi desain Stitch POS)."""

    PRIMARY = "#8B1A1A"        # Merah Maroon / Crimson utama
    PRIMARY_DARK = "#661212"   # Hover / aksen gelap
    PRIMARY_LIGHT = "#FBEAEA"  # Blush tint lembut
    ACCENT = "#B91C1C"         # Aksen merah terang untuk tombol aksi
    BG = "#F6F3F1"             # Latar belakang netral hangat
    CARD = "#FFFFFF"           # Latar kartu putih bersih
    BORDER = "#E5DDD9"         # Garis batas halus
    TEXT = "#222222"           # Teks utama gelap
    MUTED = "#6B625E"          # Teks sekunder
    SUCCESS = "#1E7E34"        # Hijau sukses / bayar
    SUCCESS_DARK = "#165E27"
    WARNING = "#B45309"        # Oranye peringatan
    DANGER = "#C82333"         # Merah hapus
    HEADER_TEXT = "#FFFFFF"
    ROW_ALT = "#FAF7F6"


class AplikasiKasir(tk.Tk):
    """Class utama GUI Tkinter untuk Aplikasi Kasir UMKM (Kasirku POS)."""

    def __init__(self):
        super().__init__()
        self.title("Kasirku POS — Sistem Kasir UMKM")
        self.geometry("1220x740")
        self.minsize(1040, 650)
        self.configure(bg=Warna.BG)

        # Database manager & Collections of Objects di memori
        self.db = DatabaseManager()
        self.daftar_produk: List[Produk] = []
        self.dict_produk: Dict[str, Produk] = {}
        self.keranjang: Dict[str, ItemKeranjang] = {}

        # State filter & UI
        self.filter_kasir_var = tk.StringVar(value="Semua")
        self.cari_kasir_var = tk.StringVar()
        self.qty_kasir_var = tk.StringVar(value="1")

        self.nama_kasir_var = tk.StringVar(value="Kasir Umum")
        self.metode_bayar_var = tk.StringVar(value="Tunai")
        self.uang_bayar_var = tk.StringVar(value="")
        self.grand_total_nilai: float = 0.0

        # State Form CRUD Produk
        self.crud_kode_var = tk.StringVar()
        self.crud_nama_var = tk.StringVar()
        self.crud_tipe_var = tk.StringVar(value="Makanan")
        self.crud_harga_var = tk.StringVar()
        self.crud_stok_var = tk.StringVar()
        self.crud_attr1_var = tk.StringVar()
        self.crud_attr2_var = tk.StringVar()
        self.crud_cari_var = tk.StringVar()
        self.crud_filter_var = tk.StringVar(value="Semua")

        # Status bar
        self.status_var = tk.StringVar(value="Siap digunakan — Pilih produk untuk memulai transaksi.")

        # Bangun style & antarmuka
        self._konfigurasi_style()
        self._bangun_header()
        self._bangun_notebook()
        self._bangun_status_bar()

        # Muat data awal ke memori dan tabel
        self.muat_ulang_semua_data()
        self._perbarui_jam()

    # ------------------------------------------------------------------
    # STYLING
    # ------------------------------------------------------------------

    def _konfigurasi_style(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")

        # Notebook (Tab)
        style.configure(
            "Kasir.TNotebook",
            background=Warna.BG,
            borderwidth=0,
            tabmargins=[8, 6, 8, 0],
        )
        style.configure(
            "Kasir.TNotebook.Tab",
            background="#E9E2DE",
            foreground=Warna.TEXT,
            font=("Segoe UI", 10, "bold"),
            padding=[18, 9],
            borderwidth=0,
        )
        style.map(
            "Kasir.TNotebook.Tab",
            background=[("selected", Warna.PRIMARY), ("active", "#DACFC9")],
            foreground=[("selected", Warna.HEADER_TEXT)],
        )

        # Treeview
        style.configure(
            "Kasir.Treeview",
            background=Warna.CARD,
            foreground=Warna.TEXT,
            fieldbackground=Warna.CARD,
            rowheight=29,
            font=("Segoe UI", 9),
            borderwidth=0,
        )
        style.configure(
            "Kasir.Treeview.Heading",
            background=Warna.PRIMARY,
            foreground=Warna.HEADER_TEXT,
            font=("Segoe UI", 9, "bold"),
            padding=[6, 7],
            relief="flat",
        )
        style.map(
            "Kasir.Treeview.Heading",
            background=[("active", Warna.PRIMARY_DARK)],
        )
        style.map(
            "Kasir.Treeview",
            background=[("selected", Warna.PRIMARY_LIGHT)],
            foreground=[("selected", Warna.PRIMARY_DARK)],
        )

        # Combobox
        style.configure("TCombobox", padding=4, font=("Segoe UI", 9))

    # ------------------------------------------------------------------
    # HEADER & STATUS BAR
    # ------------------------------------------------------------------

    def _bangun_header(self) -> None:
        header = tk.Frame(self, bg=Warna.PRIMARY, height=68)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)

        kiri = tk.Frame(header, bg=Warna.PRIMARY)
        kiri.pack(side="left", padx=20, pady=10)

        lbl_logo = tk.Label(
            kiri,
            text="🛒  KASIRKU POS",
            font=("Segoe UI", 16, "bold"),
            bg=Warna.PRIMARY,
            fg=Warna.HEADER_TEXT,
        )
        lbl_logo.pack(anchor="w")

        lbl_sub = tk.Label(
            kiri,
            text="Sistem Kasir & Kelola Stok UMKM  •  Akses Terbuka & Database Lokal SQLite",
            font=("Segoe UI", 9),
            bg=Warna.PRIMARY,
            fg="#F5D5D5",
        )
        lbl_sub.pack(anchor="w")

        kanan = tk.Frame(header, bg=Warna.PRIMARY)
        kanan.pack(side="right", padx=20, pady=10)

        self.lbl_stat_header = tk.Label(
            kanan,
            text="Produk: 0  |  Transaksi Hari Ini: 0",
            font=("Segoe UI", 9, "bold"),
            bg=Warna.PRIMARY_DARK,
            fg=Warna.HEADER_TEXT,
            padx=12,
            pady=4,
        )
        self.lbl_stat_header.pack(anchor="e")

        self.lbl_jam = tk.Label(
            kanan,
            text="",
            font=("Segoe UI", 9),
            bg=Warna.PRIMARY,
            fg="#F5D5D5",
        )
        self.lbl_jam.pack(anchor="e", pady=(3, 0))

    def _bangun_status_bar(self) -> None:
        bar = tk.Frame(self, bg="#EAE4E0", height=28)
        bar.pack(fill="x", side="bottom")
        bar.pack_propagate(False)

        self.lbl_status = tk.Label(
            bar,
            textvariable=self.status_var,
            font=("Segoe UI", 9),
            bg="#EAE4E0",
            fg=Warna.TEXT,
            anchor="w",
            padx=14,
        )
        self.lbl_status.pack(side="left", fill="x", expand=True)

        tk.Label(
            bar,
            text="Database: kasir_pos.db (SQLite)",
            font=("Segoe UI", 8),
            bg="#EAE4E0",
            fg=Warna.MUTED,
            padx=14,
        ).pack(side="right")

    def _set_status(self, pesan: str, warna: str = Warna.TEXT) -> None:
        self.status_var.set(pesan)
        self.lbl_status.configure(fg=warna)

    def _perbarui_jam(self) -> None:
        sekarang = datetime.now().strftime("%d/%m/%Y  •  %H:%M:%S")
        self.lbl_jam.configure(text=sekarang)
        self.after(1000, self._perbarui_jam)

    # ------------------------------------------------------------------
    # NOTEBOOK (3 TAB UTAMA)
    # ------------------------------------------------------------------

    def _bangun_notebook(self) -> None:
        self.notebook = ttk.Notebook(self, style="Kasir.TNotebook")
        self.notebook.pack(fill="both", expand=True, padx=10, pady=(4, 8))

        self.tab_kasir = tk.Frame(self.notebook, bg=Warna.BG)
        self.tab_produk = tk.Frame(self.notebook, bg=Warna.BG)
        self.tab_riwayat = tk.Frame(self.notebook, bg=Warna.BG)

        self.notebook.add(self.tab_kasir, text="  💳  Kasir / Transaksi  ")
        self.notebook.add(self.tab_produk, text="  📦  Kelola Produk (CRUD)  ")
        self.notebook.add(self.tab_riwayat, text="  📜  Riwayat Transaksi  ")

        self._bangun_tab_kasir()
        self._bangun_tab_produk()
        self._bangun_tab_riwayat()

    # ------------------------------------------------------------------
    # TAB 1: KASIR / TRANSAKSI
    # ------------------------------------------------------------------

    def _bangun_tab_kasir(self) -> None:
        container = tk.Frame(self.tab_kasir, bg=Warna.BG)
        container.pack(fill="both", expand=True, padx=8, pady=8)
        container.columnconfigure(0, weight=13)
        container.columnconfigure(1, weight=10)
        container.rowconfigure(0, weight=1)

        # === PANEL KIRI: KATALOG PRODUK ===
        kiri = tk.Frame(container, bg=Warna.CARD, highlightbackground=Warna.BORDER, highlightthickness=1)
        kiri.grid(row=0, column=0, sticky="nsew", padx=(0, 6))

        hdr_kiri = tk.Frame(kiri, bg=Warna.CARD)
        hdr_kiri.pack(fill="x", padx=14, pady=(12, 6))

        tk.Label(
            hdr_kiri,
            text="Katalog Produk",
            font=("Segoe UI", 12, "bold"),
            bg=Warna.CARD,
            fg=Warna.PRIMARY,
        ).pack(side="left")

        tk.Label(
            hdr_kiri,
            text="Klik 2x produk atau gunakan tombol Tambah",
            font=("Segoe UI", 8),
            bg=Warna.CARD,
            fg=Warna.MUTED,
        ).pack(side="right")

        # Bar Pencarian & Filter
        bar_cari = tk.Frame(kiri, bg=Warna.CARD)
        bar_cari.pack(fill="x", padx=14, pady=(0, 8))

        tk.Label(
            bar_cari, text="Cari:", font=("Segoe UI", 9, "bold"), bg=Warna.CARD, fg=Warna.TEXT
        ).pack(side="left")

        entry_cari = tk.Entry(
            bar_cari,
            textvariable=self.cari_kasir_var,
            font=("Segoe UI", 9),
            relief="solid",
            bd=1,
        )
        entry_cari.pack(side="left", fill="x", expand=True, padx=(6, 8), ipady=3)
        entry_cari.bind("<KeyRelease>", lambda _e: self._tampilkan_katalog_kasir())

        self.tombol_filter_kasir: Dict[str, tk.Button] = {}
        for kat in ("Semua", "Makanan", "Minuman", "Snack"):
            btn = tk.Button(
                bar_cari,
                text=kat,
                font=("Segoe UI", 8, "bold"),
                relief="flat",
                cursor="hand2",
                padx=9,
                pady=4,
                command=lambda k=kat: self._pilih_filter_kasir(k),
            )
            btn.pack(side="left", padx=2)
            self.tombol_filter_kasir[kat] = btn
        self._update_gaya_filter_kasir()

        # Tabel Katalog
        frame_tbl_katalog = tk.Frame(kiri, bg=Warna.CARD)
        frame_tbl_katalog.pack(fill="both", expand=True, padx=14, pady=(0, 8))

        kolom_kat = ("kode", "nama", "tipe", "harga", "info", "stok")
        self.tree_katalog = ttk.Treeview(
            frame_tbl_katalog,
            columns=kolom_kat,
            show="headings",
            style="Kasir.Treeview",
            selectmode="browse",
        )
        self.tree_katalog.heading("kode", text="Kode")
        self.tree_katalog.heading("nama", text="Nama Produk")
        self.tree_katalog.heading("tipe", text="Tipe")
        self.tree_katalog.heading("harga", text="Harga Efektif")
        self.tree_katalog.heading("info", text="Info / Promo")
        self.tree_katalog.heading("stok", text="Stok")

        self.tree_katalog.column("kode", width=66, anchor="center")
        self.tree_katalog.column("nama", width=165, anchor="w")
        self.tree_katalog.column("tipe", width=72, anchor="center")
        self.tree_katalog.column("harga", width=92, anchor="e")
        self.tree_katalog.column("info", width=160, anchor="w")
        self.tree_katalog.column("stok", width=50, anchor="center")

        sb_kat = ttk.Scrollbar(frame_tbl_katalog, orient="vertical", command=self.tree_katalog.yview)
        self.tree_katalog.configure(yscrollcommand=sb_kat.set)
        self.tree_katalog.pack(side="left", fill="both", expand=True)
        sb_kat.pack(side="right", fill="y")

        self.tree_katalog.tag_configure("alt", background=Warna.ROW_ALT)
        self.tree_katalog.tag_configure("habis", foreground="#B91C1C")
        self.tree_katalog.bind("<Double-1>", lambda _e: self._aksi_tambah_ke_keranjang())

        # Bar Tambah ke Keranjang
        bar_tambah = tk.Frame(kiri, bg=Warna.PRIMARY_LIGHT, pady=8, padx=14)
        bar_tambah.pack(fill="x", side="bottom")

        tk.Label(
            bar_tambah,
            text="Jumlah (Qty):",
            font=("Segoe UI", 9, "bold"),
            bg=Warna.PRIMARY_LIGHT,
            fg=Warna.PRIMARY_DARK,
        ).pack(side="left")

        entry_qty = tk.Entry(
            bar_tambah,
            textvariable=self.qty_kasir_var,
            width=7,
            justify="center",
            font=("Segoe UI", 10, "bold"),
            relief="solid",
            bd=1,
        )
        entry_qty.pack(side="left", padx=8, ipady=3)
        entry_qty.bind("<Return>", lambda _e: self._aksi_tambah_ke_keranjang())

        tk.Button(
            bar_tambah,
            text="＋  Tambah ke Keranjang",
            font=("Segoe UI", 9, "bold"),
            bg=Warna.PRIMARY,
            fg=Warna.HEADER_TEXT,
            activebackground=Warna.PRIMARY_DARK,
            activeforeground=Warna.HEADER_TEXT,
            relief="flat",
            cursor="hand2",
            padx=14,
            pady=6,
            command=self._aksi_tambah_ke_keranjang,
        ).pack(side="left", padx=(4, 0))

        tk.Button(
            bar_tambah,
            text="↻ Segarkan",
            font=("Segoe UI", 9),
            bg=Warna.CARD,
            fg=Warna.TEXT,
            relief="solid",
            bd=1,
            cursor="hand2",
            padx=10,
            pady=5,
            command=self.muat_ulang_semua_data,
        ).pack(side="right")

        # === PANEL KANAN: KERANJANG & PEMBAYARAN ===
        kanan = tk.Frame(container, bg=Warna.CARD, highlightbackground=Warna.BORDER, highlightthickness=1)
        kanan.grid(row=0, column=1, sticky="nsew", padx=(6, 0))

        hdr_kanan = tk.Frame(kanan, bg=Warna.CARD)
        hdr_kanan.pack(fill="x", padx=14, pady=(12, 6))

        tk.Label(
            hdr_kanan,
            text="Keranjang Belanja",
            font=("Segoe UI", 12, "bold"),
            bg=Warna.CARD,
            fg=Warna.PRIMARY,
        ).pack(side="left")

        self.lbl_jml_item = tk.Label(
            hdr_kanan,
            text="0 item",
            font=("Segoe UI", 9, "bold"),
            bg=Warna.PRIMARY_LIGHT,
            fg=Warna.PRIMARY_DARK,
            padx=8,
            pady=2,
        )
        self.lbl_jml_item.pack(side="right")

        # Tabel Keranjang
        frame_tbl_cart = tk.Frame(kanan, bg=Warna.CARD)
        frame_tbl_cart.pack(fill="both", expand=True, padx=14, pady=(0, 6))

        kolom_cart = ("kode", "nama", "qty", "harga", "subtotal")
        self.tree_keranjang = ttk.Treeview(
            frame_tbl_cart,
            columns=kolom_cart,
            show="headings",
            style="Kasir.Treeview",
            selectmode="browse",
        )
        self.tree_keranjang.heading("kode", text="Kode")
        self.tree_keranjang.heading("nama", text="Produk")
        self.tree_keranjang.heading("qty", text="Qty")
        self.tree_keranjang.heading("harga", text="Harga")
        self.tree_keranjang.heading("subtotal", text="Subtotal")

        self.tree_keranjang.column("kode", width=62, anchor="center")
        self.tree_keranjang.column("nama", width=150, anchor="w")
        self.tree_keranjang.column("qty", width=42, anchor="center")
        self.tree_keranjang.column("harga", width=80, anchor="e")
        self.tree_keranjang.column("subtotal", width=92, anchor="e")

        sb_cart = ttk.Scrollbar(frame_tbl_cart, orient="vertical", command=self.tree_keranjang.yview)
        self.tree_keranjang.configure(yscrollcommand=sb_cart.set)
        self.tree_keranjang.pack(side="left", fill="both", expand=True)
        sb_cart.pack(side="right", fill="y")

        # Tombol Aksi Keranjang
        bar_cart_btn = tk.Frame(kanan, bg=Warna.CARD)
        bar_cart_btn.pack(fill="x", padx=14, pady=(0, 8))

        for teks, warna, cmd in [
            ("＋ Qty", Warna.PRIMARY, lambda: self._aksi_ubah_qty_keranjang(1)),
            ("－ Qty", Warna.WARNING, lambda: self._aksi_ubah_qty_keranjang(-1)),
            ("Hapus Item", Warna.DANGER, self._aksi_hapus_item_keranjang),
            ("Kosongkan", "#5C5C5C", self._aksi_kosongkan_keranjang),
        ]:
            tk.Button(
                bar_cart_btn,
                text=teks,
                font=("Segoe UI", 8, "bold"),
                bg=warna,
                fg=Warna.HEADER_TEXT,
                relief="flat",
                cursor="hand2",
                padx=10,
                pady=4,
                command=cmd,
            ).pack(side="left", padx=(0, 5))

        # Box Ringkasan Total
        box_total = tk.Frame(kanan, bg=Warna.PRIMARY_LIGHT, padx=14, pady=10)
        box_total.pack(fill="x", padx=14, pady=(0, 8))

        tk.Label(
            box_total,
            text="GRAND TOTAL",
            font=("Segoe UI", 10, "bold"),
            bg=Warna.PRIMARY_LIGHT,
            fg=Warna.PRIMARY_DARK,
        ).pack(side="left")

        self.lbl_grand_total = tk.Label(
            box_total,
            text="Rp 0",
            font=("Segoe UI", 18, "bold"),
            bg=Warna.PRIMARY_LIGHT,
            fg=Warna.PRIMARY,
        )
        self.lbl_grand_total.pack(side="right")

        # Form Pembayaran
        box_bayar = tk.Frame(kanan, bg=Warna.CARD, padx=14, pady=4)
        box_bayar.pack(fill="x")
        box_bayar.columnconfigure(1, weight=1)

        tk.Label(
            box_bayar, text="Nama Kasir", font=("Segoe UI", 9, "bold"), bg=Warna.CARD, fg=Warna.TEXT
        ).grid(row=0, column=0, sticky="w", pady=3)
        tk.Entry(
            box_bayar, textvariable=self.nama_kasir_var, font=("Segoe UI", 9), relief="solid", bd=1
        ).grid(row=0, column=1, sticky="ew", padx=(10, 0), pady=3, ipady=3)

        tk.Label(
            box_bayar, text="Metode Bayar", font=("Segoe UI", 9, "bold"), bg=Warna.CARD, fg=Warna.TEXT
        ).grid(row=1, column=0, sticky="w", pady=3)
        cb_metode = ttk.Combobox(
            box_bayar,
            textvariable=self.metode_bayar_var,
            values=("Tunai", "QRIS", "Transfer Bank", "Kartu Debit"),
            state="readonly",
        )
        cb_metode.grid(row=1, column=1, sticky="ew", padx=(10, 0), pady=3)
        cb_metode.bind("<<ComboboxSelected>>", self._on_metode_bayar_berubah)

        tk.Label(
            box_bayar, text="Uang Dibayar (Rp)", font=("Segoe UI", 9, "bold"), bg=Warna.CARD, fg=Warna.TEXT
        ).grid(row=2, column=0, sticky="w", pady=3)
        entry_bayar = tk.Entry(
            box_bayar,
            textvariable=self.uang_bayar_var,
            font=("Segoe UI", 11, "bold"),
            relief="solid",
            bd=1,
            justify="right",
        )
        entry_bayar.grid(row=2, column=1, sticky="ew", padx=(10, 0), pady=3, ipady=3)
        entry_bayar.bind("<KeyRelease>", lambda _e: self._hitung_kembalian_live())

        # Tombol Nominal Cepat
        bar_cepat = tk.Frame(kanan, bg=Warna.CARD)
        bar_cepat.pack(fill="x", padx=14, pady=(4, 4))

        tk.Button(
            bar_cepat,
            text="Uang Pas",
            font=("Segoe UI", 8, "bold"),
            bg="#EAE4E0",
            fg=Warna.TEXT,
            relief="flat",
            cursor="hand2",
            padx=8,
            pady=3,
            command=lambda: self._set_nominal_bayar(self.grand_total_nilai),
        ).pack(side="left", padx=(0, 4))

        for nom in (20000, 50000, 100000):
            tk.Button(
                bar_cepat,
                text=format_rupiah(nom),
                font=("Segoe UI", 8),
                bg="#EAE4E0",
                fg=Warna.TEXT,
                relief="flat",
                cursor="hand2",
                padx=8,
                pady=3,
                command=lambda n=nom: self._set_nominal_bayar(n),
            ).pack(side="left", padx=(0, 4))

        # Kembalian Live
        bar_kembali = tk.Frame(kanan, bg=Warna.CARD, padx=14, pady=4)
        bar_kembali.pack(fill="x")

        tk.Label(
            bar_kembali, text="Kembalian:", font=("Segoe UI", 9, "bold"), bg=Warna.CARD, fg=Warna.MUTED
        ).pack(side="left")

        self.lbl_kembalian = tk.Label(
            bar_kembali, text="Rp 0", font=("Segoe UI", 11, "bold"), bg=Warna.CARD, fg=Warna.SUCCESS
        )
        self.lbl_kembalian.pack(side="right")

        # Tombol Checkout Besar
        tk.Button(
            kanan,
            text="✔   PROSES & CETAK STRUK",
            font=("Segoe UI", 11, "bold"),
            bg=Warna.SUCCESS,
            fg=Warna.HEADER_TEXT,
            activebackground=Warna.SUCCESS_DARK,
            activeforeground=Warna.HEADER_TEXT,
            relief="flat",
            cursor="hand2",
            pady=11,
            command=self._aksi_proses_transaksi,
        ).pack(fill="x", padx=14, pady=(6, 12))

    # ------------------------------------------------------------------
    # TAB 2: KELOLA PRODUK (CRUD LENGKAP)
    # ------------------------------------------------------------------

    def _bangun_tab_produk(self) -> None:
        container = tk.Frame(self.tab_produk, bg=Warna.BG)
        container.pack(fill="both", expand=True, padx=8, pady=8)
        container.columnconfigure(0, weight=5)
        container.columnconfigure(1, weight=10)
        container.rowconfigure(0, weight=1)

        # === PANEL KIRI: FORM INPUT CRUD ===
        form_card = tk.Frame(
            container, bg=Warna.CARD, highlightbackground=Warna.BORDER, highlightthickness=1
        )
        form_card.grid(row=0, column=0, sticky="nsew", padx=(0, 6))

        tk.Label(
            form_card,
            text="Form Data Produk",
            font=("Segoe UI", 12, "bold"),
            bg=Warna.CARD,
            fg=Warna.PRIMARY,
        ).pack(anchor="w", padx=16, pady=(14, 2))

        tk.Label(
            form_card,
            text="Tambah, ubah, atau hapus produk dari database SQLite",
            font=("Segoe UI", 8),
            bg=Warna.CARD,
            fg=Warna.MUTED,
        ).pack(anchor="w", padx=16, pady=(0, 10))

        form = tk.Frame(form_card, bg=Warna.CARD)
        form.pack(fill="x", padx=16)
        form.columnconfigure(1, weight=1)

        # Kode
        tk.Label(form, text="Kode Produk *", font=("Segoe UI", 9, "bold"), bg=Warna.CARD).grid(
            row=0, column=0, sticky="w", pady=5
        )
        self.entry_crud_kode = tk.Entry(
            form, textvariable=self.crud_kode_var, font=("Segoe UI", 9), relief="solid", bd=1
        )
        self.entry_crud_kode.grid(row=0, column=1, sticky="ew", padx=(10, 0), pady=5, ipady=4)

        # Nama
        tk.Label(form, text="Nama Produk *", font=("Segoe UI", 9, "bold"), bg=Warna.CARD).grid(
            row=1, column=0, sticky="w", pady=5
        )
        tk.Entry(
            form, textvariable=self.crud_nama_var, font=("Segoe UI", 9), relief="solid", bd=1
        ).grid(row=1, column=1, sticky="ew", padx=(10, 0), pady=5, ipady=4)

        # Tipe (Menentukan subclass OOP)
        tk.Label(form, text="Tipe Produk *", font=("Segoe UI", 9, "bold"), bg=Warna.CARD).grid(
            row=2, column=0, sticky="w", pady=5
        )
        cb_tipe = ttk.Combobox(
            form,
            textvariable=self.crud_tipe_var,
            values=("Makanan", "Minuman", "Snack"),
            state="readonly",
        )
        cb_tipe.grid(row=2, column=1, sticky="ew", padx=(10, 0), pady=5)
        cb_tipe.bind("<<ComboboxSelected>>", lambda _e: self._perbarui_label_atribut_khusus())

        # Harga
        tk.Label(form, text="Harga Dasar (Rp) *", font=("Segoe UI", 9, "bold"), bg=Warna.CARD).grid(
            row=3, column=0, sticky="w", pady=5
        )
        tk.Entry(
            form, textvariable=self.crud_harga_var, font=("Segoe UI", 9), relief="solid", bd=1
        ).grid(row=3, column=1, sticky="ew", padx=(10, 0), pady=5, ipady=4)

        # Stok
        tk.Label(form, text="Stok *", font=("Segoe UI", 9, "bold"), bg=Warna.CARD).grid(
            row=4, column=0, sticky="w", pady=5
        )
        tk.Entry(
            form, textvariable=self.crud_stok_var, font=("Segoe UI", 9), relief="solid", bd=1
        ).grid(row=4, column=1, sticky="ew", padx=(10, 0), pady=5, ipady=4)

        # Separator atribut khusus
        ttk.Separator(form, orient="horizontal").grid(row=5, column=0, columnspan=2, sticky="ew", pady=10)

        self.lbl_attr1 = tk.Label(form, text="Diskon (%)", font=("Segoe UI", 9, "bold"), bg=Warna.CARD)
        self.lbl_attr1.grid(row=6, column=0, sticky="w", pady=5)
        self.frame_attr1 = tk.Frame(form, bg=Warna.CARD)
        self.frame_attr1.grid(row=6, column=1, sticky="ew", padx=(10, 0), pady=5)

        self.lbl_attr2 = tk.Label(form, text="Jenis Porsi", font=("Segoe UI", 9, "bold"), bg=Warna.CARD)
        self.lbl_attr2.grid(row=7, column=0, sticky="w", pady=5)
        self.frame_attr2 = tk.Frame(form, bg=Warna.CARD)
        self.frame_attr2.grid(row=7, column=1, sticky="ew", padx=(10, 0), pady=5)

        self.lbl_petunjuk_tipe = tk.Label(
            form_card,
            text="",
            font=("Segoe UI", 8, "italic"),
            bg=Warna.PRIMARY_LIGHT,
            fg=Warna.PRIMARY_DARK,
            wraplength=300,
            justify="left",
            padx=10,
            pady=6,
        )
        self.lbl_petunjuk_tipe.pack(fill="x", padx=16, pady=(10, 12))

        self._perbarui_label_atribut_khusus()

        # Tombol CRUD
        btn_grid = tk.Frame(form_card, bg=Warna.CARD)
        btn_grid.pack(fill="x", padx=16, pady=(0, 14))
        btn_grid.columnconfigure(0, weight=1)
        btn_grid.columnconfigure(1, weight=1)

        tk.Button(
            btn_grid,
            text="＋  Tambah Produk",
            font=("Segoe UI", 9, "bold"),
            bg=Warna.SUCCESS,
            fg=Warna.HEADER_TEXT,
            relief="flat",
            cursor="hand2",
            pady=8,
            command=self._aksi_crud_tambah,
        ).grid(row=0, column=0, sticky="ew", padx=(0, 4), pady=4)

        tk.Button(
            btn_grid,
            text="✎  Ubah Produk",
            font=("Segoe UI", 9, "bold"),
            bg=Warna.PRIMARY,
            fg=Warna.HEADER_TEXT,
            relief="flat",
            cursor="hand2",
            pady=8,
            command=self._aksi_crud_ubah,
        ).grid(row=0, column=1, sticky="ew", padx=(4, 0), pady=4)

        tk.Button(
            btn_grid,
            text="🗑  Hapus Produk",
            font=("Segoe UI", 9, "bold"),
            bg=Warna.DANGER,
            fg=Warna.HEADER_TEXT,
            relief="flat",
            cursor="hand2",
            pady=8,
            command=self._aksi_crud_hapus,
        ).grid(row=1, column=0, sticky="ew", padx=(0, 4), pady=4)

        tk.Button(
            btn_grid,
            text="↺  Reset Form",
            font=("Segoe UI", 9, "bold"),
            bg="#666666",
            fg=Warna.HEADER_TEXT,
            relief="flat",
            cursor="hand2",
            pady=8,
            command=self._reset_form_crud,
        ).grid(row=1, column=1, sticky="ew", padx=(4, 0), pady=4)

        # === PANEL KANAN: TABEL DATA PRODUK ===
        tbl_card = tk.Frame(
            container, bg=Warna.CARD, highlightbackground=Warna.BORDER, highlightthickness=1
        )
        tbl_card.grid(row=0, column=1, sticky="nsew", padx=(6, 0))

        bar_atas = tk.Frame(tbl_card, bg=Warna.CARD)
        bar_atas.pack(fill="x", padx=14, pady=(12, 8))

        tk.Label(
            bar_atas,
            text="Daftar Produk Tersimpan",
            font=("Segoe UI", 12, "bold"),
            bg=Warna.CARD,
            fg=Warna.PRIMARY,
        ).pack(side="left")

        cb_filter_crud = ttk.Combobox(
            bar_atas,
            textvariable=self.crud_filter_var,
            values=("Semua", "Makanan", "Minuman", "Snack"),
            state="readonly",
            width=11,
        )
        cb_filter_crud.pack(side="right", padx=(6, 0))
        cb_filter_crud.bind("<<ComboboxSelected>>", lambda _e: self._tampilkan_tabel_crud())

        entry_cari_crud = tk.Entry(
            bar_atas,
            textvariable=self.crud_cari_var,
            font=("Segoe UI", 9),
            width=22,
            relief="solid",
            bd=1,
        )
        entry_cari_crud.pack(side="right", padx=6, ipady=3)
        entry_cari_crud.bind("<KeyRelease>", lambda _e: self._tampilkan_tabel_crud())

        tk.Label(
            bar_atas, text="Cari:", font=("Segoe UI", 9, "bold"), bg=Warna.CARD, fg=Warna.TEXT
        ).pack(side="right")

        frame_tbl_crud = tk.Frame(tbl_card, bg=Warna.CARD)
        frame_tbl_crud.pack(fill="both", expand=True, padx=14, pady=(0, 12))

        kolom_crud = ("kode", "nama", "tipe", "harga_dasar", "harga_efektif", "stok", "info")
        self.tree_crud = ttk.Treeview(
            frame_tbl_crud,
            columns=kolom_crud,
            show="headings",
            style="Kasir.Treeview",
            selectmode="browse",
        )
        self.tree_crud.heading("kode", text="Kode")
        self.tree_crud.heading("nama", text="Nama Produk")
        self.tree_crud.heading("tipe", text="Tipe")
        self.tree_crud.heading("harga_dasar", text="Harga Dasar")
        self.tree_crud.heading("harga_efektif", text="Harga Efektif")
        self.tree_crud.heading("stok", text="Stok")
        self.tree_crud.heading("info", text="Atribut Khusus")

        self.tree_crud.column("kode", width=68, anchor="center")
        self.tree_crud.column("nama", width=165, anchor="w")
        self.tree_crud.column("tipe", width=75, anchor="center")
        self.tree_crud.column("harga_dasar", width=92, anchor="e")
        self.tree_crud.column("harga_efektif", width=92, anchor="e")
        self.tree_crud.column("stok", width=50, anchor="center")
        self.tree_crud.column("info", width=190, anchor="w")

        sb_crud = ttk.Scrollbar(frame_tbl_crud, orient="vertical", command=self.tree_crud.yview)
        self.tree_crud.configure(yscrollcommand=sb_crud.set)
        self.tree_crud.pack(side="left", fill="both", expand=True)
        sb_crud.pack(side="right", fill="y")

        self.tree_crud.tag_configure("alt", background=Warna.ROW_ALT)
        self.tree_crud.bind("<<TreeviewSelect>>", self._on_pilih_baris_crud)

    def _perbarui_label_atribut_khusus(self, attr1_default: str = "", attr2_default: str = "") -> None:
        for w in self.frame_attr1.winfo_children():
            w.destroy()
        for w in self.frame_attr2.winfo_children():
            w.destroy()

        tipe = self.crud_tipe_var.get()
        if tipe == "Makanan":
            self.lbl_attr1.configure(text="Diskon (%)")
            self.lbl_attr2.configure(text="Jenis Porsi")
            self.crud_attr1_var.set(attr1_default if attr1_default != "" else "0")
            self.crud_attr2_var.set(attr2_default if attr2_default != "" else "Reguler")
            tk.Entry(
                self.frame_attr1, textvariable=self.crud_attr1_var, font=("Segoe UI", 9), relief="solid", bd=1
            ).pack(fill="x", ipady=3)
            ttk.Combobox(
                self.frame_attr2,
                textvariable=self.crud_attr2_var,
                values=("Reguler", "Jumbo", "Paket"),
                state="readonly",
            ).pack(fill="x")
            self.lbl_petunjuk_tipe.configure(
                text="Subclass ProdukMakanan: harga akhir otomatis dikurangi persentase diskon makanan."
            )
        elif tipe == "Minuman":
            self.lbl_attr1.configure(text="Ukuran Gelas")
            self.lbl_attr2.configure(text="Suhu Sajian")
            self.crud_attr1_var.set(attr1_default if attr1_default != "" else "Medium")
            self.crud_attr2_var.set(attr2_default if attr2_default != "" else "Dingin")
            ttk.Combobox(
                self.frame_attr1,
                textvariable=self.crud_attr1_var,
                values=("Small", "Medium", "Large"),
                state="readonly",
            ).pack(fill="x")
            ttk.Combobox(
                self.frame_attr2,
                textvariable=self.crud_attr2_var,
                values=("Dingin", "Panas", "Normal"),
                state="readonly",
            ).pack(fill="x")
            self.lbl_petunjuk_tipe.configure(
                text="Subclass ProdukMinuman: Small (+Rp 0), Medium (+Rp 2.000), Large (+Rp 4.000) per gelas."
            )
        else:
            self.lbl_attr1.configure(text="Isi / Pack")
            self.lbl_attr2.configure(text="Diskon Grosir (%)")
            self.crud_attr1_var.set(attr1_default if attr1_default != "" else "1")
            self.crud_attr2_var.set(attr2_default if attr2_default != "" else "10")
            tk.Entry(
                self.frame_attr1, textvariable=self.crud_attr1_var, font=("Segoe UI", 9), relief="solid", bd=1
            ).pack(fill="x", ipady=3)
            tk.Entry(
                self.frame_attr2, textvariable=self.crud_attr2_var, font=("Segoe UI", 9), relief="solid", bd=1
            ).pack(fill="x", ipady=3)
            self.lbl_petunjuk_tipe.configure(
                text="Subclass ProdukSnack: otomatis mendapat diskon grosir bila pembelian >= 3 unit."
            )

    # ------------------------------------------------------------------
    # TAB 3: RIWAYAT TRANSAKSI
    # ------------------------------------------------------------------

    def _bangun_tab_riwayat(self) -> None:
        container = tk.Frame(self.tab_riwayat, bg=Warna.BG)
        container.pack(fill="both", expand=True, padx=10, pady=10)

        # KPI Cards
        kpi_frame = tk.Frame(container, bg=Warna.BG)
        kpi_frame.pack(fill="x", pady=(0, 10))
        for i in range(4):
            kpi_frame.columnconfigure(i, weight=1)

        self.lbl_kpi_produk = self._buat_kartu_kpi(kpi_frame, 0, "Total Produk", "0", Warna.PRIMARY)
        self.lbl_kpi_trx_hari = self._buat_kartu_kpi(kpi_frame, 1, "Transaksi Hari Ini", "0", "#B45309")
        self.lbl_kpi_omzet_hari = self._buat_kartu_kpi(kpi_frame, 2, "Omzet Hari Ini", "Rp 0", Warna.SUCCESS)
        self.lbl_kpi_omzet_all = self._buat_kartu_kpi(kpi_frame, 3, "Total Omzet Keseluruhan", "Rp 0", Warna.PRIMARY_DARK)

        # Tabel Riwayat
        card_tbl = tk.Frame(
            container, bg=Warna.CARD, highlightbackground=Warna.BORDER, highlightthickness=1
        )
        card_tbl.pack(fill="both", expand=True)

        bar = tk.Frame(card_tbl, bg=Warna.CARD)
        bar.pack(fill="x", padx=14, pady=(12, 8))

        tk.Label(
            bar,
            text="Riwayat Transaksi Tersimpan",
            font=("Segoe UI", 12, "bold"),
            bg=Warna.CARD,
            fg=Warna.PRIMARY,
        ).pack(side="left")

        tk.Button(
            bar,
            text="↻ Segarkan Data",
            font=("Segoe UI", 9),
            bg="#EAE4E0",
            fg=Warna.TEXT,
            relief="flat",
            cursor="hand2",
            padx=12,
            pady=5,
            command=self._muat_riwayat_transaksi,
        ).pack(side="right", padx=(6, 0))

        tk.Button(
            bar,
            text="🧾 Lihat Detail Nota",
            font=("Segoe UI", 9, "bold"),
            bg=Warna.PRIMARY,
            fg=Warna.HEADER_TEXT,
            relief="flat",
            cursor="hand2",
            padx=12,
            pady=5,
            command=self._aksi_lihat_detail_riwayat,
        ).pack(side="right")

        frame_tbl = tk.Frame(card_tbl, bg=Warna.CARD)
        frame_tbl.pack(fill="both", expand=True, padx=14, pady=(0, 12))

        kolom = ("id", "no_nota", "tanggal", "kasir", "metode", "total", "dibayar", "kembalian", "item")
        self.tree_riwayat = ttk.Treeview(
            frame_tbl, columns=kolom, show="headings", style="Kasir.Treeview", selectmode="browse"
        )
        self.tree_riwayat.heading("id", text="ID")
        self.tree_riwayat.heading("no_nota", text="No. Nota")
        self.tree_riwayat.heading("tanggal", text="Tanggal & Waktu")
        self.tree_riwayat.heading("kasir", text="Kasir")
        self.tree_riwayat.heading("metode", text="Metode")
        self.tree_riwayat.heading("total", text="Total")
        self.tree_riwayat.heading("dibayar", text="Dibayar")
        self.tree_riwayat.heading("kembalian", text="Kembalian")
        self.tree_riwayat.heading("item", text="Ringkasan Item")

        self.tree_riwayat.column("id", width=40, anchor="center")
        self.tree_riwayat.column("no_nota", width=138, anchor="center")
        self.tree_riwayat.column("tanggal", width=135, anchor="center")
        self.tree_riwayat.column("kasir", width=95, anchor="w")
        self.tree_riwayat.column("metode", width=88, anchor="center")
        self.tree_riwayat.column("total", width=92, anchor="e")
        self.tree_riwayat.column("dibayar", width=92, anchor="e")
        self.tree_riwayat.column("kembalian", width=92, anchor="e")
        self.tree_riwayat.column("item", width=260, anchor="w")

        sb = ttk.Scrollbar(frame_tbl, orient="vertical", command=self.tree_riwayat.yview)
        self.tree_riwayat.configure(yscrollcommand=sb.set)
        self.tree_riwayat.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        self.tree_riwayat.tag_configure("alt", background=Warna.ROW_ALT)
        self.tree_riwayat.bind("<Double-1>", lambda _e: self._aksi_lihat_detail_riwayat())

    def _buat_kartu_kpi(
        self, parent: tk.Frame, col: int, judul: str, nilai_awal: str, warna_aksen: str
    ) -> tk.Label:
        card = tk.Frame(
            parent, bg=Warna.CARD, highlightbackground=Warna.BORDER, highlightthickness=1
        )
        card.grid(row=0, column=col, sticky="ew", padx=5)

        stripe = tk.Frame(card, bg=warna_aksen, height=4)
        stripe.pack(fill="x")

        tk.Label(
            card, text=judul, font=("Segoe UI", 9), bg=Warna.CARD, fg=Warna.MUTED
        ).pack(anchor="w", padx=14, pady=(10, 2))

        lbl_nilai = tk.Label(
            card, text=nilai_awal, font=("Segoe UI", 16, "bold"), bg=Warna.CARD, fg=warna_aksen
        )
        lbl_nilai.pack(anchor="w", padx=14, pady=(0, 12))
        return lbl_nilai

    # ------------------------------------------------------------------
    # MUAT DATA & REFRESH TAMPILAN
    # ------------------------------------------------------------------

    def muat_ulang_semua_data(self) -> None:
        self.daftar_produk = self.db.ambil_semua_produk()
        self.dict_produk = {p.kode: p for p in self.daftar_produk}
        self._tampilkan_katalog_kasir()
        self._tampilkan_tabel_crud()
        self._muat_riwayat_transaksi()
        self._perbarui_statistik()

    def _perbarui_statistik(self) -> None:
        stat = self.db.hitung_statistik_hari_ini()
        self.lbl_stat_header.configure(
            text=f"Produk: {stat['total_produk']}  |  Transaksi Hari Ini: {stat['transaksi_hari_ini']}"
        )
        self.lbl_kpi_produk.configure(text=str(stat["total_produk"]))
        self.lbl_kpi_trx_hari.configure(text=str(stat["transaksi_hari_ini"]))
        self.lbl_kpi_omzet_hari.configure(text=format_rupiah(stat["omzet_hari_ini"]))
        self.lbl_kpi_omzet_all.configure(text=format_rupiah(stat["total_omzet"]))

    def _pilih_filter_kasir(self, kategori: str) -> None:
        self.filter_kasir_var.set(kategori)
        self._update_gaya_filter_kasir()
        self._tampilkan_katalog_kasir()

    def _update_gaya_filter_kasir(self) -> None:
        aktif = self.filter_kasir_var.get()
        for kat, btn in self.tombol_filter_kasir.items():
            if kat == aktif:
                btn.configure(bg=Warna.PRIMARY, fg=Warna.HEADER_TEXT)
            else:
                btn.configure(bg="#EAE4E0", fg=Warna.TEXT)

    def _tampilkan_katalog_kasir(self) -> None:
        for item in self.tree_katalog.get_children():
            self.tree_katalog.delete(item)

        kata = self.cari_kasir_var.get().strip().lower()
        tipe_filter = self.filter_kasir_var.get()

        baris_ke = 0
        for produk in self.daftar_produk:
            if tipe_filter != "Semua" and produk.get_label_tipe() != tipe_filter:
                continue
            if kata and kata not in produk.kode.lower() and kata not in produk.nama.lower():
                continue

            tags = []
            if produk.stok <= 0:
                tags.append("habis")
            elif baris_ke % 2 == 1:
                tags.append("alt")

            self.tree_katalog.insert(
                "",
                "end",
                iid=produk.kode,
                values=(
                    produk.kode,
                    produk.nama,
                    produk.get_label_tipe(),
                    format_rupiah(produk.hitung_harga_satuan_efektif()),
                    produk.get_info_tambahan(),
                    produk.stok,
                ),
                tags=tuple(tags),
            )
            baris_ke += 1

    def _tampilkan_tabel_crud(self) -> None:
        for item in self.tree_crud.get_children():
            self.tree_crud.delete(item)

        kata = self.crud_cari_var.get().strip().lower()
        tipe_filter = self.crud_filter_var.get()

        baris_ke = 0
        for produk in self.daftar_produk:
            if tipe_filter != "Semua" and produk.get_label_tipe() != tipe_filter:
                continue
            if kata and kata not in produk.kode.lower() and kata not in produk.nama.lower():
                continue

            tags = ("alt",) if baris_ke % 2 == 1 else ()
            self.tree_crud.insert(
                "",
                "end",
                iid=produk.kode,
                values=(
                    produk.kode,
                    produk.nama,
                    produk.get_label_tipe(),
                    format_rupiah(produk.harga),
                    format_rupiah(produk.hitung_harga_satuan_efektif()),
                    produk.stok,
                    produk.get_info_tambahan(),
                ),
                tags=tags,
            )
            baris_ke += 1

    def _muat_riwayat_transaksi(self) -> None:
        for item in self.tree_riwayat.get_children():
            self.tree_riwayat.delete(item)

        rows = self.db.ambil_riwayat_transaksi()
        for idx, r in enumerate(rows):
            tags = ("alt",) if idx % 2 == 1 else ()
            self.tree_riwayat.insert(
                "",
                "end",
                iid=str(r["id"]),
                values=(
                    r["id"],
                    r["no_nota"],
                    r["tanggal"],
                    r["kasir"],
                    r["metode_bayar"],
                    format_rupiah(r["total"]),
                    format_rupiah(r["dibayar"]),
                    format_rupiah(r["kembalian"]),
                    r["ringkasan_item"],
                ),
                tags=tags,
            )
        self._perbarui_statistik()

    # ------------------------------------------------------------------
    # AKSI KASIR / KERANJANG (try-except-else-finally)
    # ------------------------------------------------------------------

    def _render_keranjang(self) -> None:
        for item in self.tree_keranjang.get_children():
            self.tree_keranjang.delete(item)

        total_nilai = 0.0
        total_pcs = 0
        for kode, item_cart in self.keranjang.items():
            subtotal = item_cart.subtotal
            total_nilai += subtotal
            total_pcs += item_cart.qty
            self.tree_keranjang.insert(
                "",
                "end",
                iid=kode,
                values=(
                    kode,
                    item_cart.produk.nama,
                    item_cart.qty,
                    format_rupiah(item_cart.harga_satuan_efektif),
                    format_rupiah(subtotal),
                ),
            )

        self.grand_total_nilai = round(total_nilai, 2)
        self.lbl_grand_total.configure(text=format_rupiah(self.grand_total_nilai))
        self.lbl_jml_item.configure(text=f"{total_pcs} pcs ({len(self.keranjang)} jenis)")

        if self.metode_bayar_var.get() != "Tunai":
            self.uang_bayar_var.set(str(int(self.grand_total_nilai)) if self.grand_total_nilai > 0 else "")
        self._hitung_kembalian_live()

    def _aksi_tambah_ke_keranjang(self) -> None:
        pesan_akhir = ""
        try:
            pilihan = self.tree_katalog.selection()
            if not pilihan:
                raise ValidasiInputError("Silakan pilih produk pada katalog terlebih dahulu.")
            kode = pilihan[0]
            produk = self.dict_produk.get(kode)
            if produk is None:
                raise ValidasiInputError("Produk tidak ditemukan di memori.")

            raw_qty = self.qty_kasir_var.get().strip()
            if not raw_qty:
                raise ValidasiInputError("Jumlah (Qty) tidak boleh kosong.")
            qty_tambah = produk.validasi_qty(raw_qty)

            if kode in self.keranjang:
                qty_baru = self.keranjang[kode].qty + qty_tambah
                self.keranjang[kode].qty = qty_baru
            else:
                self.keranjang[kode] = ItemKeranjang(produk, qty_tambah)
        except KasirError as err:
            messagebox.showwarning("Validasi Keranjang", str(err), parent=self)
            pesan_akhir = f"Gagal: {err}"
            self._set_status(pesan_akhir, Warna.DANGER)
        except Exception as err:
            messagebox.showerror("Error", f"Terjadi kesalahan: {err}", parent=self)
            pesan_akhir = f"Error: {err}"
            self._set_status(pesan_akhir, Warna.DANGER)
        else:
            self._render_keranjang()
            self.qty_kasir_var.set("1")
            pesan_akhir = f"Ditambahkan ke keranjang: {produk.nama} (+{qty_tambah})."
            self._set_status(pesan_akhir, Warna.SUCCESS)
        finally:
            if not pesan_akhir:
                self._set_status("Selesai memproses permintaan keranjang.", Warna.MUTED)

    def _aksi_ubah_qty_keranjang(self, delta: int) -> None:
        try:
            pilihan = self.tree_keranjang.selection()
            if not pilihan:
                raise ValidasiInputError("Pilih item pada keranjang terlebih dahulu.")
            kode = pilihan[0]
            item = self.keranjang[kode]
            qty_baru = item.qty + delta
            if qty_baru <= 0:
                del self.keranjang[kode]
            else:
                item.qty = qty_baru
        except KasirError as err:
            messagebox.showwarning("Batas Stok", str(err), parent=self)
            self._set_status(str(err), Warna.DANGER)
        else:
            self._render_keranjang()
            if kode in self.keranjang:
                self.tree_keranjang.selection_set(kode)
            self._set_status("Jumlah item keranjang diperbarui.", Warna.TEXT)
        finally:
            pass

    def _aksi_hapus_item_keranjang(self) -> None:
        pilihan = self.tree_keranjang.selection()
        if not pilihan:
            messagebox.showinfo("Info", "Pilih item di keranjang yang ingin dihapus.", parent=self)
            return
        kode = pilihan[0]
        nama = self.keranjang[kode].produk.nama
        del self.keranjang[kode]
        self._render_keranjang()
        self._set_status(f"Menghapus '{nama}' dari keranjang.", Warna.WARNING)

    def _aksi_kosongkan_keranjang(self) -> None:
        if not self.keranjang:
            return
        if messagebox.askyesno("Konfirmasi", "Kosongkan seluruh item di keranjang?", parent=self):
            self.keranjang.clear()
            self.uang_bayar_var.set("")
            self._render_keranjang()
            self._set_status("Keranjang dikosongkan.", Warna.TEXT)

    def _on_metode_bayar_berubah(self, _event=None) -> None:
        if self.metode_bayar_var.get() != "Tunai":
            self.uang_bayar_var.set(str(int(self.grand_total_nilai)) if self.grand_total_nilai > 0 else "")
        self._hitung_kembalian_live()

    def _set_nominal_bayar(self, nominal: float) -> None:
        self.uang_bayar_var.set(str(int(round(nominal))))
        self._hitung_kembalian_live()

    def _parse_uang_bayar(self) -> float:
        teks = self.uang_bayar_var.get().replace(".", "").replace(",", "").replace("Rp", "").strip()
        if not teks:
            return 0.0
        try:
            angka = float(teks)
        except ValueError as exc:
            raise ValidasiInputError("Nominal uang dibayar harus berupa angka.") from exc
        if angka < 0:
            raise NilaiNegatifError("Nominal uang dibayar tidak boleh negatif.")
        return angka

    def _hitung_kembalian_live(self) -> None:
        try:
            bayar = self._parse_uang_bayar()
        except KasirError:
            self.lbl_kembalian.configure(text="Input tidak valid", fg=Warna.DANGER)
            return

        selisih = bayar - self.grand_total_nilai
        if selisih >= 0:
            self.lbl_kembalian.configure(text=format_rupiah(selisih), fg=Warna.SUCCESS)
        else:
            self.lbl_kembalian.configure(
                text=f"Kurang {format_rupiah(abs(selisih))}", fg=Warna.DANGER
            )

    def _aksi_proses_transaksi(self) -> None:
        transaksi_baru = None
        try:
            if not self.keranjang:
                raise ValidasiInputError("Keranjang belanja masih kosong! Tambahkan produk dulu.")

            dibayar = self._parse_uang_bayar()
            if dibayar < self.grand_total_nilai:
                kurang = self.grand_total_nilai - dibayar
                raise PembayaranKurangError(
                    f"Uang pembayaran kurang {format_rupiah(kurang)}.\n"
                    f"Total belanja: {format_rupiah(self.grand_total_nilai)}"
                )

            transaksi_baru = Transaksi(
                items=list(self.keranjang.values()),
                kasir=self.nama_kasir_var.get(),
                metode_bayar=self.metode_bayar_var.get(),
                dibayar=dibayar,
            )
            self.db.simpan_transaksi(transaksi_baru)
        except KasirError as err:
            messagebox.showwarning("Transaksi Gagal", str(err), parent=self)
            self._set_status(f"Transaksi dibatalkan: {err}", Warna.DANGER)
        except Exception as err:
            messagebox.showerror("Error Database", f"Gagal menyimpan transaksi: {err}", parent=self)
            self._set_status(f"Error: {err}", Warna.DANGER)
        else:
            struk = transaksi_baru.buat_struk()
            self.keranjang.clear()
            self.uang_bayar_var.set("")
            self._render_keranjang()
            self.muat_ulang_semua_data()
            self._set_status(
                f"Transaksi {transaksi_baru.no_nota} berhasil disimpan! "
                f"Total: {format_rupiah(transaksi_baru.total)}",
                Warna.SUCCESS,
            )
            self._tampilkan_jendela_struk(transaksi_baru.no_nota, struk)
        finally:
            self._perbarui_statistik()

    def _tampilkan_jendela_struk(self, no_nota: str, isi_struk: str) -> None:
        win = tk.Toplevel(self)
        win.title(f"Struk Pembayaran — {no_nota}")
        win.geometry("430x520")
        win.configure(bg=Warna.BG)
        win.transient(self)
        win.grab_set()

        hdr = tk.Frame(win, bg=Warna.PRIMARY, pady=10)
        hdr.pack(fill="x")
        tk.Label(
            hdr,
            text="STRUK PEMBAYARAN",
            font=("Segoe UI", 12, "bold"),
            bg=Warna.PRIMARY,
            fg=Warna.HEADER_TEXT,
        ).pack()

        txt = tk.Text(
            win,
            font=("Consolas", 10),
            bg=Warna.CARD,
            fg=Warna.TEXT,
            relief="solid",
            bd=1,
            padx=12,
            pady=12,
        )
        txt.pack(fill="both", expand=True, padx=14, pady=12)
        txt.insert("1.0", isi_struk)
        txt.configure(state="disabled")

        bar = tk.Frame(win, bg=Warna.BG)
        bar.pack(fill="x", padx=14, pady=(0, 12))

        def simpan_txt() -> None:
            path = filedialog.asksaveasfilename(
                parent=win,
                defaultextension=".txt",
                initialfile=f"Struk_{no_nota}.txt",
                filetypes=[("Text File", "*.txt")],
            )
            if path:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(isi_struk)
                messagebox.showinfo("Tersimpan", f"Struk berhasil disimpan ke:\n{path}", parent=win)

        tk.Button(
            bar,
            text="💾 Simpan Struk (.txt)",
            font=("Segoe UI", 9, "bold"),
            bg=Warna.PRIMARY,
            fg=Warna.HEADER_TEXT,
            relief="flat",
            cursor="hand2",
            padx=12,
            pady=6,
            command=simpan_txt,
        ).pack(side="left")

        tk.Button(
            bar,
            text="Tutup",
            font=("Segoe UI", 9, "bold"),
            bg="#666666",
            fg=Warna.HEADER_TEXT,
            relief="flat",
            cursor="hand2",
            padx=14,
            pady=6,
            command=win.destroy,
        ).pack(side="right")

    # ------------------------------------------------------------------
    # AKSI CRUD PRODUK (try-except-else-finally)
    # ------------------------------------------------------------------

    def _on_pilih_baris_crud(self, _event=None) -> None:
        pilihan = self.tree_crud.selection()
        if not pilihan:
            return
        kode = pilihan[0]
        produk = self.dict_produk.get(kode)
        if not produk:
            return

        self.crud_kode_var.set(produk.kode)
        self.crud_nama_var.set(produk.nama)
        self.crud_tipe_var.set(produk.get_label_tipe())
        self.crud_harga_var.set(str(int(produk.harga)))
        self.crud_stok_var.set(str(produk.stok))

        a1, a2 = produk.get_atribut_khusus()
        self._perbarui_label_atribut_khusus(a1, a2)
        self._set_status(f"Produk terpilih: {produk}", Warna.TEXT)

    def _reset_form_crud(self) -> None:
        self.crud_kode_var.set("")
        self.crud_nama_var.set("")
        self.crud_tipe_var.set("Makanan")
        self.crud_harga_var.set("")
        self.crud_stok_var.set("")
        self._perbarui_label_atribut_khusus()
        for sel in self.tree_crud.selection():
            self.tree_crud.selection_remove(sel)
        self.entry_crud_kode.focus_set()

    def _baca_objek_dari_form_crud(self) -> Produk:
        kode = self.crud_kode_var.get().strip()
        nama = self.crud_nama_var.get().strip()
        tipe = self.crud_tipe_var.get().strip()
        harga_raw = self.crud_harga_var.get().replace(".", "").replace(",", "").strip()
        stok_raw = self.crud_stok_var.get().strip()
        attr1 = self.crud_attr1_var.get().strip()
        attr2 = self.crud_attr2_var.get().strip()

        if not harga_raw:
            raise ValidasiInputError("Harga produk tidak boleh kosong.")
        if not stok_raw:
            raise ValidasiInputError("Stok produk tidak boleh kosong.")

        return buat_objek_produk(
            kode=kode,
            nama=nama,
            tipe=tipe,
            harga=harga_raw,
            stok=stok_raw,
            atribut_1=attr1,
            atribut_2=attr2,
        )

    def _aksi_crud_tambah(self) -> None:
        produk_baru = None
        try:
            produk_baru = self._baca_objek_dari_form_crud()
            self.db.tambah_produk(produk_baru)
        except KasirError as err:
            messagebox.showwarning("Validasi Tambah Produk", str(err), parent=self)
            self._set_status(f"Gagal tambah: {err}", Warna.DANGER)
        except Exception as err:
            messagebox.showerror("Error", f"Gagal menambahkan produk: {err}", parent=self)
            self._set_status(f"Error: {err}", Warna.DANGER)
        else:
            self.muat_ulang_semua_data()
            self._reset_form_crud()
            messagebox.showinfo(
                "Berhasil", f"Produk '{produk_baru.nama}' berhasil ditambahkan!", parent=self
            )
            self._set_status(f"Berhasil menambahkan {produk_baru}", Warna.SUCCESS)
        finally:
            self._perbarui_statistik()

    def _aksi_crud_ubah(self) -> None:
        produk_ubah = None
        try:
            produk_ubah = self._baca_objek_dari_form_crud()
            self.db.ubah_produk(produk_ubah)
        except KasirError as err:
            messagebox.showwarning("Validasi Ubah Produk", str(err), parent=self)
            self._set_status(f"Gagal ubah: {err}", Warna.DANGER)
        except Exception as err:
            messagebox.showerror("Error", f"Gagal mengubah produk: {err}", parent=self)
            self._set_status(f"Error: {err}", Warna.DANGER)
        else:
            self.muat_ulang_semua_data()
            # Sinkronkan objek di keranjang jika produk tersebut sedang ada di keranjang
            if produk_ubah.kode in self.keranjang:
                qty_lama = self.keranjang[produk_ubah.kode].qty
                if produk_ubah.stok <= 0:
                    del self.keranjang[produk_ubah.kode]
                else:
                    self.keranjang[produk_ubah.kode] = ItemKeranjang(
                        produk_ubah, min(qty_lama, produk_ubah.stok)
                    )
                self._render_keranjang()
            messagebox.showinfo(
                "Berhasil", f"Data produk '{produk_ubah.nama}' berhasil diperbarui!", parent=self
            )
            self._set_status(f"Berhasil memperbarui {produk_ubah}", Warna.SUCCESS)
        finally:
            self._perbarui_statistik()

    def _aksi_crud_hapus(self) -> None:
        kode = self.crud_kode_var.get().strip().upper()
        try:
            if not kode:
                raise ValidasiInputError("Pilih produk yang ingin dihapus terlebih dahulu.")
            konfirmasi = messagebox.askyesno(
                "Konfirmasi Hapus",
                f"Yakin ingin menghapus produk dengan kode '{kode}'?",
                parent=self,
            )
            if not konfirmasi:
                return
            self.db.hapus_produk(kode)
        except KasirError as err:
            messagebox.showwarning("Validasi Hapus Produk", str(err), parent=self)
            self._set_status(f"Gagal hapus: {err}", Warna.DANGER)
        except Exception as err:
            messagebox.showerror("Error", f"Gagal menghapus produk: {err}", parent=self)
            self._set_status(f"Error: {err}", Warna.DANGER)
        else:
            if kode in self.keranjang:
                del self.keranjang[kode]
                self._render_keranjang()
            self.muat_ulang_semua_data()
            self._reset_form_crud()
            messagebox.showinfo("Berhasil", f"Produk '{kode}' telah dihapus.", parent=self)
            self._set_status(f"Produk '{kode}' berhasil dihapus dari database.", Warna.SUCCESS)
        finally:
            self._perbarui_statistik()

    # ------------------------------------------------------------------
    # AKSI RIWAYAT TRANSAKSI
    # ------------------------------------------------------------------

    def _aksi_lihat_detail_riwayat(self) -> None:
        pilihan = self.tree_riwayat.selection()
        if not pilihan:
            messagebox.showinfo("Info", "Pilih salah satu transaksi terlebih dahulu.", parent=self)
            return
        trx_id = int(pilihan[0])
        values = self.tree_riwayat.item(pilihan[0], "values")
        no_nota, tanggal, kasir, metode, total, dibayar, kembalian = values[1:8]
        details = self.db.ambil_detail_transaksi(trx_id)

        garis = "=" * 42
        garis_tipis = "-" * 42
        baris = [
            garis,
            "        DETAIL NOTA TRANSAKSI         ".center(42),
            garis,
            f"No. Nota : {no_nota}",
            f"Tanggal  : {tanggal}",
            f"Kasir    : {kasir}",
            f"Metode   : {metode}",
            garis_tipis,
        ]
        for d in details:
            baris.append(f"{d['nama_produk']} [{d['tipe']}]")
            kiri = f"  {d['qty']} x {format_rupiah(d['harga_satuan'])}"
            kanan = format_rupiah(d["subtotal"])
            spasi = max(1, 42 - len(kiri) - len(kanan))
            baris.append(f"{kiri}{' ' * spasi}{kanan}")
        baris.extend([
            garis_tipis,
            Transaksi._baris_rata("TOTAL", str(total)),
            Transaksi._baris_rata("Dibayar", str(dibayar)),
            Transaksi._baris_rata("Kembalian", str(kembalian)),
            garis,
        ])
        self._tampilkan_jendela_struk(str(no_nota), "\n".join(baris))


if __name__ == "__main__":
    app = AplikasiKasir()
    app.mainloop()
