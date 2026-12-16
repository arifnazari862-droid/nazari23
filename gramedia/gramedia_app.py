"""
=====================================================================
 GRAMEDIA.COM - Simulasi Toko Buku Online (Python Tkinter GUI)
=====================================================================
 Kuis Praktek: program contoh yang meniru tampilan & alur belanja
 situs https://www.gramedia.com/

 Fitur:
   - Top bar (Promo, Toko Kami, Hubungi Kami) + header + pencarian
   - Banner promo otomatis berganti (12.12 Year End Sale, dll)
   - Kategori pilihan (Bags, New Arrival, Sport, English Books, ...)
   - Section: Year End Sale, Buku Terlaris, Rekomendasi Brand Pilihan
   - Kartu produk: harga coret, badge diskon, rating, jumlah terjual
   - Detail produk, keranjang, voucher, checkout (alamat, kurir,
     metode pembayaran), halaman sukses + pelacakan status pesanan
   - Sistem akun: Registrasi, Login, Logout (kata sandi di-hash, disimpan
     di gramedia_users.json). Akun demo: demo@gramedia.com / demo123
   - Sampul gambar unik untuk setiap buku & produk, logo modern
   - Riwayat pesanan per akun, footer seperti situs asli

 Cara menjalankan:
     python gramedia_app.py
 (hanya memakai library bawaan Python: tkinter, tidak perlu install)
=====================================================================
"""

import datetime
import hashlib
import hmac
import json
import os
import random
import re
import sys
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter import font as tkfont

# ----------------------------------------------------------------- TEMA
BLUE = "#0060AF"
DARK = "#0B3C6D"
ORANGE = "#F7941D"
RED = "#E53935"
GREEN = "#16A34A"
BG = "#F3F5F9"
WHITE = "#FFFFFF"
TEXT = "#1F2937"
MUTED = "#6B7280"
BORDER = "#E5E7EB"
FONT = "Segoe UI" if sys.platform.startswith("win") else "Helvetica"
CONTENT_W = 1100


# -------------------------------------------------------------- HELPER
def rupiah(n):
    return "Rp" + f"{int(n):,}".replace(",", ".")


def _rgb(h):
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def shade(h, f):
    r, g, b = _rgb(h)
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(c * f))) for c in (r, g, b))


def mix(c1, c2, t):
    a, b = _rgb(c1), _rgb(c2)
    return "#%02x%02x%02x" % tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def sold_text(n):
    if n <= 0:
        return ""
    if n >= 1000:
        return f"{n // 1000}rb+ terjual"
    if n >= 100:
        return f"{n}+ terjual"
    return f"{n} terjual"


def button(parent, text, cmd, bg=BLUE, fg="white", size=10, padx=18, pady=8, hover=None):
    b = tk.Label(parent, text=text, bg=bg, fg=fg, font=(FONT, size, "bold"),
                 padx=padx, pady=pady, cursor="hand2")
    hv = hover or shade(bg, 0.88)
    b.bind("<Enter>", lambda e: b.config(bg=hv))
    b.bind("<Leave>", lambda e: b.config(bg=bg))
    b.bind("<Button-1>", lambda e: cmd())
    return b


def bind_tree(w, fn):
    w.bind("<Button-1>", lambda e: fn())
    for c in w.winfo_children():
        bind_tree(c, fn)



# ------------------------------------------------------------- AKUN
USERS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gramedia_users.json")


def hash_pw(pw, salt=None):
    salt = salt or os.urandom(8).hex()
    h = hashlib.pbkdf2_hmac("sha256", pw.encode("utf-8"), salt.encode(), 60000).hex()
    return f"{salt}${h}"


def check_pw(pw, stored):
    try:
        salt = stored.split("$", 1)[0]
        return hmac.compare_digest(hash_pw(pw, salt), stored)
    except Exception:
        return False


def load_accounts():
    try:
        with open(USERS_FILE, encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict) and data:
            return data
    except Exception:
        pass
    data = {"demo@gramedia.com": {"name": "Demo User", "pw": hash_pw("demo123")}}
    save_accounts(data)
    return data


def save_accounts(data):
    try:
        with open(USERS_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except OSError:
        pass


def pw_strength(pw):
    return sum([len(pw) >= 6, len(pw) >= 10,
                bool(re.search(r"[A-Za-z]", pw)) and bool(re.search(r"\d", pw)),
                bool(re.search(r"[^A-Za-z0-9]", pw))])


# ---------------------------------------------------------------- DATA
# (nama, brand, kategori, harga, harga_asli, terjual, rating, jenis, section)
RAW = [
    ("Kukiko Keychain Plush Corn Yx25815", "Gramedia", "Mainan", 24500, 49000, 7, None, "non", "sale"),
    ("Eversac Backpack Junio Omega Navy Army Khaki", "Eversac", "Tas", 171600, 429000, 5, None, "non", "sale"),
    ("Kukiko Keychain Plush Flower Bear White", "Gramedia", "Mainan", 29950, 59900, 5, None, "non", "sale"),
    ("Piknik Backpack Capetown Grey", "Piknik", "Tas", 189500, 379000, 8, None, "non", "sale"),
    ("Kukiko Keychain Plush Fries Yx23722", "Gramedia", "Mainan", 29950, 59900, 3, None, "non", "sale"),
    ("Eversac Backpack X Pakai Lagi", "Eversac", "Tas", 175600, 439000, 5, None, "non", "sale"),
    ("Eversac Backpack Junio Sigma Navy Army Khaki", "Eversac", "Tas", 171600, 429000, 1, None, "non", "sale"),
    ("Eversac Office Nero Backpack Primo", "Eversac", "Tas", 159600, 399000, 2, None, "non", "sale"),
    ("Kukiko Keychain Plush Fried Chiken", "Gramedia", "Mainan", 29950, 59900, 1, None, "non", "sale"),
    ("Kukiko Keychain Plush Furry Cat Light Green", "Gramedia", "Mainan", 34500, 69000, 2, None, "non", "sale"),

    ("Petualangan Tintin: Di Tanah Sovyet", "Herge", "Buku", 81750, 109000, 400, 5.0, "book", "book"),
    ("Petualangan Tintin: Cerutu Sang Firaun", "Herge", "Buku", 74250, 99000, 100, 5.0, "book", "book"),
    ("Petualangan Tintin: Tintin Di Congo", "Herge", "Buku", 74250, 99000, 200, 5.0, "book", "book"),
    ("Petualangan Tintin: Harta Karun Rackham Merah", "Herge", "Buku", 74250, 99000, 200, 4.9, "book", "book"),
    ("Petualangan Tintin: Tintin & Picaros", "Herge", "Buku", 74250, 99000, 500, 5.0, "book", "book"),
    ("Petualangan Tintin: Pulau Hitam", "Herge", "Buku", 74250, 99000, 100, 4.9, "book", "book"),
    ("Petualangan Tintin: Tintin Di Negeri Emas Hitam", "Herge", "Buku", 74250, 99000, 200, 5.0, "book", "book"),
    ("Petualangan Tintin: Tintin di Amerika", "Herge", "Buku", 74250, 99000, 100, 5.0, "book", "book"),
    ("Petualangan Tintin: Si Kuping Belah", "Herge", "Buku", 74250, 99000, 200, 4.8, "book", "book"),
    ("Petualangan Tintin: Kepiting Bercapit Emas", "Herge", "Buku", 74250, 99000, 200, 5.0, "book", "book"),

    ("Gramedia Paper Bag 2 Side M 2025", "Gramedia", "Stationery", 3000, 3000, 10000, 5.0, "non", "brand"),
    ("Gramedia Shopping Bag", "Gramedia", "Tas", 9900, 9900, 200, 5.0, "non", "brand"),
    ("Estudee Origami Paper 50 Sheets 16x16 Nongnoi Pikkumi", "Estudee", "Stationery", 18800, 18800, 1, None, "non", "brand"),
    ("Origami Faber Castell Washi Paper 16x16", "Faber-Castell", "Stationery", 23000, 23000, 3, None, "non", "brand"),
    ("Color Pen Estudee Kurikku Blue 02", "Estudee", "Stationery", 6230, 8900, 70, None, "non", "brand"),
    ("Eversac Shopping Bag Nongnoi Pikkumi", "Eversac", "Tas", 9900, 9900, 80, 5.0, "non", "brand"),
    ("Crayon Faber Hexagonal Oil P48 Unicorn", "Faber-Castell", "Stationery", 194000, 194000, 1, None, "non", "brand"),

    # produk contoh tambahan agar semua kategori terisi
    ("Botol Minum Sport 750 ml Tritan", "Estudee", "Olahraga", 59000, 89000, 40, 4.8, "non", "extra"),
    ("Belajar Python untuk Pemula", "Elex Media", "Teknologi", 89000, 109000, 150, 4.9, "book", "extra"),
    ("The Little Prince (English Edition)", "Penguin", "English Books", 95000, 120000, 60, 4.9, "book", "extra"),
]

PALETTE = ["#0060AF", "#E53935", "#F7941D", "#2E7D32", "#6A1B9A",
           "#00838F", "#AD1457", "#4527A0", "#EF6C00", "#37474F"]
ICONS = {"Tas": "🎒", "Mainan": "🧸", "Stationery": "✏️", "Olahraga": "🏃",
         "Teknologi": "💻", "English Books": "📖", "Buku": "📚"}


MOTIF_KEYS = [("sovyet", "🚂"), ("firaun", "🏺"), ("congo", "🦁"), ("rackham", "⚓"), ("picaros", "🌴"),
              ("pulau hitam", "🏰"), ("emas hitam", "🛢️"), ("amerika", "🤠"), ("kuping", "🗿"),
              ("kepiting", "🦀"), ("python", "🐍"), ("little prince", "👑"), ("corn", "🌽"),
              ("bear", "🐻"), ("fries", "🍟"), ("chiken", "🍗"), ("cat", "🐱"), ("backpack", "🎒"),
              ("paper bag", "🛍️"), ("shopping bag", "🛍️"), ("origami", "🦢"), ("crayon", "🖍️"),
              (" pen", "🖊️"), ("botol", "🧴")]


def pick_motif(name, cat):
    n = name.lower()
    for key, emo in MOTIF_KEYS:
        if key in n:
            return emo
    return ICONS.get(cat, "🛍️")


PRODUCTS = []
for i, r in enumerate(RAW):
    PRODUCTS.append({
        "id": i, "name": r[0], "brand": r[1], "cat": r[2], "price": r[3],
        "orig": r[4], "sold": r[5], "rating": r[6], "kind": r[7], "section": r[8],
        "color": PALETTE[(i * 3 + 1) % len(PALETTE)], "motif": pick_motif(r[0], r[2]),
        "disc": round((1 - r[3] / r[4]) * 100) if r[4] > r[3] else 0,
    })

CATEGORY_TILES = [  # label, emoji, filter
    ("Bags", "🎒", "Tas"), ("New Arrival", "✨", "Buku"), ("Sport", "🏃", "Olahraga"),
    ("English Books", "📖", "English Books"), ("Stationery", "✏️", "Stationery"),
    ("Toys", "🧸", "Mainan"), ("IT", "💻", "Teknologi"), ("Gramedia Digital\n(E-book)", "📱", "DIGITAL"),
]

SLIDES = [
    {"tag": "PROMO AKHIR TAHUN", "title": "12.12 Year End Sale 2026", "sub": "Diskon hingga 60% untuk tas, mainan & alat tulis pilihan.",
     "c1": "#0060AF", "c2": "#0B3C6D", "emoji": "🛍️", "go": "sale"},
    {"tag": "SPECIAL OFFER", "title": "Sonny Angel Cat Christmas Series", "sub": "Koleksi edisi Natal yang lucu, stok terbatas!",
     "c1": "#C62828", "c2": "#8E0000", "emoji": "🎄", "go": "Mainan"},
    {"tag": "AVAILABLE NOW", "title": "Nintendo Switch 2", "sub": "Pre-order sudah tersedia di Gramedia.com.",
     "c1": "#E53935", "c2": "#7F1D1D", "emoji": "🎮", "go": "Teknologi"},
    {"tag": "SPECIAL OFFER", "title": "Hanging Smiski", "sub": "Gantung di mana saja, menyala dalam gelap!",
     "c1": "#2E7D32", "c2": "#14532D", "emoji": "👻", "go": "Mainan"},
    {"tag": "BUKU TERLARIS", "title": "Petualangan Tintin Diskon 25%", "sub": "Koleksi lengkap komik legendaris Herge.",
     "c1": "#F7941D", "c2": "#B45309", "emoji": "📚", "go": "book"},
]

VOUCHERS = {
    "GRAMEDIA10": {"desc": "Diskon 10% (maks. Rp50.000), min. belanja Rp50.000", "type": "pct", "val": 10, "max": 50000, "min": 50000},
    "YEAREND": {"desc": "Potongan Rp15.000, min. belanja Rp100.000", "type": "nom", "val": 15000, "min": 100000},
    "ONGKIRFREE": {"desc": "Gratis ongkir (maks. Rp20.000), min. belanja Rp75.000", "type": "ship", "val": 20000, "min": 75000},
}

SHIPPING = [
    ("JNE Reguler", "Estimasi 2-4 hari", 15000),
    ("J&T Express", "Estimasi 2-3 hari", 18000),
    ("SiCepat BEST", "Estimasi 1-2 hari", 22000),
    ("GoSend Same Day", "Tiba hari ini", 35000),
]

PAYMENTS = [
    ("Virtual Account BCA", "va", "🏦"), ("Virtual Account Mandiri", "va", "🏦"),
    ("GoPay", "qr", "🟢"), ("OVO", "qr", "🟣"), ("QRIS", "qr", "📲"),
    ("Kartu Kredit / Debit", "card", "💳"), ("Alfamart / Indomaret", "store", "🏪"),
]

FOOTER_COLS = [
    ("Produk Gramedia", ["Gramedia Affiliate", "Mitra Gramedia"]),
    ("Informasi Berbelanja", ["Berbelanja", "Pembayaran", "Pengiriman"]),
    ("Tentang Gramedia", ["Tentang Kami", "Toko Kami"]),
    ("Lainnya", ["Blog", "Syarat & Ketentuan", "Kebijakan Privasi", "Hubungi Kami", "Kerja Sama"]),
]


# ------------------------------------------------------------ GAMBAR
def _grad(cv, x0, y0, x1, y1, c1, c2, steps=26):
    """Gradien vertikal (c1 di atas -> c2 di bawah)."""
    sh = (y1 - y0) / steps
    for i in range(steps):
        cv.create_rectangle(x0, y0 + i * sh, x1, y0 + (i + 1) * sh + 1,
                            fill=mix(c1, c2, i / (steps - 1)), outline="")


def draw_logo(cv, cx, cy, r):
    """Logo modern: lingkaran biru bergradien + buku terbuka + pita & kilau oranye."""
    cv.create_oval(cx - r - 9, cy - r - 9, cx + r + 9, cy + r + 9, fill=mix(ORANGE, "#ffffff", 0.35), outline="")
    cv.create_oval(cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4, fill=WHITE, outline="")
    steps = 14
    for i in range(steps):  # gradien radial semu: lapisan oval mengecil & bergeser ke kiri-atas
        t = i / (steps - 1)
        rr = r * (1 - 0.55 * t)
        off = r * 0.2 * t
        cv.create_oval(cx - rr - off, cy - rr - off, cx + rr - off, cy + rr - off,
                       fill=mix("#05508F", "#3AA0F0", t), outline="")
    s = r * 0.52
    page = mix(BLUE, "#ffffff", 0.55)
    lp = [cx, cy - s * 0.35, cx - s * 1.15, cy - s * 0.75, cx - s * 1.15, cy + s * 0.55, cx, cy + s * 0.95]
    rp = [cx, cy - s * 0.35, cx + s * 1.15, cy - s * 0.75, cx + s * 1.15, cy + s * 0.55, cx, cy + s * 0.95]
    cv.create_polygon(lp, fill=WHITE, outline="#CFE3F6")
    cv.create_polygon(rp, fill="#E6F1FC", outline="#CFE3F6")
    for k in range(3):
        d = k * s * 0.3
        cv.create_line(cx - s * 1.0, cy - s * 0.5 + d, cx - s * 0.15, cy - s * 0.15 + d, fill=page, width=2)
        cv.create_line(cx + s * 1.0, cy - s * 0.5 + d, cx + s * 0.15, cy - s * 0.15 + d, fill=page, width=2)
    cv.create_polygon([cx + s * 0.42, cy - s * 0.52, cx + s * 0.78, cy - s * 0.66, cx + s * 0.78, cy + s * 0.12,
                       cx + s * 0.6, cy - s * 0.06, cx + s * 0.42, cy + s * 0.12], fill=ORANGE, outline="")
    cv.create_text(cx + r * 0.66, cy - r * 0.66, text="✦", fill=ORANGE, font=(FONT, max(8, int(r * 0.5)), "bold"))


def draw_cover(cv, p, w, h):
    """Menggambar sampul buku (unik per judul) / gambar produk di canvas."""
    cv.delete("all")
    base = p["color"]
    motif = p.get("motif", "🛍️")
    if p["kind"] == "book":
        _grad(cv, 0, 0, w, h, mix(base, "#ffffff", 0.93), mix(base, "#ffffff", 0.74))
        bw, bh = w * 0.68, h * 0.88
        x0, y0 = (w - bw) / 2, (h - bh) / 2
        x1, y1 = x0 + bw, y0 + bh
        sd = max(3, int(w / 40))
        cv.create_rectangle(x0 + sd, y0 + sd, x1 + sd, y1 + sd, fill=mix(base, "#000000", 0.6), outline="")
        _grad(cv, x0, y0, x1, y1, mix(base, "#ffffff", 0.18), shade(base, 0.5))

        # pola dekoratif berbeda-beda tiap buku
        lt = mix(base, "#ffffff", 0.3)
        pat = p["id"] % 3
        mx, my = x0 + bw * 0.54, y0 + bh * 0.37
        if pat == 0:
            for rr in (0.34, 0.42):
                cv.create_oval(mx - bw * rr, my - bw * rr, mx + bw * rr, my + bw * rr, outline=lt, width=1)
        elif pat == 1:
            dr = max(1, w / 90)
            for a in range(4):
                for b in range(5):
                    dx, dy = x0 + bw * (0.16 + 0.17 * b), y0 + bh * (0.18 + 0.11 * a)
                    cv.create_oval(dx - dr, dy - dr, dx + dr, dy + dr, fill=lt, outline="")
        else:
            for t in range(20, int(bw), max(10, int(w / 12))):
                cv.create_line(x0, y0 + t, x0 + t, y0, fill=lt)
                cv.create_line(x1, y1 - t, x1 - t, y1, fill=lt)

        # punggung buku
        cv.create_rectangle(x0, y0, x0 + bw * 0.07, y1, fill=shade(base, 0.5), outline="")
        cv.create_line(x0 + bw * 0.09, y0 + 3, x0 + bw * 0.09, y1 - 3, fill=mix(base, "#ffffff", 0.4))
        # pita brand
        ry = y0 + bh * 0.05
        cv.create_rectangle(x0 + bw * 0.14, ry, x1 - bw * 0.06, ry + bh * 0.085, fill=ORANGE, outline="")
        cv.create_text(x0 + bw * 0.55, ry + bh * 0.0425, text=p["brand"].upper(), fill=DARK,
                       font=(FONT, max(6, int(w / 26)), "bold"))
        # ilustrasi (motif) dalam medali
        r = bw * 0.26
        cv.create_oval(mx - r - 3, my - r - 3, mx + r + 3, my + r + 3, fill=ORANGE, outline="")
        cv.create_oval(mx - r, my - r, mx + r, my + r, fill=mix(base, "#ffffff", 0.85), outline="")
        cv.create_text(mx, my, text=motif, font=(FONT, max(8, int(r * 1.05))))
        # judul
        by = y0 + bh * 0.64
        cv.create_rectangle(x0 + bw * 0.07, by, x1, by + bh * 0.24, fill=mix(base, "#000000", 0.4), outline="")
        cv.create_text(mx, by + bh * 0.12, text=p["name"].split(":")[-1].strip(), fill="white",
                       font=(FONT, max(7, int(w / 19)), "bold"), width=bw * 0.8, justify="center")
        foot = f"★ {p['rating']:.1f}" if p.get("rating") else "GRAMEDIA"
        cv.create_text(mx, y1 - bh * 0.05, text=foot, fill=mix(base, "#ffffff", 0.8),
                       font=(FONT, max(6, int(w / 28)), "bold"))
    else:
        _grad(cv, 0, 0, w, h, mix(base, "#ffffff", 0.93), mix(base, "#ffffff", 0.72))
        rnd = random.Random(p["id"] * 7 + 3)
        for _ in range(8):
            sx, sy, sr = rnd.randint(8, w - 8), rnd.randint(8, h - 8), rnd.randint(2, 5)
            cv.create_oval(sx - sr, sy - sr, sx + sr, sy + sr, fill=mix(base, "#ffffff", 0.55), outline="")
        r = min(w, h) * 0.3
        cv.create_oval(w / 2 - r - 9, h / 2 - r - 9, w / 2 + r + 9, h / 2 + r + 9, fill=mix(base, "#ffffff", 0.8), outline="")
        cv.create_oval(w / 2 - r, h / 2 - r, w / 2 + r, h / 2 + r, fill=WHITE, outline=mix(base, "#ffffff", 0.5), width=2)
        cv.create_text(w / 2, h / 2, text=motif, font=(FONT, max(8, int(r * 0.95))))
        pw_, ph_ = w * 0.5, max(14, h * 0.09)
        cv.create_rectangle(w / 2 - pw_ / 2, h - ph_ - 8, w / 2 + pw_ / 2, h - 8, fill=base, outline="")
        cv.create_text(w / 2, h - 8 - ph_ / 2, text=p["brand"], fill="white", font=(FONT, max(6, int(w / 24)), "bold"))


# ================================================================ APP
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Gramedia.com - Toko Buku Online Terbesar")
        self.geometry("1280x820")
        self.minsize(1150, 700)
        self.configure(bg=BG)

        self.cart = {}          # id produk -> qty
        self.user = None
        self.voucher = None
        self.orders = []
        self.accounts = load_accounts()
        self.banner_job = None
        self.f_strike = tkfont.Font(family=FONT, size=9, overstrike=True)

        self.form = {k: tk.StringVar() for k in ("nama", "telp", "alamat", "kota", "pos")}
        self.ship_var = tk.IntVar(value=0)
        self.pay_var = tk.IntVar(value=0)

        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TCombobox", padding=4)
        style.configure("Blue.Horizontal.TProgressbar", background=BLUE)

        self._build_shell()
        self.show_home()

    # ------------------------------------------------------ KERANGKA
    def _build_shell(self):
        # Top bar kecil
        top = tk.Frame(self, bg=DARK)
        top.pack(fill="x")
        for t, c in (("Promo", self.show_promo), ("Toko Kami", self.dlg_store), ("Hubungi Kami", self.dlg_contact)):
            l = tk.Label(top, text=t, bg=DARK, fg="white", font=(FONT, 9), padx=12, pady=5, cursor="hand2")
            l.pack(side="left")
            l.bind("<Button-1>", lambda e, c=c: c())
        tk.Label(top, text="📱 Download aplikasi Gramedia di iOS & Android", bg=DARK, fg="#BBD6F0",
                 font=(FONT, 9), padx=12).pack(side="right")

        # Header
        head = tk.Frame(self, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
        head.pack(fill="x")
        hi = tk.Frame(head, bg=WHITE)
        hi.pack(pady=10)

        logo = tk.Frame(hi, bg=WHITE, cursor="hand2")
        logo.pack(side="left", padx=(0, 24))
        lg = tk.Canvas(logo, width=54, height=54, bg=WHITE, highlightthickness=0)
        lg.pack(side="left")
        draw_logo(lg, 27, 27, 17)
        tk.Label(logo, text=" gramedia", bg=WHITE, fg=BLUE, font=(FONT, 22, "bold italic")).pack(side="left")
        tk.Label(logo, text=".com", bg=WHITE, fg=ORANGE, font=(FONT, 12, "bold")).pack(side="left", pady=(10, 0))
        bind_tree(logo, self.show_home)

        sb = tk.Frame(hi, bg=WHITE, highlightbackground=BLUE, highlightthickness=2)
        sb.pack(side="left", padx=8)
        self.search_var = tk.StringVar()
        self.search_entry = tk.Entry(sb, textvariable=self.search_var, width=38, bd=0, bg=WHITE,
                                     fg=MUTED, font=(FONT, 11), insertbackground=TEXT)
        self.search_entry.pack(side="left", ipady=8, padx=(10, 0))
        self._placeholder = "Cari buku, alat tulis, mainan, atau brand favoritmu..."
        self.search_entry.insert(0, self._placeholder)
        self.search_entry.bind("<FocusIn>", self._ph_in)
        self.search_entry.bind("<FocusOut>", self._ph_out)
        self.search_entry.bind("<Return>", lambda e: self.do_search())
        button(sb, "🔍 Cari", self.do_search, pady=9).pack(side="left")

        cart = tk.Frame(hi, bg=WHITE, cursor="hand2")
        cart.pack(side="left", padx=(24, 8))
        tk.Label(cart, text="🛒", bg=WHITE, font=(FONT, 18)).pack(side="left")
        self.badge = tk.Label(cart, text="0", bg=RED, fg="white", font=(FONT, 8, "bold"), padx=5)
        self.badge.pack(side="left", anchor="n")
        bind_tree(cart, self.show_cart)

        self.user_lbl = button(hi, "Masuk", self.on_user_click, bg=WHITE, fg=BLUE, pady=7)
        self.user_lbl.config(highlightbackground=BLUE, highlightthickness=1)
        self.user_lbl.bind("<Leave>", lambda e: self.user_lbl.config(bg=WHITE))
        self.user_lbl.pack(side="left", padx=8)
        self.reg_btn = button(hi, "Daftar", lambda: self.dlg_login(tab="register"), bg=ORANGE, pady=8)
        self.out_btn = button(hi, "⏻ Keluar", self.logout, bg=WHITE, fg=RED, pady=7)
        self.out_btn.config(highlightbackground=RED, highlightthickness=1)
        self.out_btn.bind("<Leave>", lambda e: self.out_btn.config(bg=WHITE))

        # Area scroll
        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(body, bg=BG, highlightthickness=0, yscrollincrement=40)
        sbar = ttk.Scrollbar(body, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=sbar.set)
        sbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.inner = tk.Frame(self.canvas, bg=BG)
        self.win = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.inner.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfigure(self.win, width=e.width))

        self.page = tk.Frame(self.inner, bg=BG)
        self.page.pack(anchor="n", pady=(14, 20))
        self._build_footer()

        self.bind_all("<MouseWheel>", self._wheel)
        self.bind_all("<Button-4>", lambda e: self.canvas.yview_scroll(-1, "units"))
        self.bind_all("<Button-5>", lambda e: self.canvas.yview_scroll(1, "units"))
        self.update_header()

    def _build_footer(self):
        f = tk.Frame(self.inner, bg=DARK)
        f.pack(fill="x", side="bottom")
        fi = tk.Frame(f, bg=DARK)
        fi.pack(pady=26)
        left = tk.Frame(fi, bg=DARK)
        left.grid(row=0, column=0, sticky="n", padx=(0, 50))
        tk.Label(left, text=" G  gramedia.com", bg=DARK, fg="white", font=(FONT, 16, "bold")).pack(anchor="w")
        tk.Label(left, text="Toko buku online terbesar, terlengkap\ndan terpercaya di Indonesia", bg=DARK,
                 fg="#BBD6F0", font=(FONT, 9), justify="left").pack(anchor="w", pady=8)
        tk.Label(left, text="Aplikasi Seluler Kami", bg=DARK, fg="white", font=(FONT, 9, "bold")).pack(anchor="w")
        row = tk.Frame(left, bg=DARK)
        row.pack(anchor="w", pady=4)
        for t in ("  App Store", "  Google Play"):
            tk.Label(row, text=t, bg="black", fg="white", font=(FONT, 9, "bold"), padx=10, pady=5).pack(side="left", padx=(0, 6))
        for c, (title, links) in enumerate(FOOTER_COLS, start=1):
            col = tk.Frame(fi, bg=DARK)
            col.grid(row=0, column=c, sticky="n", padx=18)
            tk.Label(col, text=title, bg=DARK, fg="white", font=(FONT, 10, "bold")).pack(anchor="w", pady=(0, 6))
            for l in links:
                lb = tk.Label(col, text=l, bg=DARK, fg="#BBD6F0", font=(FONT, 9), cursor="hand2")
                lb.pack(anchor="w", pady=1)
                lb.bind("<Button-1>", lambda e, l=l: messagebox.showinfo("Gramedia.com", f"Halaman '{l}' (simulasi)."))
        tk.Label(f, text="© 2026 PT Gramedia Asri Media   •   Facebook   •   X   •   Instagram   •   TikTok",
                 bg=shade(DARK, 0.8), fg="#9DBBD9", font=(FONT, 8), pady=8).pack(fill="x")

    def _wheel(self, e):
        self.canvas.yview_scroll(-1 if e.delta > 0 else 1, "units")

    def _ph_in(self, _):
        if self.search_entry.get() == self._placeholder:
            self.search_entry.delete(0, "end")
            self.search_entry.config(fg=TEXT)

    def _ph_out(self, _):
        if not self.search_entry.get().strip():
            self.search_entry.delete(0, "end")
            self.search_entry.insert(0, self._placeholder)
            self.search_entry.config(fg=MUTED)

    # ------------------------------------------------------ UTILITAS
    def clear(self):
        if self.banner_job:
            self.after_cancel(self.banner_job)
            self.banner_job = None
        for w in self.page.winfo_children():
            w.destroy()
        self.canvas.yview_moveto(0)

    def cart_count(self):
        return sum(self.cart.values())

    def update_header(self):
        n = self.cart_count()
        self.badge.config(text=str(n), bg=RED if n else MUTED)
        self.reg_btn.pack_forget()
        self.out_btn.pack_forget()
        if self.user:
            self.user_lbl.config(text=f"👤 {self.user['name'][:14]}")
            self.out_btn.pack(side="left", padx=(0, 8))
        else:
            self.user_lbl.config(text="Masuk")
            self.reg_btn.pack(side="left", padx=(0, 8))

    def center(self, win, w, h):
        self.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() - w) // 2
        y = self.winfo_y() + (self.winfo_height() - h) // 3
        win.geometry(f"{w}x{h}+{max(x, 0)}+{max(y, 0)}")

    def toast(self, msg):
        t = tk.Label(self, text="  " + msg + "  ", bg=DARK, fg="white", font=(FONT, 10, "bold"), pady=10)
        t.place(relx=0.5, rely=0.93, anchor="center")
        self.after(1800, t.destroy)

    def section_title(self, parent, title, link=None, accent=BLUE):
        row = tk.Frame(parent, bg=BG)
        row.pack(fill="x", pady=(18, 4))
        tk.Frame(row, bg=accent, width=5, height=24).pack(side="left", padx=(0, 10))
        tk.Label(row, text=title, bg=BG, fg=TEXT, font=(FONT, 16, "bold")).pack(side="left")
        if link:
            l = tk.Label(row, text="Lihat Semua ›", bg=BG, fg=BLUE, font=(FONT, 10, "bold"), cursor="hand2")
            l.pack(side="right")
            l.bind("<Button-1>", lambda e: link())

    # ----------------------------------------------------- KARTU PRODUK
    def product_card(self, parent, p):
        card = tk.Frame(parent, bg=WHITE, highlightbackground=BORDER, highlightthickness=1, cursor="hand2")
        cv = tk.Canvas(card, width=196, height=200, bg=WHITE, highlightthickness=0)
        cv.pack()
        draw_cover(cv, p, 196, 200)
        if p["disc"]:
            cv.create_rectangle(0, 10, 52, 34, fill=RED, outline="")
            cv.create_text(26, 22, text=f"{p['disc']}%", fill="white", font=(FONT, 10, "bold"))
        tk.Label(card, text=p["name"], bg=WHITE, fg=TEXT, font=(FONT, 10), wraplength=180, justify="left",
                 anchor="nw", height=3).pack(fill="x", padx=8, pady=(6, 0))
        tk.Label(card, text=p["brand"], bg=WHITE, fg=MUTED, font=(FONT, 8), anchor="w").pack(fill="x", padx=8)
        pr = tk.Frame(card, bg=WHITE)
        pr.pack(fill="x", padx=8, pady=(4, 0))
        tk.Label(pr, text=rupiah(p["price"]), bg=WHITE, fg=RED if p["disc"] else TEXT,
                 font=(FONT, 12, "bold")).pack(side="left")
        if p["disc"]:
            tk.Label(pr, text=rupiah(p["orig"]), bg=WHITE, fg=MUTED, font=self.f_strike).pack(side="left", padx=6)
        meta = (f"⭐ {p['rating']:.1f}  " if p["rating"] else "") + sold_text(p["sold"])
        tk.Label(card, text=meta or " ", bg=WHITE, fg=MUTED, font=(FONT, 8), anchor="w").pack(fill="x", padx=8, pady=(2, 6))
        bind_tree(card, lambda p=p: self.dlg_product(p))
        b = button(card, "+ Keranjang", lambda p=p: self.add_to_cart(p["id"], 1), bg=WHITE, fg=BLUE, size=9, pady=5)
        b.config(highlightbackground=BLUE, highlightthickness=1)
        b.bind("<Leave>", lambda e, b=b: b.config(bg=WHITE))
        b.pack(fill="x", padx=8, pady=(0, 10))
        card.bind("<Enter>", lambda e: card.config(highlightbackground=BLUE))
        card.bind("<Leave>", lambda e: card.config(highlightbackground=BORDER))
        return card

    def product_grid(self, parent, items, cols=5):
        g = tk.Frame(parent, bg=BG)
        g.pack(fill="x")
        for i, p in enumerate(items):
            self.product_card(g, p).grid(row=i // cols, column=i % cols, padx=5, pady=6, sticky="n")
        return g

    # ----------------------------------------------------------- HOME
    def show_home(self):
        self.clear()
        self._build_banner(self.page)

        self.section_title(self.page, "Kategori Pilihan")
        row = tk.Frame(self.page, bg=BG)
        row.pack(fill="x", pady=6)
        for label, emo, flt in CATEGORY_TILES:
            t = tk.Frame(row, bg=BG, cursor="hand2")
            t.pack(side="left", expand=True)
            c = tk.Canvas(t, width=72, height=72, bg=BG, highlightthickness=0)
            c.pack()
            c.create_oval(2, 2, 70, 70, fill=WHITE, outline=BORDER, width=2)
            c.create_text(36, 36, text=emo, font=(FONT, 24))
            tk.Label(t, text=label, bg=BG, fg=TEXT, font=(FONT, 9, "bold"), justify="center").pack(pady=4)
            bind_tree(t, lambda f=flt, l=label: self.open_category(f, l))

        sale = [p for p in PRODUCTS if p["section"] == "sale"]
        books = [p for p in PRODUCTS if p["section"] == "book"]
        brand = [p for p in PRODUCTS if p["section"] == "brand"]

        self.section_title(self.page, "🔥 Year End Sale", lambda: self.show_list("Year End Sale", sale), RED)
        self.product_grid(self.page, sale)
        self.section_title(self.page, "Buku Terlaris", lambda: self.show_list("Buku Terlaris", books))
        self.product_grid(self.page, books)
        self.section_title(self.page, "Rekomendasi Brand Pilihan", lambda: self.show_list("Rekomendasi Brand Pilihan", brand), ORANGE)
        self.product_grid(self.page, brand[:5])

    def _build_banner(self, parent):
        W, H = CONTENT_W, 250
        cv = tk.Canvas(parent, width=W, height=H, highlightthickness=0, bg=BLUE, cursor="hand2")
        cv.pack()
        self.slide_i = 0

        def draw():
            s = SLIDES[self.slide_i]
            cv.delete("all")
            cv.create_rectangle(0, 0, W, H, fill=s["c1"], outline="")
            cv.create_oval(W - 460, -140, W + 100, 400, fill=s["c2"], outline="")
            cv.create_oval(W - 300, 40, W - 40, 300, fill=mix(s["c2"], "#ffffff", 0.12), outline="")
            cv.create_text(50, 60, text=s["tag"], anchor="w", fill=ORANGE if s["c1"] != ORANGE else "white",
                           font=(FONT, 10, "bold"))
            cv.create_text(50, 115, text=s["title"], anchor="w", fill="white", font=(FONT, 26, "bold"), width=620)
            cv.create_text(50, 175, text=s["sub"], anchor="w", fill="#F0F6FC", font=(FONT, 11), width=560)
            cv.create_rectangle(50, 198, 200, 232, fill=WHITE, outline="", tags="cta")
            cv.create_text(125, 215, text="Belanja Sekarang", fill=s["c1"], font=(FONT, 10, "bold"), tags="cta")
            cv.create_text(W - 170, H // 2, text=s["emoji"], font=(FONT, 96))
            for i in range(len(SLIDES)):
                x = W // 2 - 10 * len(SLIDES) + i * 20
                cv.create_oval(x, H - 20, x + 10, H - 10, fill="white" if i == self.slide_i else mix(s["c1"], "#ffffff", 0.4), outline="")
            cv.create_text(18, H // 2, text="‹", fill="white", font=(FONT, 34, "bold"), tags="prev")
            cv.create_text(W - 18, H // 2, text="›", fill="white", font=(FONT, 34, "bold"), tags="next")
            cv.tag_bind("cta", "<Button-1>", lambda e: self.open_category(s["go"], s["title"]))
            cv.tag_bind("prev", "<Button-1>", lambda e: go(-1))
            cv.tag_bind("next", "<Button-1>", lambda e: go(1))

        def go(d):
            self.slide_i = (self.slide_i + d) % len(SLIDES)
            draw()

        def auto():
            if not cv.winfo_exists():
                return
            go(1)
            self.banner_job = self.after(4000, auto)

        draw()
        self.banner_job = self.after(4000, auto)

    def open_category(self, flt, label):
        if flt == "DIGITAL":
            messagebox.showinfo("Gramedia Digital", "Gramedia Digital (E-book) tersedia di ebooks.gramedia.com\n(simulasi: tidak tersedia di program ini).")
            return
        if flt == "sale":
            self.show_list("Year End Sale", [p for p in PRODUCTS if p["section"] == "sale"])
        elif flt == "book":
            self.show_list("Buku Terlaris", [p for p in PRODUCTS if p["kind"] == "book"])
        else:
            items = [p for p in PRODUCTS if p["cat"] == flt]
            self.show_list(label.replace("\n", " "), items)

    # --------------------------------------------------- DAFTAR / CARI
    def do_search(self):
        q = self.search_var.get().strip().lower()
        if not q or q == self._placeholder.lower():
            self.show_list("Semua Produk", PRODUCTS)
            return
        items = [p for p in PRODUCTS if q in p["name"].lower() or q in p["brand"].lower() or q in p["cat"].lower()]
        self.show_list(f'Hasil pencarian "{q}"', items)

    def show_list(self, title, items):
        self.clear()
        tk.Label(self.page, text=f"Beranda  ›  {title}", bg=BG, fg=MUTED, font=(FONT, 9)).pack(anchor="w")
        top = tk.Frame(self.page, bg=BG)
        top.pack(fill="x", pady=8)
        tk.Label(top, text=title, bg=BG, fg=TEXT, font=(FONT, 20, "bold")).pack(side="left")
        tk.Label(top, text=f"  {len(items)} produk", bg=BG, fg=MUTED, font=(FONT, 10)).pack(side="left", pady=(8, 0))
        sort = ttk.Combobox(top, state="readonly", width=20,
                            values=["Terlaris", "Harga Terendah", "Harga Tertinggi", "Diskon Terbesar"])
        sort.set("Terlaris")
        sort.pack(side="right")
        tk.Label(top, text="Urutkan:  ", bg=BG, fg=MUTED, font=(FONT, 10)).pack(side="right")
        holder = tk.Frame(self.page, bg=BG)
        holder.pack(fill="x")

        def render(_=None):
            for w in holder.winfo_children():
                w.destroy()
            s = sort.get()
            data = list(items)
            if s == "Terlaris":
                data.sort(key=lambda p: -p["sold"])
            elif s == "Harga Terendah":
                data.sort(key=lambda p: p["price"])
            elif s == "Harga Tertinggi":
                data.sort(key=lambda p: -p["price"])
            else:
                data.sort(key=lambda p: -p["disc"])
            if not data:
                tk.Label(holder, text="😕\nProduk tidak ditemukan.\nCoba kata kunci lain.", bg=BG, fg=MUTED,
                         font=(FONT, 13), pady=80, width=60).pack()
            else:
                self.product_grid(holder, data)

        sort.bind("<<ComboboxSelected>>", render)
        render()

    # ----------------------------------------------------------- PROMO
    def show_promo(self):
        self.clear()
        tk.Label(self.page, text="Promo & Voucher", bg=BG, fg=TEXT, font=(FONT, 20, "bold")).pack(anchor="w", pady=(0, 8))
        grid = tk.Frame(self.page, bg=BG)
        grid.pack(fill="x")
        for i, s in enumerate(SLIDES):
            c = tk.Canvas(grid, width=340, height=150, highlightthickness=0, bg=BG, cursor="hand2")
            c.grid(row=i // 3, column=i % 3, padx=6, pady=6)
            c.create_rectangle(0, 0, 340, 150, fill=s["c1"], outline="")
            c.create_oval(210, -40, 400, 150, fill=s["c2"], outline="")
            c.create_text(18, 40, text=s["tag"], anchor="w", fill=ORANGE, font=(FONT, 8, "bold"))
            c.create_text(18, 80, text=s["title"], anchor="w", fill="white", font=(FONT, 13, "bold"), width=200)
            c.create_text(290, 75, text=s["emoji"], font=(FONT, 40))
            c.bind("<Button-1>", lambda e, s=s: self.open_category(s["go"], s["title"]))
        self.section_title(self.page, "Kode Voucher Tersedia", accent=ORANGE)
        for code, v in VOUCHERS.items():
            r = tk.Frame(self.page, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
            r.pack(fill="x", pady=4)
            tk.Label(r, text="🎟️", bg=WHITE, font=(FONT, 22), padx=14).pack(side="left")
            box = tk.Frame(r, bg=WHITE)
            box.pack(side="left", pady=10)
            tk.Label(box, text=code, bg=WHITE, fg=BLUE, font=(FONT, 13, "bold")).pack(anchor="w")
            tk.Label(box, text=v["desc"], bg=WHITE, fg=MUTED, font=(FONT, 9)).pack(anchor="w")
            button(r, "Pakai", lambda c=code: self.apply_voucher(c, True), bg=ORANGE, pady=6).pack(side="right", padx=14)

    # --------------------------------------------------- DETAIL PRODUK
    def dlg_product(self, p):
        top = tk.Toplevel(self)
        top.title(p["name"])
        top.configure(bg=WHITE)
        top.transient(self)
        self.center(top, 760, 430)
        top.grab_set()
        cv = tk.Canvas(top, width=280, height=340, bg=WHITE, highlightthickness=0)
        cv.pack(side="left", padx=20, pady=20)
        draw_cover(cv, p, 280, 340)
        right = tk.Frame(top, bg=WHITE)
        right.pack(side="left", fill="both", expand=True, padx=(0, 20), pady=20)
        tk.Label(right, text=p["name"], bg=WHITE, fg=TEXT, font=(FONT, 15, "bold"), wraplength=380, justify="left").pack(anchor="w")
        tk.Label(right, text=f"{p['brand']}  •  {p['cat']}", bg=WHITE, fg=MUTED, font=(FONT, 9)).pack(anchor="w", pady=2)
        meta = (f"⭐ {p['rating']:.1f}   " if p["rating"] else "") + sold_text(p["sold"])
        tk.Label(right, text=meta, bg=WHITE, fg=MUTED, font=(FONT, 9)).pack(anchor="w")
        pr = tk.Frame(right, bg=WHITE)
        pr.pack(anchor="w", pady=10)
        tk.Label(pr, text=rupiah(p["price"]), bg=WHITE, fg=RED if p["disc"] else TEXT, font=(FONT, 20, "bold")).pack(side="left")
        if p["disc"]:
            tk.Label(pr, text=f" {p['disc']}% ", bg=RED, fg="white", font=(FONT, 9, "bold")).pack(side="left", padx=8)
            tk.Label(pr, text=rupiah(p["orig"]), bg=WHITE, fg=MUTED, font=self.f_strike).pack(side="left")
        desc = (f"{p['name']} dari {p['brand']}. Produk original, dikirim dari gudang Gramedia dengan "
                "packing aman. Garansi uang kembali jika produk rusak atau tidak sesuai.")
        tk.Label(right, text=desc, bg=WHITE, fg=TEXT, font=(FONT, 10), wraplength=380, justify="left").pack(anchor="w", pady=6)

        qrow = tk.Frame(right, bg=WHITE)
        qrow.pack(anchor="w", pady=10)
        tk.Label(qrow, text="Jumlah:", bg=WHITE, fg=MUTED, font=(FONT, 10)).pack(side="left", padx=(0, 10))
        qty = tk.IntVar(value=1)
        button(qrow, "−", lambda: qty.set(max(1, qty.get() - 1)), bg=BG, fg=TEXT, padx=12, pady=3).pack(side="left")
        tk.Label(qrow, textvariable=qty, bg=WHITE, font=(FONT, 12, "bold"), width=4).pack(side="left")
        button(qrow, "+", lambda: qty.set(min(99, qty.get() + 1)), bg=BG, fg=TEXT, padx=12, pady=3).pack(side="left")

        btns = tk.Frame(right, bg=WHITE)
        btns.pack(anchor="w", side="bottom", fill="x")

        def add():
            self.add_to_cart(p["id"], qty.get())
            top.destroy()

        def buy():
            self.add_to_cart(p["id"], qty.get(), quiet=True)
            top.destroy()
            self.show_cart()

        b1 = button(btns, "+ Keranjang", add, bg=WHITE, fg=BLUE, padx=22)
        b1.config(highlightbackground=BLUE, highlightthickness=2)
        b1.bind("<Leave>", lambda e: b1.config(bg=WHITE))
        b1.pack(side="left")
        button(btns, "Beli Sekarang", buy, padx=26).pack(side="left", padx=10)

    # ------------------------------------------------------- KERANJANG
    def add_to_cart(self, pid, n=1, quiet=False):
        self.cart[pid] = self.cart.get(pid, 0) + n
        self.update_header()
        if not quiet:
            self.toast(f"✔ {PRODUCTS[pid]['name'][:38]} ditambahkan ke keranjang")

    def calc(self, ship_cost=0):
        sub = sum(PRODUCTS[i]["price"] * q for i, q in self.cart.items())
        disc = 0
        ship_disc = 0
        msg = ""
        if self.voucher:
            v = VOUCHERS[self.voucher]
            if sub < v["min"]:
                msg = f"Voucher butuh min. belanja {rupiah(v['min'])}"
            elif v["type"] == "pct":
                disc = min(sub * v["val"] // 100, v["max"])
            elif v["type"] == "nom":
                disc = v["val"]
            else:
                ship_disc = min(v["val"], ship_cost)
        total = max(0, sub - disc + ship_cost - ship_disc)
        return {"sub": sub, "disc": disc, "ship": ship_cost, "ship_disc": ship_disc, "total": total, "msg": msg}

    def apply_voucher(self, code, from_promo=False):
        code = code.strip().upper()
        if code not in VOUCHERS:
            messagebox.showwarning("Voucher", "Kode voucher tidak valid.")
            return False
        self.voucher = code
        self.toast(f"🎟️ Voucher {code} dipilih")
        if from_promo:
            self.show_cart()
        return True

    def show_cart(self):
        self.clear()
        tk.Label(self.page, text="🛒 Keranjang Belanja", bg=BG, fg=TEXT, font=(FONT, 20, "bold")).pack(anchor="w", pady=(0, 8))
        if not self.cart:
            box = tk.Frame(self.page, bg=WHITE, highlightbackground=BORDER, highlightthickness=1, width=CONTENT_W, height=300)
            box.pack(fill="x")
            box.pack_propagate(False)
            tk.Label(box, text="🛒", bg=WHITE, font=(FONT, 60)).pack(pady=(40, 0))
            tk.Label(box, text="Keranjang belanjamu masih kosong", bg=WHITE, fg=TEXT, font=(FONT, 14, "bold")).pack()
            tk.Label(box, text="Yuk, temukan buku dan produk favoritmu!", bg=WHITE, fg=MUTED, font=(FONT, 10)).pack(pady=4)
            button(box, "Mulai Belanja", self.show_home, padx=30, pady=10).pack(pady=10)
            return

        wrap = tk.Frame(self.page, bg=BG)
        wrap.pack(fill="x")
        left = tk.Frame(wrap, bg=BG)
        left.pack(side="left", anchor="n")
        right = tk.Frame(wrap, bg=BG)
        right.pack(side="left", anchor="n", padx=(16, 0))

        for pid, q in list(self.cart.items()):
            p = PRODUCTS[pid]
            r = tk.Frame(left, bg=WHITE, highlightbackground=BORDER, highlightthickness=1, width=720)
            r.pack(fill="x", pady=4)
            cv = tk.Canvas(r, width=72, height=88, bg=WHITE, highlightthickness=0)
            cv.pack(side="left", padx=10, pady=10)
            draw_cover(cv, p, 72, 88)
            mid = tk.Frame(r, bg=WHITE, width=300)
            mid.pack(side="left", fill="y", pady=10)
            tk.Label(mid, text=p["name"], bg=WHITE, fg=TEXT, font=(FONT, 10, "bold"), wraplength=280, justify="left").pack(anchor="w")
            tk.Label(mid, text=p["brand"], bg=WHITE, fg=MUTED, font=(FONT, 8)).pack(anchor="w")
            tk.Label(mid, text=rupiah(p["price"]), bg=WHITE, fg=RED if p["disc"] else TEXT, font=(FONT, 11, "bold")).pack(anchor="w", pady=2)
            st = tk.Frame(r, bg=WHITE)
            st.pack(side="right", padx=14)
            tk.Label(st, text=rupiah(p["price"] * q), bg=WHITE, fg=TEXT, font=(FONT, 11, "bold")).pack(anchor="e", pady=(14, 6))
            sr = tk.Frame(st, bg=WHITE)
            sr.pack(anchor="e")
            button(sr, "🗑", lambda i=pid: self.cart_set(i, 0), bg=WHITE, fg=MUTED, padx=8, pady=2).pack(side="left", padx=6)
            button(sr, "−", lambda i=pid: self.cart_set(i, self.cart[i] - 1), bg=BG, fg=TEXT, padx=10, pady=2).pack(side="left")
            tk.Label(sr, text=str(q), bg=WHITE, font=(FONT, 11, "bold"), width=3).pack(side="left")
            button(sr, "+", lambda i=pid: self.cart_set(i, self.cart[i] + 1), bg=BG, fg=TEXT, padx=10, pady=2).pack(side="left")

        # Ringkasan
        box = tk.Frame(right, bg=WHITE, highlightbackground=BORDER, highlightthickness=1, width=340)
        box.pack()
        self._voucher_box(box, self.show_cart)
        self._summary(box, self.calc(0))
        button(box, "Checkout", self.start_checkout, bg=ORANGE, size=12, pady=11).pack(fill="x", padx=16, pady=(4, 16))

    def cart_set(self, pid, q):
        if q <= 0:
            self.cart.pop(pid, None)
        else:
            self.cart[pid] = min(q, 99)
        self.update_header()
        self.show_cart()

    def _voucher_box(self, parent, refresh):
        tk.Label(parent, text="Voucher / Kode Promo", bg=WHITE, fg=TEXT, font=(FONT, 11, "bold")).pack(anchor="w", padx=16, pady=(14, 4))
        row = tk.Frame(parent, bg=WHITE)
        row.pack(fill="x", padx=16)
        var = tk.StringVar(value=self.voucher or "")
        e = tk.Entry(row, textvariable=var, bd=1, relief="solid", font=(FONT, 10), width=18)
        e.pack(side="left", ipady=5)

        def pakai():
            if var.get().strip() and self.apply_voucher(var.get()):
                refresh()

        def hapus():
            self.voucher = None
            refresh()

        button(row, "Pakai", pakai, pady=5, padx=12).pack(side="left", padx=6)
        if self.voucher:
            tk.Label(parent, text=f"✔ {self.voucher} aktif", bg=WHITE, fg=GREEN, font=(FONT, 9, "bold")).pack(anchor="w", padx=16, pady=2)
            l = tk.Label(parent, text="Hapus voucher", bg=WHITE, fg=RED, font=(FONT, 8), cursor="hand2")
            l.pack(anchor="w", padx=16)
            l.bind("<Button-1>", lambda e: hapus())
        tk.Label(parent, text="Coba: GRAMEDIA10, YEAREND, ONGKIRFREE", bg=WHITE, fg=MUTED, font=(FONT, 8)).pack(anchor="w", padx=16, pady=(2, 8))
        tk.Frame(parent, bg=BORDER, height=1).pack(fill="x", padx=16, pady=4)

    def _summary(self, parent, t):
        def line(label, val, color=TEXT, bold=False):
            r = tk.Frame(parent, bg=WHITE)
            r.pack(fill="x", padx=16, pady=2)
            f = (FONT, 10, "bold") if bold else (FONT, 10)
            tk.Label(r, text=label, bg=WHITE, fg=MUTED if not bold else TEXT, font=f).pack(side="left")
            tk.Label(r, text=val, bg=WHITE, fg=color, font=f).pack(side="right")

        line(f"Subtotal ({self.cart_count()} barang)", rupiah(t["sub"]))
        if t["disc"]:
            line("Diskon voucher", "-" + rupiah(t["disc"]), GREEN)
        if t["ship"]:
            line("Ongkos kirim", rupiah(t["ship"]))
        if t["ship_disc"]:
            line("Diskon ongkir", "-" + rupiah(t["ship_disc"]), GREEN)
        if t["msg"]:
            tk.Label(parent, text="⚠ " + t["msg"], bg=WHITE, fg=RED, font=(FONT, 8), wraplength=300, justify="left").pack(anchor="w", padx=16)
        tk.Frame(parent, bg=BORDER, height=1).pack(fill="x", padx=16, pady=6)
        line("Total Belanja", rupiah(t["total"]), RED, True)

    # ------------------------------------------- LOGIN / DAFTAR / KELUAR
    def on_user_click(self):
        if not self.user:
            self.dlg_login()
            return
        m = tk.Menu(self, tearoff=0, font=(FONT, 10))
        m.add_command(label=f"Halo, {self.user['name']}", state="disabled")
        m.add_command(label=self.user["email"], state="disabled")
        m.add_separator()
        m.add_command(label="📦  Pesanan Saya", command=self.show_orders)
        m.add_command(label="🚪  Keluar", command=self.logout)
        m.tk_popup(self.user_lbl.winfo_rootx(), self.user_lbl.winfo_rooty() + 36)

    def logout(self):
        if not messagebox.askyesno("Keluar", "Yakin ingin keluar dari akunmu?"):
            return
        self.user = None
        self.voucher = None
        for v in self.form.values():
            v.set("")
        self.update_header()
        self.show_home()
        self.toast("Kamu telah keluar. Sampai jumpa! 👋")

    def dlg_login(self, after=None, tab="login"):
        top = tk.Toplevel(self)
        top.title("Masuk / Daftar - Gramedia.com")
        top.configure(bg=WHITE)
        top.transient(self)
        top.resizable(False, False)
        W, H = 820, 660
        self.center(top, W, H)
        top.grab_set()

        # ---- panel kiri: branding modern
        lc = tk.Canvas(top, width=340, height=H, highlightthickness=0, bg=DARK)
        lc.pack(side="left")
        _grad(lc, 0, 0, 340, H, "#0A62B4", "#051F3D", 44)
        lc.create_oval(-110, H - 230, 230, H + 110, fill=mix("#051F3D", "#3AA0F0", 0.16), outline="")
        lc.create_oval(190, -100, 440, 150, fill=mix("#0A62B4", "#ffffff", 0.10), outline="")
        draw_logo(lc, 170, 118, 54)
        lc.create_text(170, 214, text="gramedia", fill="white", font=(FONT, 26, "bold italic"))
        lc.create_text(170, 246, text="Jendela dunia di genggamanmu", fill="#BBD6F0", font=(FONT, 10))
        for i, t in enumerate(["📚  Ribuan buku & produk pilihan", "🎟️  Voucher & diskon khusus member",
                               "🚚  Lacak pesananmu kapan saja"]):
            lc.create_text(36, 300 + i * 32, text=t, anchor="w", fill="white", font=(FONT, 10, "bold"))
        x = 40
        for bw_, bh_, col in [(30, 92, "#E53935"), (26, 110, ORANGE), (34, 84, "#2E7D32"), (28, 100, "#6A1B9A"),
                              (32, 118, "#00838F"), (26, 90, "#AD1457"), (30, 104, "#F7941D")]:
            lc.create_rectangle(x, H - 34 - bh_, x + bw_, H - 34, fill=col, outline=shade(col, 0.7))
            lc.create_rectangle(x + 4, H - 24 - bh_, x + bw_ - 4, H - 18 - bh_, fill=mix(col, "#ffffff", 0.6), outline="")
            x += bw_ + 4
        lc.create_rectangle(30, H - 34, 310, H - 28, fill=ORANGE, outline="")

        # ---- panel kanan: form
        right = tk.Frame(top, bg=WHITE)
        right.pack(side="left", fill="both", expand=True, padx=34, pady=14)
        tabs = tk.Frame(right, bg=WHITE)
        tabs.pack(fill="x")
        body = tk.Frame(right, bg=WHITE)
        body.pack(fill="both", expand=True)
        state = {"mode": tab}
        err = tk.StringVar()
        agree = tk.BooleanVar(value=False)
        vs, ents = {}, {}

        def switch(k):
            state["mode"] = k
            err.set("")
            render()

        def submit(_=None):
            email = vs["email"].get().strip().lower()
            pw = vs["pw"].get()
            if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
                return err.set("⚠ Format email tidak valid.")
            if state["mode"] == "login":
                acc = self.accounts.get(email)
                if not acc or not check_pw(pw, acc["pw"]):
                    return err.set("⚠ Email atau kata sandi salah.")
                name = acc["name"]
            else:
                name = vs["name"].get().strip()
                if len(name) < 3:
                    return err.set("⚠ Nama minimal 3 karakter.")
                if email in self.accounts:
                    return err.set("⚠ Email sudah terdaftar. Silakan masuk.")
                if len(pw) < 6 or not (re.search(r"[A-Za-z]", pw) and re.search(r"\d", pw)):
                    return err.set("⚠ Kata sandi min. 6 karakter, kombinasi huruf & angka.")
                if pw != vs["pw2"].get():
                    return err.set("⚠ Konfirmasi kata sandi tidak sama.")
                if not agree.get():
                    return err.set("⚠ Setujui Syarat & Ketentuan terlebih dahulu.")
                self.accounts[email] = {"name": name, "pw": hash_pw(pw)}
                save_accounts(self.accounts)
            self.user = {"name": name, "email": email}
            self.form["nama"].set(self.form["nama"].get() or name)
            top.destroy()
            self.update_header()
            self.toast(("Akun berhasil dibuat. Selamat datang, " if state["mode"] == "register" else "Selamat datang kembali, ") + name + "!")
            if after:
                after()

        def render():
            for w in tabs.winfo_children() + body.winfo_children():
                w.destroy()
            vs.clear()
            ents.clear()
            reg = state["mode"] == "register"
            for key, label in (("login", "Masuk"), ("register", "Daftar")):
                act = state["mode"] == key
                f = tk.Frame(tabs, bg=WHITE, cursor="hand2")
                f.pack(side="left", expand=True, fill="x")
                tk.Label(f, text=label, bg=WHITE, fg=BLUE if act else MUTED, font=(FONT, 13, "bold"), pady=8).pack()
                tk.Frame(f, bg=BLUE if act else BORDER, height=3 if act else 1).pack(fill="x")
                bind_tree(f, lambda k=key: switch(k))
            tk.Label(body, text="Buat akun baru ✨" if reg else "Selamat datang kembali 👋", bg=WHITE, fg=TEXT,
                     font=(FONT, 16, "bold")).pack(anchor="w", pady=(16, 0))
            tk.Label(body, text="Gratis & hanya semenit." if reg else "Masuk untuk lanjut belanja & lacak pesanan.",
                     bg=WHITE, fg=MUTED, font=(FONT, 9)).pack(anchor="w", pady=(0, 2))

            def field(key, label, secret=False):
                tk.Label(body, text=label, bg=WHITE, fg=TEXT, font=(FONT, 9, "bold")).pack(anchor="w", pady=(6, 2))
                v = tk.StringVar()
                e = tk.Entry(body, textvariable=v, show="•" if secret else "", bd=0, font=(FONT, 11),
                             highlightthickness=1, highlightbackground=BORDER, highlightcolor=BLUE)
                e.pack(fill="x", ipady=7)
                vs[key], ents[key] = v, e

            if reg:
                field("name", "Nama Lengkap")
            field("email", "Email")
            field("pw", "Kata sandi", True)
            if reg:
                bar = tk.Canvas(body, height=10, bg=WHITE, highlightthickness=0)
                bar.pack(fill="x", pady=(6, 0))
                sl = tk.Label(body, text="", bg=WHITE, font=(FONT, 8, "bold"), anchor="w")
                sl.pack(fill="x")

                def upd(*_):
                    sc = pw_strength(vs["pw"].get())
                    col = [RED, RED, ORANGE, GREEN, GREEN][sc] if vs["pw"].get() else BORDER
                    bar.delete("all")
                    bw = max(bar.winfo_width(), 200)
                    for i in range(4):
                        bar.create_rectangle(i * (bw / 4) + 1, 2, (i + 1) * (bw / 4) - 3, 8,
                                             fill=col if i < sc else BORDER, outline="")
                    sl.config(text=["", "Lemah", "Sedang", "Kuat", "Sangat kuat"][sc] if vs["pw"].get() else "", fg=col)

                vs["pw"].trace_add("write", upd)
                field("pw2", "Ulangi kata sandi", True)

            row = tk.Frame(body, bg=WHITE)
            row.pack(fill="x", pady=(8, 0))
            show = tk.BooleanVar(value=False)

            def toggle():
                for k in ("pw", "pw2"):
                    if k in ents:
                        ents[k].config(show="" if show.get() else "•")

            tk.Checkbutton(row, text="Tampilkan kata sandi", variable=show, command=toggle, bg=WHITE,
                           activebackground=WHITE, font=(FONT, 9), fg=MUTED).pack(side="left")
            if not reg:
                fl = tk.Label(row, text="Lupa kata sandi?", bg=WHITE, fg=BLUE, font=(FONT, 9, "bold"), cursor="hand2")
                fl.pack(side="right")
                fl.bind("<Button-1>", lambda e: messagebox.showinfo(
                    "Lupa kata sandi", "Tautan reset kata sandi akan dikirim ke emailmu (simulasi).", parent=top))
            else:
                tk.Checkbutton(body, text="Saya menyetujui Syarat & Ketentuan serta Kebijakan Privasi",
                               variable=agree, bg=WHITE, activebackground=WHITE, font=(FONT, 8), fg=MUTED,
                               wraplength=380, justify="left").pack(anchor="w")
            tk.Label(body, textvariable=err, bg=WHITE, fg=RED, font=(FONT, 9, "bold"), wraplength=380,
                     justify="left", anchor="w").pack(fill="x", pady=(4, 0))
            button(body, "Buat Akun" if reg else "Masuk", submit, size=11, pady=10, bg=ORANGE).pack(fill="x", pady=(6, 4))
            sw = tk.Label(body, text="Sudah punya akun? Masuk" if reg else "Belum punya akun? Daftar sekarang",
                          bg=WHITE, fg=BLUE, font=(FONT, 9, "bold"), cursor="hand2")
            sw.pack(pady=2)
            sw.bind("<Button-1>", lambda e: switch("login" if reg else "register"))
            if not reg:
                tk.Label(body, text="Coba akun demo: demo@gramedia.com / demo123", bg=WHITE, fg=MUTED,
                         font=(FONT, 8)).pack(pady=(2, 0))
            ents["name" if reg else "email"].focus_set()

        top.bind("<Return>", submit)
        render()

    # ----------------------------------------------------- CHECKOUT
    def start_checkout(self):
        if not self.cart:
            return
        if not self.user:
            self.dlg_login(after=self.show_checkout)
        else:
            self.show_checkout()

    def show_checkout(self):
        self.clear()
        tk.Label(self.page, text="Checkout", bg=BG, fg=TEXT, font=(FONT, 20, "bold")).pack(anchor="w", pady=(0, 8))
        wrap = tk.Frame(self.page, bg=BG)
        wrap.pack(fill="x")
        left = tk.Frame(wrap, bg=BG, width=720)
        left.pack(side="left", anchor="n")
        right = tk.Frame(wrap, bg=BG)
        right.pack(side="left", anchor="n", padx=(16, 0))

        def card(title):
            c = tk.Frame(left, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
            c.pack(fill="x", pady=6)
            tk.Label(c, text=title, bg=WHITE, fg=TEXT, font=(FONT, 12, "bold")).pack(anchor="w", padx=16, pady=(12, 6))
            return c

        # 1. Alamat
        c1 = card("1. Alamat Pengiriman")
        g = tk.Frame(c1, bg=WHITE)
        g.pack(fill="x", padx=16, pady=(0, 14))
        fields = [("nama", "Nama Penerima", 0, 0), ("telp", "No. Telepon", 0, 1),
                  ("alamat", "Alamat Lengkap", 1, 0), ("kota", "Kota / Kabupaten", 2, 0), ("pos", "Kode Pos", 2, 1)]
        for key, label, r, c in fields:
            f = tk.Frame(g, bg=WHITE)
            span = 2 if key == "alamat" else 1
            f.grid(row=r, column=c, columnspan=span, sticky="we", padx=4, pady=4)
            tk.Label(f, text=label, bg=WHITE, fg=MUTED, font=(FONT, 9)).pack(anchor="w")
            tk.Entry(f, textvariable=self.form[key], bd=1, relief="solid", font=(FONT, 10),
                     width=70 if key == "alamat" else 33).pack(fill="x", ipady=5)

        # 2. Pengiriman
        c2 = card("2. Metode Pengiriman")
        for i, (n, est, cost) in enumerate(SHIPPING):
            r = tk.Frame(c2, bg=WHITE)
            r.pack(fill="x", padx=16, pady=2)
            tk.Radiobutton(r, text=f"🚚  {n}", variable=self.ship_var, value=i, bg=WHITE, activebackground=WHITE,
                           font=(FONT, 10, "bold"), command=self.refresh_co, anchor="w").pack(side="left")
            tk.Label(r, text=est, bg=WHITE, fg=MUTED, font=(FONT, 9)).pack(side="left", padx=10)
            tk.Label(r, text=rupiah(cost), bg=WHITE, fg=TEXT, font=(FONT, 10, "bold")).pack(side="right")
        tk.Frame(c2, bg=WHITE, height=8).pack()

        # 3. Pembayaran
        c3 = card("3. Metode Pembayaran")
        for i, (n, _, emo) in enumerate(PAYMENTS):
            tk.Radiobutton(c3, text=f"{emo}  {n}", variable=self.pay_var, value=i, bg=WHITE, activebackground=WHITE,
                           font=(FONT, 10), anchor="w").pack(fill="x", padx=16, pady=1)
        tk.Frame(c3, bg=WHITE, height=8).pack()

        # Ringkasan
        self.co_box = tk.Frame(right, bg=WHITE, highlightbackground=BORDER, highlightthickness=1, width=340)
        self.co_box.pack()
        self.co_body = tk.Frame(self.co_box, bg=WHITE)
        self.refresh_co()

    def refresh_co(self):
        for w in self.co_box.winfo_children():
            w.destroy()
        tk.Label(self.co_box, text="Ringkasan Pesanan", bg=WHITE, fg=TEXT, font=(FONT, 12, "bold")).pack(anchor="w", padx=16, pady=(14, 6))
        for pid, q in self.cart.items():
            r = tk.Frame(self.co_box, bg=WHITE)
            r.pack(fill="x", padx=16, pady=1)
            tk.Label(r, text=f"{q}× {PRODUCTS[pid]['name'][:30]}", bg=WHITE, fg=MUTED, font=(FONT, 9)).pack(side="left")
            tk.Label(r, text=rupiah(PRODUCTS[pid]["price"] * q), bg=WHITE, fg=TEXT, font=(FONT, 9)).pack(side="right")
        tk.Frame(self.co_box, bg=BORDER, height=1).pack(fill="x", padx=16, pady=6)
        self._voucher_box(self.co_box, self.refresh_co)
        self._summary(self.co_box, self.calc(SHIPPING[self.ship_var.get()][2]))
        button(self.co_box, "Bayar Sekarang", self.place_order, bg=ORANGE, size=12, pady=11).pack(fill="x", padx=16, pady=(6, 16))

    def place_order(self):
        f = {k: v.get().strip() for k, v in self.form.items()}
        if not f["nama"] or len(f["alamat"]) < 8 or not f["kota"]:
            return messagebox.showwarning("Alamat belum lengkap", "Lengkapi nama, alamat (min. 8 karakter) dan kota.")
        if not f["telp"].isdigit() or not 9 <= len(f["telp"]) <= 14:
            return messagebox.showwarning("Telepon tidak valid", "Nomor telepon harus berupa angka (9-14 digit).")
        if not f["pos"].isdigit() or len(f["pos"]) != 5:
            return messagebox.showwarning("Kode pos tidak valid", "Kode pos harus 5 digit angka.")

        top = tk.Toplevel(self)
        top.title("Memproses")
        top.configure(bg=WHITE)
        top.transient(self)
        top.overrideredirect(True)
        self.center(top, 340, 130)
        top.grab_set()
        tk.Label(top, text="Memproses pesananmu...", bg=WHITE, fg=TEXT, font=(FONT, 12, "bold")).pack(pady=(26, 10))
        pb = ttk.Progressbar(top, mode="indeterminate", length=260, style="Blue.Horizontal.TProgressbar")
        pb.pack()
        pb.start(12)
        self.after(1600, lambda: (pb.stop(), top.destroy(), self._finish_order(f)))

    def _finish_order(self, f):
        ship = SHIPPING[self.ship_var.get()]
        pay = PAYMENTS[self.pay_var.get()]
        t = self.calc(ship[2])
        now = datetime.datetime.now()
        order = {
            "no": "GM" + now.strftime("%y%m%d") + str(random.randint(100000, 999999)),
            "date": now, "deadline": now + datetime.timedelta(hours=24),
            "items": [(PRODUCTS[i]["name"], q, PRODUCTS[i]["price"]) for i, q in self.cart.items()],
            "t": t, "ship": ship, "pay": pay, "addr": f, "status": 0,
            "email": self.user["email"] if self.user else "",
            "va": "8077" + "".join(str(random.randint(0, 9)) for _ in range(12)),
        }
        self.orders.insert(0, order)
        self.cart.clear()
        self.voucher = None
        self.update_header()
        self.show_success(order)

    # ------------------------------------------------ SUKSES / STATUS
    STEPS = ["Menunggu Pembayaran", "Dibayar", "Diproses", "Dikirim", "Selesai"]

    def show_success(self, o):
        self.clear()
        box = tk.Frame(self.page, bg=WHITE, highlightbackground=BORDER, highlightthickness=1, width=CONTENT_W)
        box.pack(fill="x")
        c = tk.Canvas(box, width=90, height=90, bg=WHITE, highlightthickness=0)
        c.pack(pady=(24, 0))
        c.create_oval(5, 5, 85, 85, fill=GREEN, outline="")
        c.create_line(26, 46, 40, 60, 64, 30, fill="white", width=7, capstyle="round", joinstyle="round")
        tk.Label(box, text="Pesanan Berhasil Dibuat!", bg=WHITE, fg=TEXT, font=(FONT, 20, "bold")).pack(pady=(8, 0))
        tk.Label(box, text=f"No. Pesanan: {o['no']}", bg=WHITE, fg=BLUE, font=(FONT, 12, "bold")).pack()
        tk.Label(box, text=f"Total: {rupiah(o['t']['total'])}", bg=WHITE, fg=RED, font=(FONT, 18, "bold")).pack(pady=4)
        tk.Label(box, text=f"Bayar sebelum {o['deadline'].strftime('%d %b %Y, %H:%M')} WIB", bg=WHITE, fg=MUTED, font=(FONT, 10)).pack()

        info = tk.Frame(box, bg=BG)
        info.pack(pady=14, padx=40, fill="x")
        kind = o["pay"][1]
        tk.Label(info, text=f"{o['pay'][2]}  {o['pay'][0]}", bg=BG, fg=TEXT, font=(FONT, 12, "bold")).pack(pady=(12, 4))
        if kind == "va":
            tk.Label(info, text="Nomor Virtual Account", bg=BG, fg=MUTED, font=(FONT, 9)).pack()
            tk.Label(info, text=" ".join(o["va"][i:i + 4] for i in range(0, 16, 4)), bg=BG, fg=BLUE, font=("Courier", 20, "bold")).pack(pady=4)
            tk.Label(info, text="Transfer melalui ATM, m-banking, atau internet banking.", bg=BG, fg=MUTED, font=(FONT, 9)).pack(pady=(0, 12))
        elif kind == "qr":
            q = tk.Canvas(info, width=170, height=170, bg=WHITE, highlightthickness=1, highlightbackground=BORDER)
            q.pack(pady=6)
            self._fake_qr(q, o["no"])
            tk.Label(info, text="Scan kode QR dengan aplikasi pembayaranmu.", bg=BG, fg=MUTED, font=(FONT, 9)).pack(pady=(0, 12))
        elif kind == "store":
            tk.Label(info, text="Kode Pembayaran", bg=BG, fg=MUTED, font=(FONT, 9)).pack()
            tk.Label(info, text="GM" + o["va"][-8:], bg=BG, fg=BLUE, font=("Courier", 22, "bold")).pack(pady=4)
            tk.Label(info, text="Tunjukkan kode ini ke kasir Alfamart / Indomaret.", bg=BG, fg=MUTED, font=(FONT, 9)).pack(pady=(0, 12))
        else:
            tk.Label(info, text="Pembayaran kartu diverifikasi melalui halaman 3D Secure bank penerbit.", bg=BG, fg=MUTED, font=(FONT, 9)).pack(pady=(0, 12))

        # pelacak status
        self.track = tk.Canvas(box, width=900, height=90, bg=WHITE, highlightthickness=0)
        self.track.pack(pady=4)
        self._draw_track(o)
        row = tk.Frame(box, bg=WHITE)
        row.pack(pady=(4, 24))
        self.sim_btn = button(row, "Simulasikan Langkah Berikutnya ▶", lambda: self._advance(o), bg=ORANGE, pady=10)
        self.sim_btn.pack(side="left", padx=6)
        b = button(row, "Lanjut Belanja", self.show_home, bg=WHITE, fg=BLUE, pady=9)
        b.config(highlightbackground=BLUE, highlightthickness=1)
        b.bind("<Leave>", lambda e: b.config(bg=WHITE))
        b.pack(side="left", padx=6)

    def _draw_track(self, o):
        cv = self.track
        cv.delete("all")
        n = len(self.STEPS)
        for i, s in enumerate(self.STEPS):
            x = 90 + i * 180
            done = i <= o["status"]
            if i < n - 1:
                cv.create_line(x, 32, x + 180, 32, fill=GREEN if i < o["status"] else BORDER, width=4)
            cv.create_oval(x - 14, 18, x + 14, 46, fill=GREEN if done else WHITE, outline=GREEN if done else BORDER, width=3)
            cv.create_text(x, 32, text="✓" if done else str(i + 1), fill="white" if done else MUTED, font=(FONT, 10, "bold"))
            cv.create_text(x, 68, text=s, fill=TEXT if done else MUTED, font=(FONT, 9, "bold" if done else "normal"))

    def _advance(self, o):
        if o["status"] < len(self.STEPS) - 1:
            o["status"] += 1
            self._draw_track(o)
            self.toast(f"Status pesanan: {self.STEPS[o['status']]}")
        if o["status"] == len(self.STEPS) - 1:
            self.sim_btn.config(text="Pesanan Selesai ✔", bg=GREEN)
            self.sim_btn.unbind("<Button-1>")

    @staticmethod
    def _fake_qr(cv, seed):
        rnd = random.Random(seed)
        n, s = 25, 6
        off = (170 - n * s) // 2
        for r in range(n):
            for c in range(n):
                finder = (r < 7 and (c < 7 or c >= n - 7)) or (r >= n - 7 and c < 7)
                if finder:
                    rr, cc = r % (n - 7) if r >= n - 7 else r, c if c < 7 else c - (n - 7)
                    on = rr in (0, 6) or cc in (0, 6) or (2 <= rr <= 4 and 2 <= cc <= 4)
                else:
                    on = rnd.random() > 0.5
                if on:
                    cv.create_rectangle(off + c * s, off + r * s, off + (c + 1) * s, off + (r + 1) * s, fill="black", outline="")

    def show_orders(self):
        if not self.user:
            self.dlg_login(after=self.show_orders)
            return
        self.clear()
        mine = [o for o in self.orders if o.get("email") == self.user["email"]]
        tk.Label(self.page, text="Pesanan Saya", bg=BG, fg=TEXT, font=(FONT, 20, "bold")).pack(anchor="w", pady=(0, 8))
        if not mine:
            tk.Label(self.page, text="📦\nBelum ada pesanan.", bg=WHITE, fg=MUTED, font=(FONT, 13), width=80, pady=70,
                     highlightbackground=BORDER, highlightthickness=1).pack()
            return
        for o in mine:
            r = tk.Frame(self.page, bg=WHITE, highlightbackground=BORDER, highlightthickness=1, width=CONTENT_W)
            r.pack(fill="x", pady=5)
            top = tk.Frame(r, bg=WHITE)
            top.pack(fill="x", padx=16, pady=(12, 4))
            tk.Label(top, text=o["no"], bg=WHITE, fg=BLUE, font=(FONT, 11, "bold")).pack(side="left")
            tk.Label(top, text=f" {self.STEPS[o['status']]} ", bg=GREEN if o["status"] else ORANGE, fg="white", font=(FONT, 9, "bold")).pack(side="right")
            tk.Label(r, text=o["date"].strftime("%d %b %Y %H:%M") + f"  •  {o['pay'][0]}  •  {o['ship'][0]}", bg=WHITE, fg=MUTED, font=(FONT, 9)).pack(anchor="w", padx=16)
            for n, q, pr in o["items"]:
                tk.Label(r, text=f"{q}× {n}  —  {rupiah(pr * q)}", bg=WHITE, fg=TEXT, font=(FONT, 10)).pack(anchor="w", padx=16)
            bt = tk.Frame(r, bg=WHITE)
            bt.pack(fill="x", padx=16, pady=10)
            tk.Label(bt, text=f"Total: {rupiah(o['t']['total'])}", bg=WHITE, fg=RED, font=(FONT, 12, "bold")).pack(side="left")
            button(bt, "Lihat Detail", lambda o=o: self.show_success(o), pady=5, padx=14).pack(side="right")

    # ------------------------------------------------------- DIALOG INFO
    def dlg_store(self):
        messagebox.showinfo("Toko Kami",
                            "Gramedia.com (Online Store)\nJalan Palmerah Selatan no.14, Lantai 1, RT.3/RW.2\n"
                            "Jakarta Pusat, DKI Jakarta 10270\n\nJam operasional online: 24 jam.")

    def dlg_contact(self):
        messagebox.showinfo("Hubungi Kami",
                            "Customer Service Gramedia.com\nWhatsApp: +62 811-1450-436\n\nSenin - Minggu, 08.00 - 21.00 WIB")


if __name__ == "__main__":
    App().mainloop()