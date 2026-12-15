import customtkinter as ctk
from tkinter import messagebox, filedialog
import sqlite3
import datetime
import os
import csv
import random
import platform
import subprocess
import shutil
from PIL import Image
import qrcode
import barcode
from barcode.writer import ImageWriter

# Konfigurasi Tampilan Modern
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

DB_FILE = "pstore.db"
ASSETS_DIR = "pstore_assets"
IMAGES_DIR = os.path.join(ASSETS_DIR, "images")

# Akun Awal (Masuk ke SQLite saat pertama kali dijalankan)
AKUN_AWAL = [
    ("admin", "12345", "ADMIN"),
    ("kasir1", "pstore2026", "KASIR"),
]

# Katalog Awal Sepatu PSTORE: (sku, nama, ukuran, harga, stok, gambar)
DATA_AWAL_SEPATU = [
    ("PST-001", "Nike Air Force 1 White", "42", 1250000, 15, ""),
    ("PST-002", "Adidas Samba OG Black", "41", 1850000, 10, ""),
    ("PST-003", "Converse Chuck 70 High", "40", 899000, 20, ""),
    ("PST-004", "Vans Old Skool Classic", "43", 799000, 18, ""),
    ("PST-005", "New Balance 550 White", "42", 1750000, 8, ""),
    ("PST-006", "Compass Gazelle Low", "41", 438000, 25, ""),
    ("PST-007", "Ventela Public Black", "42", 289000, 30, ""),
    ("PST-008", "Puma Palermo Leather", "40", 1399000, 12, ""),
    ("PST-009", "Asics Gel-Kayano 14", "43", 2199000, 7, ""),
    ("PST-010", "Aerostreet Hoops Low", "41", 169000, 40, ""),
    ("PST-011", "Nike Dunk Low Panda", "42", 1450000, 14, ""),
    ("PST-012", "Adidas Gazelle Indoor", "41", 1900000, 9, ""),
]


# =============================================================================
# DATABASE SQLITE PERMANEN
# =============================================================================
def init_db():
    os.makedirs(ASSETS_DIR, exist_ok=True)
    os.makedirs(IMAGES_DIR, exist_ok=True)

    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS produk (
            sku TEXT PRIMARY KEY,
            nama TEXT NOT NULL,
            ukuran TEXT NOT NULL,
            harga INTEGER NOT NULL,
            stok INTEGER NOT NULL,
            gambar TEXT DEFAULT ''
        )
    """)

    # Migrasi aman jika tabel produk dibuat sebelum ada kolom gambar
    cur.execute("PRAGMA table_info(produk)")
    prod_cols = [c[1] for c in cur.fetchall()]
    if "gambar" not in prod_cols:
        cur.execute("ALTER TABLE produk ADD COLUMN gambar TEXT DEFAULT ''")

    cur.execute("""
        CREATE TABLE IF NOT EXISTS transaksi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            no_struk TEXT UNIQUE NOT NULL,
            tanggal TEXT NOT NULL,
            kasir TEXT NOT NULL,
            metode TEXT NOT NULL,
            subtotal INTEGER DEFAULT 0,
            diskon INTEGER DEFAULT 0,
            total INTEGER NOT NULL,
            bayar INTEGER NOT NULL,
            kembalian INTEGER NOT NULL,
            ringkasan_item TEXT NOT NULL,
            isi_struk TEXT DEFAULT ''
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS pengguna (
            username TEXT PRIMARY KEY,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'KASIR'
        )
    """)

    cur.execute("SELECT COUNT(*) FROM produk")
    if cur.fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO produk (sku, nama, ukuran, harga, stok, gambar) VALUES (?, ?, ?, ?, ?, ?)",
            DATA_AWAL_SEPATU
        )

    cur.execute("SELECT COUNT(*) FROM pengguna")
    if cur.fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO pengguna (username, password, role) VALUES (?, ?, ?)",
            AKUN_AWAL
        )

    conn.commit()
    conn.close()


def verifikasi_login_db(username, password):
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("SELECT username, role FROM pengguna WHERE username = ? AND password = ?", (username, password))
    row = cur.fetchone()
    conn.close()
    return {"username": row[0], "role": row[1]} if row else None


def ambil_semua_pengguna():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("SELECT username, role FROM pengguna ORDER BY role ASC, username ASC")
    rows = cur.fetchall()
    conn.close()
    return [{"username": r[0], "role": r[1]} for r in rows]


def tambah_pengguna_db(username, password, role="KASIR"):
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("INSERT INTO pengguna (username, password, role) VALUES (?, ?, ?)", (username, password, role))
    conn.commit()
    conn.close()


def hapus_pengguna_db(username):
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("DELETE FROM pengguna WHERE username = ?", (username,))
    conn.commit()
    conn.close()


def ambil_semua_produk():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("SELECT sku, nama, ukuran, harga, stok, gambar FROM produk ORDER BY sku ASC")
    rows = cur.fetchall()
    conn.close()
    return [
        {
            "sku": r[0],
            "nama": r[1],
            "ukuran": r[2],
            "harga": r[3],
            "stok": r[4],
            "gambar": r[5] or ""
        }
        for r in rows
    ]


def simpan_gambar_produk(sku, source_path):
    if not source_path or not os.path.exists(source_path):
        return ""
    ext = os.path.splitext(source_path)[1].lower()
    if ext not in [".png", ".jpg", ".jpeg", ".webp"]:
        ext = ".png"
    dest_path = os.path.join(IMAGES_DIR, f"{sku}{ext}")
    if os.path.abspath(source_path) != os.path.abspath(dest_path):
        shutil.copy2(source_path, dest_path)
    return dest_path


def simpan_produk_baru(sku, nama, ukuran, harga, stok, gambar=""):
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO produk (sku, nama, ukuran, harga, stok, gambar) VALUES (?, ?, ?, ?, ?, ?)",
        (sku, nama, ukuran, harga, stok, gambar)
    )
    conn.commit()
    conn.close()


def update_produk_db(sku, nama, ukuran, harga, stok_baru, gambar=""):
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute(
        "UPDATE produk SET nama = ?, ukuran = ?, harga = ?, stok = ?, gambar = ? WHERE sku = ?",
        (nama, ukuran, harga, stok_baru, gambar, sku)
    )
    conn.commit()
    conn.close()


def hapus_produk_db(sku):
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("DELETE FROM produk WHERE sku = ?", (sku,))
    conn.commit()
    conn.close()


def kurangi_stok_db(sku, qty):
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("UPDATE produk SET stok = stok - ? WHERE sku = ?", (qty, sku))
    conn.commit()
    conn.close()


def simpan_transaksi_db(no_struk, tanggal, kasir, metode, subtotal, diskon, total, bayar, kembalian, ringkasan_item, isi_struk):
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO transaksi (no_struk, tanggal, kasir, metode, subtotal, diskon, total, bayar, kembalian, ringkasan_item, isi_struk)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (no_struk, tanggal, kasir, metode, subtotal, diskon, total, bayar, kembalian, ringkasan_item, isi_struk))
    conn.commit()
    conn.close()


def ambil_transaksi_filter(mode="hari_ini", keyword=""):
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    params = []
    where_clauses = []

    if mode == "hari_ini":
        hari_ini = datetime.datetime.now().strftime("%Y-%m-%d")
        where_clauses.append("tanggal LIKE ?")
        params.append(f"{hari_ini}%")

    if keyword.strip():
        kw = f"%{keyword.strip()}%"
        where_clauses.append("(no_struk LIKE ? OR ringkasan_item LIKE ? OR kasir LIKE ?)")
        params.extend([kw, kw, kw])

    query = """
        SELECT no_struk, tanggal, kasir, metode, subtotal, diskon, total, bayar, kembalian, ringkasan_item, isi_struk
        FROM transaksi
    """
    if where_clauses:
        query += " WHERE " + " AND ".join(where_clauses)
    query += " ORDER BY id DESC"

    cur.execute(query, params)
    rows = cur.fetchall()
    conn.close()
    return rows


# =============================================================================
# APLIKASI UTAMA PSTORE POS
# =============================================================================
class PStoreApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        init_db()

        self.title("PSTORE - Sistem Kasir Spesialis Sepatu")
        self.geometry("1360x800")
        self.minsize(1160, 700)

        self.current_user = None
        self.current_role = None
        self.keranjang = {}
        self._gambar_cache = []  # Menjaga referensi CTkImage agar tidak terhapus garbage collector

        self.tampilkan_halaman_login()

    def clear_window(self):
        for widget in self.winfo_children():
            widget.destroy()

    def buat_ctk_gambar(self, path_gambar, size=(180, 105)):
        if path_gambar and os.path.exists(path_gambar):
            try:
                pil_img = Image.open(path_gambar).convert("RGB")
                pil_img.thumbnail(size, Image.Resampling.LANCZOS)
                # Buat kanvas seragam agar ukuran kartu tetap rapi
                canvas = Image.new("RGB", size, (15, 23, 42))
                offset_x = (size[0] - pil_img.width) // 2
                offset_y = (size[1] - pil_img.height) // 2
                canvas.paste(pil_img, (offset_x, offset_y))
                img_obj = ctk.CTkImage(light_image=canvas, dark_image=canvas, size=size)
                self._gambar_cache.append(img_obj)
                return img_obj
            except Exception:
                return None
        return None

    # =========================================================================
    # 1. HALAMAN LOGIN (LOGO PSTORE, USERNAME & PASSWORD)
    # =========================================================================
    def tampilkan_halaman_login(self):
        self.clear_window()
        self._gambar_cache.clear()

        bg_frame = ctk.CTkFrame(self, fg_color="#0F172A")
        bg_frame.pack(fill="both", expand=True)

        login_card = ctk.CTkFrame(
            bg_frame,
            width=400,
            height=460,
            corner_radius=20,
            fg_color="#1E293B",
            border_width=1,
            border_color="#334155"
        )
        login_card.place(relx=0.5, rely=0.5, anchor="center")
        login_card.pack_propagate(False)

        logo_badge = ctk.CTkFrame(login_card, fg_color="#2563EB", corner_radius=12, width=70, height=70)
        logo_badge.pack(pady=(40, 10))
        logo_badge.pack_propagate(False)
        ctk.CTkLabel(
            logo_badge,
            text="PS",
            font=ctk.CTkFont(family="Segoe UI", size=30, weight="bold"),
            text_color="white"
        ).place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(
            login_card,
            text="PSTORE",
            font=ctk.CTkFont(family="Segoe UI", size=28, weight="bold"),
            text_color="#F8FAFC"
        ).pack()

        ctk.CTkLabel(
            login_card,
            text="OFFICIAL FOOTWEAR STORE",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#38BDF8"
        ).pack(pady=(0, 25))

        self.entry_user = ctk.CTkEntry(
            login_card,
            placeholder_text="Username",
            width=310,
            height=44,
            corner_radius=10,
            fg_color="#0F172A",
            border_color="#334155",
            font=ctk.CTkFont(size=14)
        )
        self.entry_user.pack(pady=(0, 15))
        self.entry_user.bind("<Return>", lambda e: self.proses_login())

        self.entry_pass = ctk.CTkEntry(
            login_card,
            placeholder_text="Password",
            show="•",
            width=310,
            height=44,
            corner_radius=10,
            fg_color="#0F172A",
            border_color="#334155",
            font=ctk.CTkFont(size=14)
        )
        self.entry_pass.pack(pady=(0, 25))
        self.entry_pass.bind("<Return>", lambda e: self.proses_login())

        ctk.CTkButton(
            login_card,
            text="MASUK KE KASIR",
            width=310,
            height=45,
            corner_radius=10,
            fg_color="#2563EB",
            hover_color="#1D4ED8",
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self.proses_login
        ).pack()

    def proses_login(self):
        user = self.entry_user.get().strip()
        pwd = self.entry_pass.get().strip()

        akun = verifikasi_login_db(user, pwd)
        if akun:
            self.current_user = akun["username"]
            self.current_role = akun["role"]
            self.keranjang = {}
            self.tampilkan_dashboard_kasir()
        else:
            messagebox.showerror("Login Gagal", "Username atau Password salah!\nDefault: admin / 12345")

    # =========================================================================
    # 2. DASHBOARD KASIR UTAMA
    # =========================================================================
    def tampilkan_dashboard_kasir(self):
        self.clear_window()

        navbar = ctk.CTkFrame(self, height=64, corner_radius=0, fg_color="#1E293B")
        navbar.pack(fill="x", side="top")
        navbar.pack_propagate(False)

        brand_frame = ctk.CTkFrame(navbar, fg_color="transparent")
        brand_frame.pack(side="left", padx=20)

        ctk.CTkLabel(
            brand_frame,
            text="👟 PSTORE",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color="#38BDF8"
        ).pack(side="left")

        ctk.CTkLabel(
            brand_frame,
            text="  |  POS Sepatu",
            font=ctk.CTkFont(size=13),
            text_color="#94A3B8"
        ).pack(side="left")

        right_nav = ctk.CTkFrame(navbar, fg_color="transparent")
        right_nav.pack(side="right", padx=20)

        ctk.CTkButton(
            right_nav,
            text="+ Sepatu Baru",
            width=115,
            height=36,
            fg_color="#0284C7",
            hover_color="#0369A1",
            font=ctk.CTkFont(weight="bold"),
            command=self.buka_jendela_tambah_produk
        ).pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            right_nav,
            text="📦 Stok",
            width=85,
            height=36,
            fg_color="#0D9488",
            hover_color="#0F766E",
            font=ctk.CTkFont(weight="bold"),
            command=self.buka_jendela_manajemen_stok
        ).pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            right_nav,
            text="📊 Laporan",
            width=105,
            height=36,
            fg_color="#7C3AED",
            hover_color="#6D28D9",
            font=ctk.CTkFont(weight="bold"),
            command=self.buka_jendela_laporan
        ).pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            right_nav,
            text="🏷️ Barcode",
            width=100,
            height=36,
            fg_color="#334155",
            hover_color="#475569",
            font=ctk.CTkFont(weight="bold"),
            command=self.buka_jendela_barcode
        ).pack(side="left", padx=(0, 6))

        if self.current_role == "ADMIN":
            ctk.CTkButton(
                right_nav,
                text="👤 Akun Kasir",
                width=115,
                height=36,
                fg_color="#D97706",
                hover_color="#B45309",
                font=ctk.CTkFont(weight="bold"),
                command=self.buka_jendela_akun_kasir
            ).pack(side="left", padx=(0, 12))

        ctk.CTkLabel(
            right_nav,
            text=f"{self.current_user.upper()}",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#E2E8F0"
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            right_nav,
            text="Logout",
            width=78,
            height=36,
            fg_color="#DC2626",
            hover_color="#B91C1C",
            font=ctk.CTkFont(weight="bold"),
            command=self.proses_logout
        ).pack(side="left")

        main_container = ctk.CTkFrame(self, fg_color="#0F172A", corner_radius=0)
        main_container.pack(fill="both", expand=True, padx=15, pady=15)

        main_container.grid_columnconfigure(0, weight=3)
        main_container.grid_columnconfigure(1, weight=2)
        main_container.grid_rowconfigure(0, weight=1)

        # ================= PANEL KIRI: SCAN BARCODE & KATALOG =================
        katalog_panel = ctk.CTkFrame(main_container, fg_color="#1E293B", corner_radius=15)
        katalog_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        scan_bar = ctk.CTkFrame(katalog_panel, fg_color="#0F172A", corner_radius=10)
        scan_bar.pack(fill="x", padx=15, pady=(14, 6))

        ctk.CTkLabel(
            scan_bar,
            text="🔫 Scan SKU / Barcode:",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#38BDF8"
        ).pack(side="left", padx=(12, 8), pady=8)

        self.entry_scan = ctk.CTkEntry(
            scan_bar,
            placeholder_text="Scan barcode atau ketik SKU lalu tekan Enter (cth: PST-001)...",
            height=34,
            fg_color="#1E293B",
            border_color="#334155",
            font=ctk.CTkFont(size=13)
        )
        self.entry_scan.pack(side="left", fill="x", expand=True, padx=(0, 8), pady=8)
        self.entry_scan.bind("<Return>", self.proses_scan_sku)

        ctk.CTkButton(
            scan_bar,
            text="Masuk",
            width=70,
            height=34,
            fg_color="#0284C7",
            hover_color="#0369A1",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self.proses_scan_sku
        ).pack(side="right", padx=(0, 10), pady=8)

        header_katalog = ctk.CTkFrame(katalog_panel, fg_color="transparent")
        header_katalog.pack(fill="x", padx=20, pady=(6, 8))

        ctk.CTkLabel(
            header_katalog,
            text="Katalog Sepatu",
            font=ctk.CTkFont(size=17, weight="bold"),
            text_color="#F8FAFC"
        ).pack(side="left")

        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", lambda *args: self.render_katalog())
        ctk.CTkEntry(
            header_katalog,
            placeholder_text="🔍 Cari nama sepatu / SKU...",
            textvariable=self.search_var,
            width=230,
            height=34,
            fg_color="#0F172A",
            border_color="#334155"
        ).pack(side="right")

        self.scroll_katalog = ctk.CTkScrollableFrame(katalog_panel, fg_color="transparent")
        self.scroll_katalog.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        self.scroll_katalog.grid_columnconfigure((0, 1), weight=1)

        self.render_katalog()

        # ================= PANEL KANAN: KERANJANG, DISKON & BAYAR =================
        kasir_panel = ctk.CTkFrame(main_container, fg_color="#1E293B", corner_radius=15)
        kasir_panel.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        header_cart = ctk.CTkFrame(kasir_panel, fg_color="transparent")
        header_cart.pack(fill="x", padx=20, pady=(15, 8))

        ctk.CTkLabel(
            header_cart,
            text="🛒 Keranjang Belanja",
            font=ctk.CTkFont(size=17, weight="bold"),
            text_color="#F8FAFC"
        ).pack(side="left")

        ctk.CTkButton(
            header_cart,
            text="Kosongkan",
            width=85,
            height=30,
            fg_color="#334155",
            hover_color="#475569",
            font=ctk.CTkFont(size=12),
            command=self.kosongkan_keranjang
        ).pack(side="right")

        self.scroll_keranjang = ctk.CTkScrollableFrame(kasir_panel, fg_color="#0F172A", corner_radius=10, height=220)
        self.scroll_keranjang.pack(fill="both", expand=True, padx=15, pady=(0, 8))

        pay_panel = ctk.CTkFrame(kasir_panel, fg_color="#0F172A", corner_radius=12)
        pay_panel.pack(fill="x", padx=15, pady=(0, 15))

        sub_row = ctk.CTkFrame(pay_panel, fg_color="transparent")
        sub_row.pack(fill="x", padx=15, pady=(10, 2))
        ctk.CTkLabel(sub_row, text="Subtotal:", font=ctk.CTkFont(size=12), text_color="#94A3B8").pack(side="left")
        self.lbl_subtotal = ctk.CTkLabel(sub_row, text="Rp 0", font=ctk.CTkFont(size=13, weight="bold"), text_color="#E2E8F0")
        self.lbl_subtotal.pack(side="right")

        diskon_row = ctk.CTkFrame(pay_panel, fg_color="transparent")
        diskon_row.pack(fill="x", padx=15, pady=4)
        ctk.CTkLabel(diskon_row, text="Diskon (Rp atau %):", font=ctk.CTkFont(size=12), text_color="#FBBF24").pack(side="left")
        self.entry_diskon = ctk.CTkEntry(
            diskon_row,
            placeholder_text="0 atau 10%",
            width=145,
            height=32,
            fg_color="#1E293B",
            border_color="#334155",
            font=ctk.CTkFont(size=13)
        )
        self.entry_diskon.pack(side="right")
        self.entry_diskon.bind("<KeyRelease>", lambda e: self.perbarui_kalkulasi_bayar())

        total_row = ctk.CTkFrame(pay_panel, fg_color="transparent")
        total_row.pack(fill="x", padx=15, pady=(6, 4))
        ctk.CTkLabel(total_row, text="TOTAL BAYAR", font=ctk.CTkFont(size=14, weight="bold"), text_color="#94A3B8").pack(side="left")
        self.lbl_total = ctk.CTkLabel(total_row, text="Rp 0", font=ctk.CTkFont(size=22, weight="bold"), text_color="#38BDF8")
        self.lbl_total.pack(side="right")

        tunai_row = ctk.CTkFrame(pay_panel, fg_color="transparent")
        tunai_row.pack(fill="x", padx=15, pady=4)
        ctk.CTkLabel(tunai_row, text="Uang Tunai (Rp):", font=ctk.CTkFont(size=13), text_color="#E2E8F0").pack(side="left")
        self.entry_tunai = ctk.CTkEntry(
            tunai_row,
            placeholder_text="Masukkan nominal...",
            width=170,
            height=34,
            fg_color="#1E293B",
            border_color="#334155",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.entry_tunai.pack(side="right")
        self.entry_tunai.bind("<KeyRelease>", lambda e: self.hitung_kembalian())

        kembali_row = ctk.CTkFrame(pay_panel, fg_color="transparent")
        kembali_row.pack(fill="x", padx=15, pady=(4, 10))
        ctk.CTkLabel(kembali_row, text="Kembalian:", font=ctk.CTkFont(size=13), text_color="#94A3B8").pack(side="left")
        self.lbl_kembalian = ctk.CTkLabel(kembali_row, text="Rp 0", font=ctk.CTkFont(size=15, weight="bold"), text_color="#4ADE80")
        self.lbl_kembalian.pack(side="right")

        btn_group = ctk.CTkFrame(pay_panel, fg_color="transparent")
        btn_group.pack(fill="x", padx=15, pady=(0, 14))
        btn_group.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkButton(
            btn_group,
            text="💵 BAYAR TUNAI & STRUK",
            height=42,
            fg_color="#16A34A",
            hover_color="#15803D",
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self.proses_bayar_tunai
        ).grid(row=0, column=0, sticky="ew", padx=(0, 5))

        ctk.CTkButton(
            btn_group,
            text="📱 BAYAR VIA QRIS",
            height=42,
            fg_color="#2563EB",
            hover_color="#1D4ED8",
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self.buka_jendela_qris
        ).grid(row=0, column=1, sticky="ew", padx=(5, 0))

        self.render_keranjang()

    # =========================================================================
    # 3. SCAN BARCODE USB / SKU CEPAT
    # =========================================================================
    def proses_scan_sku(self, event=None):
        kode = self.entry_scan.get().strip().upper()
        if not kode:
            return

        produk_db = ambil_semua_produk()
        cocok = next((p for p in produk_db if p["sku"].upper() == kode), None)

        if not cocok:
            messagebox.showwarning("SKU Tidak Ditemukan", f"Produk dengan SKU '{kode}' tidak ditemukan.")
        elif cocok["stok"] <= 0:
            messagebox.showwarning("Stok Habis", f"Stok {cocok['nama']} ({kode}) sedang habis.")
        else:
            self.tambah_ke_keranjang(cocok)

        self.entry_scan.delete(0, "end")

    # =========================================================================
    # 4. TAMBAH, EDIT & MANAJEMEN STOK PRODUK SEPATU (+ GAMBAR PRODUK)
    # =========================================================================
    def buka_jendela_tambah_produk(self):
        win = ctk.CTkToplevel(self)
        win.title("Tambah Sepatu Baru - PSTORE")
        win.geometry("430x540")
        win.grab_set()
        win.configure(fg_color="#1E293B")

        ctk.CTkLabel(win, text="👟 TAMBAH SEPATU BARU", font=ctk.CTkFont(size=18, weight="bold"), text_color="#38BDF8").pack(pady=(18, 12))

        existing = ambil_semua_produk()
        default_sku = f"PST-{len(existing) + 1:03d}"

        entry_sku = ctk.CTkEntry(win, placeholder_text="Kode SKU (cth: PST-013)", width=340, height=36, fg_color="#0F172A")
        entry_sku.insert(0, default_sku)
        entry_sku.pack(pady=5)

        entry_nama = ctk.CTkEntry(win, placeholder_text="Nama Sepatu", width=340, height=36, fg_color="#0F172A")
        entry_nama.pack(pady=5)

        entry_ukuran = ctk.CTkEntry(win, placeholder_text="Ukuran / Size (cth: 42)", width=340, height=36, fg_color="#0F172A")
        entry_ukuran.pack(pady=5)

        entry_harga = ctk.CTkEntry(win, placeholder_text="Harga Satuan (angka saja)", width=340, height=36, fg_color="#0F172A")
        entry_harga.pack(pady=5)

        entry_stok = ctk.CTkEntry(win, placeholder_text="Jumlah Stok Awal", width=340, height=36, fg_color="#0F172A")
        entry_stok.pack(pady=5)

        selected_img_path = {"path": ""}
        lbl_img_status = ctk.CTkLabel(win, text="Gambar: Belum dipilih (pakai ilustrasi default)", font=ctk.CTkFont(size=11), text_color="#94A3B8", wraplength=340)
        lbl_img_status.pack(pady=(6, 4))

        def pilih_gambar():
            path = filedialog.askopenfilename(
                title="Pilih Gambar Sepatu",
                filetypes=[("Gambar Sepatu", "*.png *.jpg *.jpeg *.webp")]
            )
            if path:
                selected_img_path["path"] = path
                lbl_img_status.configure(text=f"Gambar: {os.path.basename(path)}", text_color="#4ADE80")

        ctk.CTkButton(
            win,
            text="🖼️ Pilih Gambar Produk",
            width=200,
            height=34,
            fg_color="#334155",
            hover_color="#475569",
            command=pilih_gambar
        ).pack(pady=4)

        def simpan():
            sku = entry_sku.get().strip().upper()
            nama = entry_nama.get().strip()
            ukuran = entry_ukuran.get().strip()
            harga_str = entry_harga.get().replace(".", "").replace(",", "").strip()
            stok_str = entry_stok.get().strip()

            if not sku or not nama or not ukuran or not harga_str.isdigit() or not stok_str.isdigit():
                messagebox.showerror("Input Tidak Valid", "Pastikan semua kolom terisi benar dan Harga serta Stok berupa angka.")
                return

            try:
                saved_img = simpan_gambar_produk(sku, selected_img_path["path"]) if selected_img_path["path"] else ""
                simpan_produk_baru(sku, nama, ukuran, int(harga_str), int(stok_str), saved_img)
                messagebox.showinfo("Berhasil", f"Sepatu '{nama}' ({sku}) tersimpan permanen!")
                win.destroy()
                self.render_katalog()
            except sqlite3.IntegrityError:
                messagebox.showerror("SKU Duplikat", f"Kode SKU '{sku}' sudah digunakan produk lain.")

        ctk.CTkButton(
            win,
            text="SIMPAN KE DATABASE",
            width=340,
            height=42,
            fg_color="#16A34A",
            hover_color="#15803D",
            font=ctk.CTkFont(weight="bold"),
            command=simpan
        ).pack(pady=14)

    def buka_jendela_edit_produk(self, produk, parent_refresh=None):
        win = ctk.CTkToplevel(self)
        win.title(f"Edit / Restock - {produk['sku']}")
        win.geometry("430x560")
        win.grab_set()
        win.configure(fg_color="#1E293B")

        ctk.CTkLabel(win, text=f"✏️ EDIT & RESTOCK ({produk['sku']})", font=ctk.CTkFont(size=18, weight="bold"), text_color="#38BDF8").pack(pady=(18, 10))

        ctk.CTkLabel(win, text="Nama Sepatu", font=ctk.CTkFont(size=12), text_color="#94A3B8").pack(anchor="w", padx=48)
        entry_nama = ctk.CTkEntry(win, width=334, height=34, fg_color="#0F172A")
        entry_nama.insert(0, produk["nama"])
        entry_nama.pack(pady=(2, 6))

        ctk.CTkLabel(win, text="Ukuran / Size", font=ctk.CTkFont(size=12), text_color="#94A3B8").pack(anchor="w", padx=48)
        entry_ukuran = ctk.CTkEntry(win, width=334, height=34, fg_color="#0F172A")
        entry_ukuran.insert(0, produk["ukuran"])
        entry_ukuran.pack(pady=(2, 6))

        ctk.CTkLabel(win, text="Harga Satuan (Rp)", font=ctk.CTkFont(size=12), text_color="#94A3B8").pack(anchor="w", padx=48)
        entry_harga = ctk.CTkEntry(win, width=334, height=34, fg_color="#0F172A")
        entry_harga.insert(0, str(produk["harga"]))
        entry_harga.pack(pady=(2, 6))

        ctk.CTkLabel(win, text=f"Tambah Stok (Stok Saat Ini: {produk['stok']})", font=ctk.CTkFont(size=12), text_color="#4ADE80").pack(anchor="w", padx=48)
        entry_tambah_stok = ctk.CTkEntry(win, placeholder_text="0", width=334, height=34, fg_color="#0F172A")
        entry_tambah_stok.insert(0, "0")
        entry_tambah_stok.pack(pady=(2, 8))

        selected_img = {"path": produk.get("gambar", "")}
        teks_img_awal = os.path.basename(selected_img["path"]) if selected_img["path"] else "Belum ada gambar"
        lbl_img = ctk.CTkLabel(win, text=f"Gambar: {teks_img_awal}", font=ctk.CTkFont(size=11), text_color="#94A3B8", wraplength=334)
        lbl_img.pack(pady=4)

        def ganti_gambar():
            path = filedialog.askopenfilename(
                title="Pilih Gambar Sepatu",
                filetypes=[("Gambar Sepatu", "*.png *.jpg *.jpeg *.webp")]
            )
            if path:
                selected_img["path"] = path
                lbl_img.configure(text=f"Gambar: {os.path.basename(path)}", text_color="#4ADE80")

        ctk.CTkButton(win, text="🖼️ Ganti Gambar Produk", width=200, height=32, fg_color="#334155", hover_color="#475569", command=ganti_gambar).pack(pady=4)

        def simpan_perubahan():
            nama = entry_nama.get().strip()
            ukuran = entry_ukuran.get().strip()
            harga_str = entry_harga.get().replace(".", "").replace(",", "").strip()
            add_stok_str = entry_tambah_stok.get().strip()

            if not nama or not ukuran or not harga_str.isdigit() or not add_stok_str.isdigit():
                messagebox.showerror("Input Tidak Valid", "Harga dan Tambah Stok harus berupa angka valid.")
                return

            stok_final = produk["stok"] + int(add_stok_str)
            gambar_final = simpan_gambar_produk(produk["sku"], selected_img["path"]) if selected_img["path"] else ""
            update_produk_db(produk["sku"], nama, ukuran, int(harga_str), stok_final, gambar_final)

            if produk["sku"] in self.keranjang:
                updated = {
                    "sku": produk["sku"],
                    "nama": nama,
                    "ukuran": ukuran,
                    "harga": int(harga_str),
                    "stok": stok_final,
                    "gambar": gambar_final
                }
                self.keranjang[produk["sku"]]["data"] = updated
                if self.keranjang[produk["sku"]]["qty"] > stok_final:
                    self.keranjang[produk["sku"]]["qty"] = stok_final
                self.render_keranjang()

            messagebox.showinfo("Tersimpan", f"Data {produk['sku']} diperbarui.\nStok sekarang: {stok_final} pasang.")
            win.destroy()
            self.render_katalog()
            if parent_refresh:
                parent_refresh()

        ctk.CTkButton(
            win,
            text="SIMPAN PERUBAHAN",
            width=334,
            height=42,
            fg_color="#16A34A",
            hover_color="#15803D",
            font=ctk.CTkFont(weight="bold"),
            command=simpan_perubahan
        ).pack(pady=12)

    def buka_jendela_manajemen_stok(self):
        stok_win = ctk.CTkToplevel(self)
        stok_win.title("Manajemen Stok Sepatu - PSTORE")
        stok_win.geometry("820x560")
        stok_win.grab_set()
        stok_win.configure(fg_color="#1E293B")

        ctk.CTkLabel(stok_win, text="📦 MANAJEMEN STOK & KATALOG PSTORE", font=ctk.CTkFont(size=18, weight="bold"), text_color="#38BDF8").pack(pady=(16, 6))
        lbl_info_stok = ctk.CTkLabel(stok_win, text="", font=ctk.CTkFont(size=12, weight="bold"), text_color="#FBBF24")
        lbl_info_stok.pack(pady=(0, 8))

        scroll_stok = ctk.CTkScrollableFrame(stok_win, fg_color="#0F172A", corner_radius=10, width=760, height=390)
        scroll_stok.pack(padx=25, pady=5)

        def muat_stok():
            for w in scroll_stok.winfo_children():
                w.destroy()

            semua = ambil_semua_produk()
            total_pasang = sum(p["stok"] for p in semua)
            menipis = [p for p in semua if p["stok"] <= 5]
            lbl_info_stok.configure(
                text=f"Total Model: {len(semua)}  |  Total Stok Fisik: {total_pasang} pasang  |  Stok Menipis (<=5): {len(menipis)} model"
            )

            for p in semua:
                is_low = p["stok"] <= 5
                bar = ctk.CTkFrame(
                    scroll_stok,
                    fg_color="#1E293B",
                    corner_radius=8,
                    border_width=1 if is_low else 0,
                    border_color="#EF4444" if is_low else "#1E293B"
                )
                bar.pack(fill="x", padx=8, pady=4)

                status_txt = " [STOK MENIPIS]" if is_low else ""
                ctk.CTkLabel(
                    bar,
                    text=f"{p['sku']}  •  {p['nama']} (Sz {p['ukuran']})  •  Rp {p['harga']:,}".replace(",", "."),
                    font=ctk.CTkFont(size=12, weight="bold"),
                    text_color="#F8FAFC"
                ).pack(side="left", padx=12, pady=10)

                ctk.CTkButton(
                    bar,
                    text="Hapus",
                    width=65,
                    height=28,
                    fg_color="#DC2626",
                    hover_color="#B91C1C",
                    font=ctk.CTkFont(size=11, weight="bold"),
                    command=lambda sku_del=p["sku"], nama_del=p["nama"]: hapus_item(sku_del, nama_del)
                ).pack(side="right", padx=(4, 10))

                ctk.CTkButton(
                    bar,
                    text="Edit / Restock",
                    width=100,
                    height=28,
                    fg_color="#2563EB",
                    hover_color="#1D4ED8",
                    font=ctk.CTkFont(size=11, weight="bold"),
                    command=lambda item_p=p: self.buka_jendela_edit_produk(item_p, parent_refresh=muat_stok)
                ).pack(side="right", padx=4)

                stok_color = "#F87171" if is_low else "#4ADE80"
                ctk.CTkLabel(
                    bar,
                    text=f"Stok: {p['stok']}{status_txt}",
                    font=ctk.CTkFont(size=12, weight="bold"),
                    text_color=stok_color
                ).pack(side="right", padx=12)

        def hapus_item(sku_del, nama_del):
            if messagebox.askyesno("Hapus Produk", f"Hapus sepatu '{nama_del}' ({sku_del}) dari database?"):
                hapus_produk_db(sku_del)
                if sku_del in self.keranjang:
                    del self.keranjang[sku_del]
                    self.render_keranjang()
                self.render_katalog()
                muat_stok()

        muat_stok()
        ctk.CTkButton(stok_win, text="Tutup", width=110, height=36, fg_color="#475569", hover_color="#334155", command=stok_win.destroy).pack(pady=12)

    # =========================================================================
    # 5. LOGIKA KATALOG (DENGAN GAMBAR PRODUK), KERANJANG & DISKON
    # =========================================================================
    def render_katalog(self):
        for widget in self.scroll_katalog.winfo_children():
            widget.destroy()
        self._gambar_cache.clear()

        produk_db = ambil_semua_produk()
        keyword = self.search_var.get().lower().strip()
        filtered = [
            p for p in produk_db
            if keyword in p["nama"].lower() or keyword in p["sku"].lower()
        ]

        for idx, item in enumerate(filtered):
            row = idx // 2
            col = idx % 2

            card = ctk.CTkFrame(
                self.scroll_katalog,
                fg_color="#0F172A",
                corner_radius=12,
                border_width=1,
                border_color="#334155"
            )
            card.grid(row=row, column=col, sticky="nsew", padx=6, pady=6)

            # Area Gambar Produk Sepatu
            img_frame = ctk.CTkFrame(card, fg_color="#131C31", corner_radius=8, height=105)
            img_frame.pack(fill="x", padx=10, pady=(10, 4))
            img_frame.pack_propagate(False)

            ctk_img = self.buat_ctk_gambar(item.get("gambar", ""), size=(185, 95))
            if ctk_img:
                ctk.CTkLabel(img_frame, image=ctk_img, text="").place(relx=0.5, rely=0.5, anchor="center")
            else:
                ctk.CTkLabel(
                    img_frame,
                    text=f"👟  {item['sku']}",
                    font=ctk.CTkFont(size=14, weight="bold"),
                    text_color="#64748B"
                ).place(relx=0.5, rely=0.5, anchor="center")

            top_info = ctk.CTkFrame(card, fg_color="transparent")
            top_info.pack(fill="x", padx=12, pady=(4, 2))
            ctk.CTkLabel(top_info, text=item["sku"], font=ctk.CTkFont(size=11, weight="bold"), text_color="#38BDF8").pack(side="left")
            stok_color = "#F87171" if item["stok"] <= 5 else "#94A3B8"
            ctk.CTkLabel(top_info, text=f"Size: {item['ukuran']} | Stok: {item['stok']}", font=ctk.CTkFont(size=11), text_color=stok_color).pack(side="right")

            ctk.CTkLabel(
                card,
                text=item["nama"],
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color="#F8FAFC",
                anchor="w"
            ).pack(fill="x", padx=12, pady=(2, 4))

            bottom_info = ctk.CTkFrame(card, fg_color="transparent")
            bottom_info.pack(fill="x", padx=12, pady=(4, 12))

            ctk.CTkLabel(
                bottom_info,
                text=f"Rp {item['harga']:,}".replace(",", "."),
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color="#4ADE80"
            ).pack(side="left")

            btn_state = "normal" if item["stok"] > 0 else "disabled"
            btn_text = "+ Tambah" if item["stok"] > 0 else "Habis"

            ctk.CTkButton(
                bottom_info,
                text=btn_text,
                width=78,
                height=30,
                corner_radius=8,
                state=btn_state,
                fg_color="#2563EB",
                hover_color="#1D4ED8",
                font=ctk.CTkFont(size=12, weight="bold"),
                command=lambda p=item: self.tambah_ke_keranjang(p)
            ).pack(side="right")

            ctk.CTkButton(
                bottom_info,
                text="Edit",
                width=46,
                height=30,
                corner_radius=8,
                fg_color="#334155",
                hover_color="#475569",
                font=ctk.CTkFont(size=11, weight="bold"),
                command=lambda p=item: self.buka_jendela_edit_produk(p)
            ).pack(side="right", padx=(0, 5))

    def tambah_ke_keranjang(self, produk):
        sku = produk["sku"]
        if sku in self.keranjang:
            if self.keranjang[sku]["qty"] < produk["stok"]:
                self.keranjang[sku]["qty"] += 1
            else:
                messagebox.showwarning("Stok Terbatas", f"Stok {produk['nama']} hanya tersedia {produk['stok']} pasang.")
                return
        else:
            self.keranjang[sku] = {"data": produk, "qty": 1}

        self.render_keranjang()

    def ubah_qty(self, sku, delta):
        if sku in self.keranjang:
            new_qty = self.keranjang[sku]["qty"] + delta
            if new_qty <= 0:
                del self.keranjang[sku]
            elif new_qty <= self.keranjang[sku]["data"]["stok"]:
                self.keranjang[sku]["qty"] = new_qty
            self.render_keranjang()

    def kosongkan_keranjang(self):
        self.keranjang = {}
        self.entry_diskon.delete(0, "end")
        self.entry_tunai.delete(0, "end")
        self.render_keranjang()

    def hitung_subtotal(self):
        return sum(item["data"]["harga"] * item["qty"] for item in self.keranjang.values())

    def hitung_diskon_dan_total(self):
        subtotal = self.hitung_subtotal()
        raw_disc = self.entry_diskon.get().replace(".", "").replace(",", "").strip()
        diskon = 0

        if raw_disc.endswith("%"):
            persen_str = raw_disc[:-1].strip()
            if persen_str.isdigit():
                persen = min(int(persen_str), 100)
                diskon = int(subtotal * persen / 100)
        elif raw_disc.isdigit():
            diskon = min(int(raw_disc), subtotal)

        total = max(subtotal - diskon, 0)
        return subtotal, diskon, total

    def render_keranjang(self):
        for widget in self.scroll_keranjang.winfo_children():
            widget.destroy()

        if not self.keranjang:
            ctk.CTkLabel(
                self.scroll_keranjang,
                text="Keranjang masih kosong.\nKlik '+ Tambah' atau scan SKU sepatu.",
                text_color="#64748B",
                font=ctk.CTkFont(size=13)
            ).pack(pady=65)
        else:
            for sku, item in self.keranjang.items():
                data = item["data"]
                qty = item["qty"]
                subtotal_item = data["harga"] * qty

                row_frame = ctk.CTkFrame(self.scroll_keranjang, fg_color="#1E293B", corner_radius=8)
                row_frame.pack(fill="x", padx=6, pady=4)

                info_col = ctk.CTkFrame(row_frame, fg_color="transparent")
                info_col.pack(side="left", padx=10, pady=8)
                ctk.CTkLabel(info_col, text=f"{data['nama']} (Sz {data['ukuran']})", font=ctk.CTkFont(size=13, weight="bold"), text_color="#F8FAFC", anchor="w").pack(anchor="w")
                ctk.CTkLabel(info_col, text=f"Rp {subtotal_item:,}".replace(",", "."), font=ctk.CTkFont(size=12), text_color="#38BDF8", anchor="w").pack(anchor="w")

                ctrl_col = ctk.CTkFrame(row_frame, fg_color="transparent")
                ctrl_col.pack(side="right", padx=10)

                ctk.CTkButton(ctrl_col, text="-", width=28, height=28, fg_color="#334155", hover_color="#475569", command=lambda s=sku: self.ubah_qty(s, -1)).pack(side="left", padx=2)
                ctk.CTkLabel(ctrl_col, text=str(qty), width=28, font=ctk.CTkFont(size=13, weight="bold")).pack(side="left", padx=2)
                ctk.CTkButton(ctrl_col, text="+", width=28, height=28, fg_color="#2563EB", hover_color="#1D4ED8", command=lambda s=sku: self.ubah_qty(s, 1)).pack(side="left", padx=2)

        self.perbarui_kalkulasi_bayar()

    def perbarui_kalkulasi_bayar(self):
        subtotal, _, total = self.hitung_diskon_dan_total()
        self.lbl_subtotal.configure(text=f"Rp {subtotal:,}".replace(",", "."))
        self.lbl_total.configure(text=f"Rp {total:,}".replace(",", "."))
        self.hitung_kembalian()

    def hitung_kembalian(self):
        _, _, total = self.hitung_diskon_dan_total()
        raw_tunai = self.entry_tunai.get().replace(".", "").replace(",", "").strip()
        if raw_tunai.isdigit():
            tunai = int(raw_tunai)
            kembali = tunai - total
            if kembali >= 0:
                self.lbl_kembalian.configure(text=f"Rp {kembali:,}".replace(",", "."), text_color="#4ADE80")
            else:
                self.lbl_kembalian.configure(text=f"Kurang Rp {abs(kembali):,}".replace(",", "."), text_color="#F87171")
        else:
            self.lbl_kembalian.configure(text="Rp 0", text_color="#4ADE80")

    # =========================================================================
    # 6. MODUL TERPISAH: PEMBAYARAN TUNAI & QRIS
    # =========================================================================
    def proses_bayar_tunai(self):
        _, _, total = self.hitung_diskon_dan_total()
        if not self.keranjang:
            messagebox.showwarning("Keranjang Kosong", "Pilih minimal 1 sepatu terlebih dahulu.")
            return

        raw_tunai = self.entry_tunai.get().replace(".", "").replace(",", "").strip()
        if not raw_tunai.isdigit() or int(raw_tunai) < total:
            messagebox.showerror("Pembayaran Kurang", "Nominal uang tunai kurang dari total bayar!")
            return

        tunai = int(raw_tunai)
        kembalian = tunai - total
        self.selesaikan_transaksi(metode="TUNAI", bayar=tunai, kembalian=kembalian)

    def buka_jendela_qris(self):
        _, _, total = self.hitung_diskon_dan_total()
        if not self.keranjang:
            messagebox.showwarning("Keranjang Kosong", "Pilih minimal 1 sepatu terlebih dahulu.")
            return

        qris_win = ctk.CTkToplevel(self)
        qris_win.title("Pembayaran QRIS - PSTORE")
        qris_win.geometry("380x500")
        qris_win.grab_set()
        qris_win.configure(fg_color="#1E293B")

        ctk.CTkLabel(qris_win, text="QRIS PSTORE OFFICIAL", font=ctk.CTkFont(size=20, weight="bold"), text_color="#38BDF8").pack(pady=(20, 5))
        ctk.CTkLabel(qris_win, text="Scan menggunakan GoPay, OVO, DANA, ShopeePay, atau M-Banking", font=ctk.CTkFont(size=11), text_color="#94A3B8", wraplength=320).pack()

        no_ref = f"PSTORE-{random.randint(100000, 999999)}"
        qr_payload = f"00020101021226580014ID.CO.PSTORE.WWW0118936009140000000000520456615303360540{total}5802ID5906PSTORE6007JAKARTA62100506{no_ref}6304"
        qr_img = qrcode.make(qr_payload).resize((230, 230))
        qr_path = os.path.join(ASSETS_DIR, "qris_active.png")
        qr_img.save(qr_path)

        ctk_qr = ctk.CTkImage(light_image=Image.open(qr_path), dark_image=Image.open(qr_path), size=(230, 230))
        qr_box = ctk.CTkFrame(qris_win, fg_color="white", corner_radius=12, width=250, height=250)
        qr_box.pack(pady=15)
        qr_box.pack_propagate(False)
        ctk.CTkLabel(qr_box, image=ctk_qr, text="").place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(qris_win, text=f"Total Tagihan: Rp {total:,}".replace(",", "."), font=ctk.CTkFont(size=18, weight="bold"), text_color="#4ADE80").pack(pady=(0, 15))

        ctk.CTkButton(
            qris_win,
            text="✅ KONFIRMASI PEMBAYARAN DITERIMA",
            width=300,
            height=42,
            fg_color="#16A34A",
            hover_color="#15803D",
            font=ctk.CTkFont(weight="bold"),
            command=lambda: [qris_win.destroy(), self.selesaikan_transaksi(metode="QRIS", bayar=total, kembalian=0)]
        ).pack()

    # =========================================================================
    # 7. SIMPAN TRANSAKSI & MODUL STRUK PEMBAYARAN TERPISAH
    # =========================================================================
    def selesaikan_transaksi(self, metode, bayar, kembalian):
        now = datetime.datetime.now()
        waktu_tampil = now.strftime("%d/%m/%Y %H:%M:%S")
        tanggal_db = now.strftime("%Y-%m-%d %H:%M:%S")
        no_struk = f"INV-{now.strftime('%Y%m%d%H%M%S')}"
        subtotal, diskon, total = self.hitung_diskon_dan_total()

        ringkasan_parts = []
        garis = "=" * 42
        garis_tipis = "-" * 42
        teks_struk = [
            garis,
            "             👟 PSTORE 👟",
            "        OFFICIAL FOOTWEAR STORE",
            "    Jl. Merdeka Raya No. 88, Indonesia",
            garis,
            f"No. Struk : {no_struk}",
            f"Waktu     : {waktu_tampil}",
            f"Kasir     : {self.current_user.upper()}",
            f"Metode    : {metode}",
            garis_tipis,
        ]

        for sku, item in self.keranjang.items():
            nama = item["data"]["nama"]
            sz = item["data"]["ukuran"]
            qty = item["qty"]
            harga = item["data"]["harga"]
            sub = harga * qty

            kurangi_stok_db(sku, qty)
            ringkasan_parts.append(f"{nama} (Sz {sz}) x{qty}")

            teks_struk.append(f"{nama} (Sz {sz})")
            teks_struk.append(f"  {qty} x Rp {harga:,} = Rp {sub:,}".replace(",", "."))

        teks_struk.extend([
            garis_tipis,
            f"SUBTOTAL      : Rp {subtotal:,}".replace(",", "."),
            f"DISKON        : Rp {diskon:,}".replace(",", "."),
            f"TOTAL BAYAR   : Rp {total:,}".replace(",", "."),
            f"BAYAR ({metode})  : Rp {bayar:,}".replace(",", "."),
            f"KEMBALIAN     : Rp {kembalian:,}".replace(",", "."),
            garis,
            "   Terima Kasih Telah Berbelanja di",
            "              PSTORE!",
            garis
        ])

        hasil_struk = "\n".join(teks_struk)

        simpan_transaksi_db(
            no_struk=no_struk,
            tanggal=tanggal_db,
            kasir=self.current_user.upper(),
            metode=metode,
            subtotal=subtotal,
            diskon=diskon,
            total=total,
            bayar=bayar,
            kembalian=kembalian,
            ringkasan_item=", ".join(ringkasan_parts),
            isi_struk=hasil_struk
        )

        self.kosongkan_keranjang()
        self.render_katalog()
        self.buka_jendela_struk(no_struk, hasil_struk)

    def buka_jendela_struk(self, no_struk, isi_struk):
        struk_win = ctk.CTkToplevel(self)
        struk_win.title(f"Struk Pembayaran - {no_struk}")
        struk_win.geometry("460x590")
        struk_win.grab_set()
        struk_win.configure(fg_color="#1E293B")

        ctk.CTkLabel(struk_win, text="🧾 STRUK PEMBAYARAN RESMI", font=ctk.CTkFont(size=18, weight="bold"), text_color="#38BDF8").pack(pady=(15, 10))

        textbox = ctk.CTkTextbox(
            struk_win,
            width=405,
            height=410,
            fg_color="#F8FAFC",
            text_color="#0F172A",
            font=ctk.CTkFont(family="Consolas", size=12)
        )
        textbox.pack(padx=20, pady=5)
        textbox.insert("1.0", isi_struk)
        textbox.configure(state="disabled")

        def tulis_file_struk():
            file_path = os.path.join(ASSETS_DIR, f"{no_struk}.txt")
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(isi_struk)
            return file_path

        def simpan_file_struk():
            path = tulis_file_struk()
            messagebox.showinfo("Tersimpan", f"Struk berhasil disimpan ke:\n{os.path.abspath(path)}")

        def cetak_printer():
            path = os.path.abspath(tulis_file_struk())
            sistem = platform.system()
            try:
                if sistem == "Windows":
                    os.startfile(path, "print")
                else:
                    subprocess.run(["lp", path], check=True)
                messagebox.showinfo("Dikirim ke Printer", f"Perintah cetak dikirim:\n{path}")
            except Exception as err:
                messagebox.showwarning(
                    "Printer Belum Terdeteksi",
                    f"File struk tetap tersimpan di:\n{path}\n\nDetail: {err}"
                )

        btn_row = ctk.CTkFrame(struk_win, fg_color="transparent")
        btn_row.pack(pady=15)

        ctk.CTkButton(btn_row, text="🖨️ Cetak Printer", fg_color="#16A34A", hover_color="#15803D", font=ctk.CTkFont(weight="bold"), command=cetak_printer).pack(side="left", padx=5)
        ctk.CTkButton(btn_row, text="💾 Simpan .TXT", fg_color="#2563EB", hover_color="#1D4ED8", command=simpan_file_struk).pack(side="left", padx=5)
        ctk.CTkButton(btn_row, text="Tutup", fg_color="#475569", hover_color="#334155", width=80, command=struk_win.destroy).pack(side="left", padx=5)

    # =========================================================================
    # 8. MODUL TERPISAH: GENERATOR BARCODE PRODUK SEPATU
    # =========================================================================
    def buka_jendela_barcode(self):
        produk_db = ambil_semua_produk()
        if not produk_db:
            messagebox.showinfo("Kosong", "Belum ada produk di database.")
            return

        bc_win = ctk.CTkToplevel(self)
        bc_win.title("Cetak Barcode Label Sepatu - PSTORE")
        bc_win.geometry("460x480")
        bc_win.grab_set()
        bc_win.configure(fg_color="#1E293B")

        ctk.CTkLabel(bc_win, text="🏷️ GENERATOR BARCODE PRODUK", font=ctk.CTkFont(size=18, weight="bold"), text_color="#38BDF8").pack(pady=(20, 10))

        pilihan_list = [f"{p['sku']} - {p['nama']} (Sz {p['ukuran']})" for p in produk_db]
        combo_produk = ctk.CTkComboBox(bc_win, values=pilihan_list, width=360, height=38)
        combo_produk.pack(pady=10)
        combo_produk.set(pilihan_list[0])

        preview_box = ctk.CTkFrame(bc_win, fg_color="white", corner_radius=12, width=360, height=210)
        preview_box.pack(pady=15)
        preview_box.pack_propagate(False)

        lbl_bc_img = ctk.CTkLabel(preview_box, text="Klik 'Generate Barcode' untuk melihat label", text_color="#334155")
        lbl_bc_img.place(relx=0.5, rely=0.5, anchor="center")

        def generate_bc():
            selected = combo_produk.get()
            sku_kode = selected.split(" - ")[0].strip()
            produk_obj = next((p for p in produk_db if p["sku"] == sku_kode), None)

            code128 = barcode.get_barcode_class("code128")
            bc_obj = code128(sku_kode, writer=ImageWriter())
            raw_path = os.path.join(ASSETS_DIR, f"barcode_{sku_kode}")
            saved_file = bc_obj.save(raw_path)

            img = Image.open(saved_file).resize((320, 140))
            ctk_bc = ctk.CTkImage(light_image=img, dark_image=img, size=(320, 140))
            lbl_bc_img.configure(image=ctk_bc, text="")

            if produk_obj:
                messagebox.showinfo(
                    "Barcode Siap Cetak",
                    f"Label Barcode PSTORE berhasil dibuat!\n\nProduk: {produk_obj['nama']}\nHarga: Rp {produk_obj['harga']:,}\nFile: {os.path.abspath(saved_file)}"
                )

        ctk.CTkButton(
            bc_win,
            text="🖨️ GENERATE & SIMPAN BARCODE",
            width=260,
            height=42,
            fg_color="#16A34A",
            hover_color="#15803D",
            font=ctk.CTkFont(weight="bold"),
            command=generate_bc
        ).pack(pady=10)

    # =========================================================================
    # 9. MODUL LAPORAN, REKAP TUNAI/QRIS, RIWAYAT & EXPORT CSV / EXCEL
    # =========================================================================
    def buka_jendela_laporan(self):
        rep_win = ctk.CTkToplevel(self)
        rep_win.title("Laporan & Tutup Kasir - PSTORE")
        rep_win.geometry("840x610")
        rep_win.grab_set()
        rep_win.configure(fg_color="#1E293B")

        ctk.CTkLabel(rep_win, text="📊 LAPORAN & REKAP TUTUP KASIR PSTORE", font=ctk.CTkFont(size=18, weight="bold"), text_color="#38BDF8").pack(pady=(16, 8))

        filter_bar = ctk.CTkFrame(rep_win, fg_color="transparent")
        filter_bar.pack(fill="x", padx=25, pady=(0, 6))

        mode_var = ctk.StringVar(value="hari_ini")
        search_rep_var = ctk.StringVar()

        lbl_ringkasan = ctk.CTkLabel(rep_win, text="", font=ctk.CTkFont(size=13, weight="bold"), text_color="#4ADE80")
        lbl_ringkasan.pack(pady=(0, 8))

        scroll_rep = ctk.CTkScrollableFrame(rep_win, fg_color="#0F172A", corner_radius=10, width=780, height=320)
        scroll_rep.pack(padx=25, pady=5)

        current_rows = []

        def muat_data(*args):
            nonlocal current_rows
            for w in scroll_rep.winfo_children():
                w.destroy()

            current_rows = ambil_transaksi_filter(mode=mode_var.get(), keyword=search_rep_var.get())
            total_tunai = sum(r[6] for r in current_rows if r[3] == "TUNAI")
            total_qris = sum(r[6] for r in current_rows if r[3] == "QRIS")
            total_omzet = total_tunai + total_qris

            lbl_ringkasan.configure(
                text=(
                    f"Transaksi: {len(current_rows)}  |  "
                    f"Tunai: Rp {total_tunai:,}  |  "
                    f"QRIS: Rp {total_qris:,}  |  "
                    f"Total Omzet: Rp {total_omzet:,}"
                ).replace(",", ".")
            )

            if not current_rows:
                ctk.CTkLabel(scroll_rep, text="Tidak ada transaksi ditemukan.", text_color="#94A3B8").pack(pady=90)
                return

            for r in current_rows:
                no_struk, tgl, kasir, metode, _, disc_t, total, _, _, ringkasan, isi_struk = r
                item_card = ctk.CTkFrame(scroll_rep, fg_color="#1E293B", corner_radius=8)
                item_card.pack(fill="x", padx=8, pady=5)

                top = ctk.CTkFrame(item_card, fg_color="transparent")
                top.pack(fill="x", padx=12, pady=(8, 2))
                ctk.CTkLabel(top, text=f"{no_struk}  •  {tgl}  •  Kasir: {kasir}  •  [{metode}]", font=ctk.CTkFont(size=12, weight="bold"), text_color="#38BDF8").pack(side="left")

                ctk.CTkButton(
                    top,
                    text="🧾 Struk",
                    width=70,
                    height=26,
                    fg_color="#2563EB",
                    hover_color="#1D4ED8",
                    font=ctk.CTkFont(size=11, weight="bold"),
                    command=lambda ns=no_struk, st=isi_struk, rk=ringkasan, tg=tgl, ks=kasir, mt=metode, tt=total: self.buka_jendela_struk(
                        ns,
                        st if st else f"No. Struk: {ns}\nTanggal: {tg}\nKasir: {ks}\nMetode: {mt}\nItem: {rk}\nTotal: Rp {tt:,}"
                    )
                ).pack(side="right", padx=(8, 0))

                info_harga = f"Rp {total:,}".replace(",", ".")
                if disc_t and disc_t > 0:
                    info_harga += f" (Diskon Rp {disc_t:,})".replace(",", ".")

                ctk.CTkLabel(top, text=info_harga, font=ctk.CTkFont(size=13, weight="bold"), text_color="#4ADE80").pack(side="right")

                ctk.CTkLabel(item_card, text=f"Item: {ringkasan}", font=ctk.CTkFont(size=12), text_color="#CBD5E1", anchor="w").pack(fill="x", padx=12, pady=(0, 8))

        ctk.CTkRadioButton(filter_bar, text="Hari Ini", variable=mode_var, value="hari_ini", command=muat_data).pack(side="left", padx=(0, 12))
        ctk.CTkRadioButton(filter_bar, text="Semua Tanggal", variable=mode_var, value="semua", command=muat_data).pack(side="left", padx=(0, 20))

        search_rep_var.trace_add("write", muat_data)
        ctk.CTkEntry(
            filter_bar,
            placeholder_text="🔍 Cari No. Struk / Sepatu / Kasir...",
            textvariable=search_rep_var,
            width=280,
            height=34,
            fg_color="#0F172A",
            border_color="#334155"
        ).pack(side="right")

        def export_csv():
            if not current_rows:
                messagebox.showwarning("Kosong", "Tidak ada data transaksi untuk di-export.")
                return

            tag = "HariIni" if mode_var.get() == "hari_ini" else "Semua"
            default_name = f"Laporan_PSTORE_{tag}_{datetime.datetime.now().strftime('%Y%m%d')}.csv"
            filepath = filedialog.asksaveasfilename(
                initialdir=ASSETS_DIR,
                initialfile=default_name,
                defaultextension=".csv",
                filetypes=[("CSV / Excel File", "*.csv")]
            )
            if not filepath:
                return

            with open(filepath, mode="w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f, delimiter=";")
                writer.writerow(["No Struk", "Tanggal", "Kasir", "Metode Bayar", "Item Terjual", "Subtotal (Rp)", "Diskon (Rp)", "Total (Rp)"])
                for r in current_rows:
                    writer.writerow([r[0], r[1], r[2], r[3], r[9], r[4], r[5], r[6]])

            messagebox.showinfo("Export Berhasil", f"Laporan berhasil disimpan:\n{filepath}")

        btn_bar = ctk.CTkFrame(rep_win, fg_color="transparent")
        btn_bar.pack(pady=14)

        ctk.CTkButton(
            btn_bar,
            text="📥 EXPORT KE EXCEL / CSV",
            width=210,
            height=40,
            fg_color="#16A34A",
            hover_color="#15803D",
            font=ctk.CTkFont(weight="bold"),
            command=export_csv
        ).pack(side="left", padx=10)

        ctk.CTkButton(
            btn_bar,
            text="Tutup",
            width=100,
            height=40,
            fg_color="#475569",
            hover_color="#334155",
            command=rep_win.destroy
        ).pack(side="left", padx=10)

        muat_data()

    # =========================================================================
    # 10. MODUL KELOLA AKUN KASIR (KHUSUS ADMIN)
    # =========================================================================
    def buka_jendela_akun_kasir(self):
        acc_win = ctk.CTkToplevel(self)
        acc_win.title("Kelola Akun Kasir - PSTORE")
        acc_win.geometry("500x480")
        acc_win.grab_set()
        acc_win.configure(fg_color="#1E293B")

        ctk.CTkLabel(acc_win, text="👤 KELOLA AKUN KASIR PSTORE", font=ctk.CTkFont(size=18, weight="bold"), text_color="#38BDF8").pack(pady=(18, 12))

        form_row = ctk.CTkFrame(acc_win, fg_color="#0F172A", corner_radius=10)
        form_row.pack(fill="x", padx=25, pady=(0, 12))

        entry_new_user = ctk.CTkEntry(form_row, placeholder_text="Username baru", width=155, height=34, fg_color="#1E293B")
        entry_new_user.pack(side="left", padx=(10, 6), pady=10)

        entry_new_pass = ctk.CTkEntry(form_row, placeholder_text="Password", width=145, height=34, fg_color="#1E293B")
        entry_new_pass.pack(side="left", padx=6, pady=10)

        combo_role = ctk.CTkComboBox(form_row, values=["KASIR", "ADMIN"], width=95, height=34)
        combo_role.set("KASIR")
        combo_role.pack(side="left", padx=6, pady=10)

        scroll_acc = ctk.CTkScrollableFrame(acc_win, fg_color="#0F172A", corner_radius=10, width=440, height=220)
        scroll_acc.pack(padx=25, pady=5)

        def muat_akun():
            for w in scroll_acc.winfo_children():
                w.destroy()

            for u in ambil_semua_pengguna():
                row = ctk.CTkFrame(scroll_acc, fg_color="#1E293B", corner_radius=8)
                row.pack(fill="x", padx=6, pady=4)

                ctk.CTkLabel(row, text=f"{u['username']}  [{u['role']}]", font=ctk.CTkFont(size=13, weight="bold"), text_color="#F8FAFC").pack(side="left", padx=12, pady=8)

                if u["username"] != self.current_user:
                    ctk.CTkButton(
                        row,
                        text="Hapus",
                        width=65,
                        height=26,
                        fg_color="#DC2626",
                        hover_color="#B91C1C",
                        font=ctk.CTkFont(size=11, weight="bold"),
                        command=lambda uname=u["username"]: hapus_acc(uname)
                    ).pack(side="right", padx=10)

        def tambah_acc():
            u_baru = entry_new_user.get().strip()
            p_baru = entry_new_pass.get().strip()
            r_baru = combo_role.get()
            if not u_baru or not p_baru:
                messagebox.showwarning("Input Kosong", "Isi username dan password baru.")
                return
            try:
                tambah_pengguna_db(u_baru, p_baru, r_baru)
                entry_new_user.delete(0, "end")
                entry_new_pass.delete(0, "end")
                muat_akun()
                messagebox.showinfo("Berhasil", f"Akun '{u_baru}' ({r_baru}) ditambahkan.")
            except sqlite3.IntegrityError:
                messagebox.showerror("Duplikat", f"Username '{u_baru}' sudah ada.")

        def hapus_acc(uname):
            if messagebox.askyesno("Hapus Akun", f"Hapus akun '{uname}'?"):
                hapus_pengguna_db(uname)
                muat_akun()

        ctk.CTkButton(acc_win, text="+ Tambah Akun", width=180, height=36, fg_color="#16A34A", hover_color="#15803D", font=ctk.CTkFont(weight="bold"), command=tambah_acc).pack(pady=(4, 10))
        muat_akun()
        ctk.CTkButton(acc_win, text="Tutup", width=100, height=34, fg_color="#475569", hover_color="#334155", command=acc_win.destroy).pack(pady=(6, 12))

    def proses_logout(self):
        if messagebox.askyesno("Konfirmasi Logout", "Keluar dari sesi kasir PSTORE?"):
            self.current_user = None
            self.current_role = None
            self.keranjang = {}
            self.tampilkan_halaman_login()


if __name__ == "__main__":
    app = PStoreApp()
    app.mainloop()