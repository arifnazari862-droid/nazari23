import json
import math
import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import uuid


# ==============================================================================
# 1. DOMAIN MODELS (OBJECT-ORIENTED PROGRAMMING)
# ==============================================================================

class UserAccount:
    """Merepresentasikan akun pengguna (Pasien/User atau Admin)."""

    def __init__(self, username: str, password: str, full_name: str, role: str = "user", phone: str = ""):
        self.username = username
        self.password = password
        self.full_name = full_name
        self.role = role  # "user" atau "admin"
        self.phone = phone

    def to_dict(self) -> dict:
        return {
            "username": self.username,
            "password": self.password,
            "full_name": self.full_name,
            "role": self.role,
            "phone": self.phone,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "UserAccount":
        return cls(
            username=data["username"],
            password=data["password"],
            full_name=data["full_name"],
            role=data.get("role", "user"),
            phone=data.get("phone", ""),
        )


class Doctor:
    """Merepresentasikan data dokter di klinik."""

    def __init__(self, doc_id: str, name: str, specialty: str, schedule: str, room: str, available: bool = True):
        self.doc_id = doc_id
        self.name = name
        self.specialty = specialty
        self.schedule = schedule
        self.room = room
        self.available = available

    def to_dict(self) -> dict:
        return {
            "doc_id": self.doc_id,
            "name": self.name,
            "specialty": self.specialty,
            "schedule": self.schedule,
            "room": self.room,
            "available": self.available,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Doctor":
        return cls(
            doc_id=data["doc_id"],
            name=data["name"],
            specialty=data["specialty"],
            schedule=data["schedule"],
            room=data["room"],
            available=data.get("available", True),
        )


class Medicine:
    """Merepresentasikan data obat beserta gambar dan gaya visualnya."""

    def __init__(
        self,
        med_id: str,
        name: str,
        category: str,
        price: int,
        stock: int,
        description: str,
        image_path: str = "",
        accent_color: str = "#0D9488",
        form_type: str = "capsule",
    ):
        self.med_id = med_id
        self.name = name
        self.category = category
        self.price = price
        self.stock = stock
        self.description = description
        self.image_path = image_path
        self.accent_color = accent_color
        self.form_type = form_type  # "capsule", "blister", "bottle", "supplement"

    def to_dict(self) -> dict:
        return {
            "med_id": self.med_id,
            "name": self.name,
            "category": self.category,
            "price": self.price,
            "stock": self.stock,
            "description": self.description,
            "image_path": self.image_path,
            "accent_color": self.accent_color,
            "form_type": self.form_type,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Medicine":
        return cls(
            med_id=data["med_id"],
            name=data["name"],
            category=data["category"],
            price=int(data["price"]),
            stock=int(data["stock"]),
            description=data.get("description", ""),
            image_path=data.get("image_path", ""),
            accent_color=data.get("accent_color", "#0D9488"),
            form_type=data.get("form_type", "capsule"),
        )


class ConsultationRecord:
    """Merepresentasikan sesi konsultasi dan riwayat konsultasi."""

    def __init__(
        self,
        consult_id: str,
        patient_username: str,
        patient_name: str,
        doctor_name: str,
        complaint: str,
        response: str = "Menunggu tanggapan dokter...",
        status: str = "Menunggu",
        created_at: str = "",
    ):
        self.consult_id = consult_id
        self.patient_username = patient_username
        self.patient_name = patient_name
        self.doctor_name = doctor_name
        self.complaint = complaint
        self.response = response
        self.status = status
        self.created_at = created_at

    def to_dict(self) -> dict:
        return {
            "consult_id": self.consult_id,
            "patient_username": self.patient_username,
            "patient_name": self.patient_name,
            "doctor_name": self.doctor_name,
            "complaint": self.complaint,
            "response": self.response,
            "status": self.status,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "ConsultationRecord":
        return cls(
            consult_id=data["consult_id"],
            patient_username=data["patient_username"],
            patient_name=data["patient_name"],
            doctor_name=data["doctor_name"],
            complaint=data["complaint"],
            response=data.get("response", "Menunggu tanggapan dokter..."),
            status=data.get("status", "Menunggu"),
            created_at=data.get("created_at", ""),
        )


class CheckupRecord:
    """Merepresentasikan jadwal check-up sekaligus riwayat pemeriksaan."""

    def __init__(
        self,
        checkup_id: str,
        patient_username: str,
        patient_name: str,
        package_name: str,
        doctor_name: str,
        checkup_date: str,
        checkup_time: str,
        status: str = "Terjadwal",
        result_notes: str = "Belum ada hasil pemeriksaan",
    ):
        self.checkup_id = checkup_id
        self.patient_username = patient_username
        self.patient_name = patient_name
        self.package_name = package_name
        self.doctor_name = doctor_name
        self.checkup_date = checkup_date
        self.checkup_time = checkup_time
        self.status = status
        self.result_notes = result_notes

    def to_dict(self) -> dict:
        return {
            "checkup_id": self.checkup_id,
            "patient_username": self.patient_username,
            "patient_name": self.patient_name,
            "package_name": self.package_name,
            "doctor_name": self.doctor_name,
            "checkup_date": self.checkup_date,
            "checkup_time": self.checkup_time,
            "status": self.status,
            "result_notes": self.result_notes,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "CheckupRecord":
        return cls(
            checkup_id=data["checkup_id"],
            patient_username=data["patient_username"],
            patient_name=data["patient_name"],
            package_name=data["package_name"],
            doctor_name=data["doctor_name"],
            checkup_date=data["checkup_date"],
            checkup_time=data["checkup_time"],
            status=data.get("status", "Terjadwal"),
            result_notes=data.get("result_notes", "Belum ada hasil pemeriksaan"),
        )


class MedicineOrderRecord:
    """Merepresentasikan riwayat transaksi / pengambilan obat."""

    def __init__(
        self,
        order_id: str,
        patient_username: str,
        patient_name: str,
        medicine_name: str,
        quantity: int,
        total_price: int,
        ordered_at: str,
        status: str = "Selesai",
    ):
        self.order_id = order_id
        self.patient_username = patient_username
        self.patient_name = patient_name
        self.medicine_name = medicine_name
        self.quantity = quantity
        self.total_price = total_price
        self.ordered_at = ordered_at
        self.status = status

    def to_dict(self) -> dict:
        return {
            "order_id": self.order_id,
            "patient_username": self.patient_username,
            "patient_name": self.patient_name,
            "medicine_name": self.medicine_name,
            "quantity": self.quantity,
            "total_price": self.total_price,
            "ordered_at": self.ordered_at,
            "status": self.status,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "MedicineOrderRecord":
        return cls(
            order_id=data["order_id"],
            patient_username=data["patient_username"],
            patient_name=data["patient_name"],
            medicine_name=data["medicine_name"],
            quantity=int(data["quantity"]),
            total_price=int(data["total_price"]),
            ordered_at=data["ordered_at"],
            status=data.get("status", "Selesai"),
        )


# ==============================================================================
# 2. ASSET GENERATOR & DATA REPOSITORY
# ==============================================================================

class MedicineAssetManager:
    """Menyiapkan ilustrasi estetis berbagai bentuk sediaan obat & memuat gambar."""

    def __init__(self, assets_dir: str = "assets_obat"):
        self.assets_dir = assets_dir
        os.makedirs(self.assets_dir, exist_ok=True)
        self._photo_cache = {}

    @staticmethod
    def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
        hex_color = hex_color.lstrip("#")
        return tuple(int(hex_color[i : i + 2], 16) for i in (0, 2, 4))

    def ensure_default_medicine_image(
        self,
        med_id: str,
        label: str,
        accent_hex: str = "#0D9488",
        form_type: str = "capsule",
        force_overwrite: bool = False,
    ) -> str:
        """Membuat gambar ilustrasi obat (.png) modern sesuai jenis sediaan."""
        filename = f"{med_id.lower()}.png"
        filepath = os.path.join(self.assets_dir, filename)
        if os.path.exists(filepath) and not force_overwrite:
            return filepath

        w, h = 240, 145
        r1, g1, b1 = (240, 253, 250)  # Mint soft
        r2, g2, b2 = (224, 242, 254)  # Sky soft
        ar, ag, ab = self._hex_to_rgb(accent_hex)
        dark_r, dark_g, dark_b = max(0, ar - 45), max(0, ag - 45), max(0, ab - 45)

        try:
            from PIL import Image, ImageDraw

            img = Image.new("RGB", (w, h), (r1, g1, b1))
            draw = ImageDraw.Draw(img)

            # Gradasi lembut diagonal-horizontal
            for x in range(w):
                t = x / max(1, w - 1)
                rr = int(r1 * (1 - t) + r2 * t)
                gg = int(g1 * (1 - t) + g2 * t)
                bb = int(b1 * (1 - t) + b2 * t)
                draw.line([(x, 0), (x, h)], fill=(rr, gg, bb))

            # Lingkaran dekoratif latar belakang
            draw.ellipse([168, -28, 265, 68], fill=(ar, ag, ab))
            draw.ellipse([-24, 92, 68, 184], fill=(dark_r, dark_g, dark_b))

            if form_type == "blister":
                # Strip blister tablet modern
                draw.rounded_rectangle([52, 24, 188, 96], radius=12, fill=(255, 255, 255), outline=(ar, ag, ab), width=2)
                for row_y in (42, 74):
                    for col_x in (76, 120, 164):
                        draw.ellipse([col_x - 11, row_y - 11, col_x + 11, row_y + 11], fill=(ar, ag, ab))
                        draw.ellipse([col_x - 7, row_y - 7, col_x + 2, row_y + 2], fill=(255, 255, 255))
            elif form_type == "bottle":
                # Botol sirup / obat cair
                draw.rounded_rectangle([104, 18, 136, 36], radius=4, fill=(dark_r, dark_g, dark_b))
                draw.rounded_rectangle([82, 34, 158, 106], radius=14, fill=(255, 255, 255), outline=(ar, ag, ab), width=2)
                draw.rectangle([86, 56, 154, 86], fill=(ar, ag, ab))
                draw.line([(96, 66), (144, 66)], fill=(255, 255, 255), width=2)
                draw.line([(104, 75), (136, 75)], fill=(224, 242, 254), width=2)
            elif form_type == "supplement":
                # Botol suplemen / vitamin dengan aksen hangat & hijau
                draw.rounded_rectangle([102, 16, 138, 34], radius=5, fill=(dark_r, dark_g, dark_b))
                draw.rounded_rectangle([80, 32, 160, 108], radius=16, fill=(ar, ag, ab), outline=(255, 255, 255), width=2)
                draw.rectangle([84, 52, 156, 88], fill=(255, 255, 255))
                # Ikon bintang/plus kesehatan
                draw.rectangle([117, 58, 123, 82], fill=(ar, ag, ab))
                draw.rectangle([108, 67, 132, 73], fill=(ar, ag, ab))
            else:
                # Kapsul dua warna miring estetik
                draw.rounded_rectangle([56, 40, 124, 82], radius=20, fill=(ar, ag, ab), outline=(255, 255, 255), width=2)
                draw.rounded_rectangle([116, 40, 184, 82], radius=20, fill=(255, 255, 255), outline=(ar, ag, ab), width=2)
                draw.rectangle([114, 42, 126, 80], fill=(ar, ag, ab))

            # Label nama obat di bagian bawah gambar
            draw.rounded_rectangle([20, 114, 220, 136], radius=8, fill=(255, 255, 255))
            draw.text((30, 119), label[:26], fill=(15, 23, 42))

            img.save(filepath, "PNG")
            return filepath
        except ImportError:
            img = tk.PhotoImage(width=w, height=h)
            for x in range(w):
                t = x / max(1, w - 1)
                rr = int(r1 * (1 - t) + r2 * t)
                gg = int(g1 * (1 - t) + g2 * t)
                bb = int(b1 * (1 - t) + b2 * t)
                img.put(f"#{rr:02x}{gg:02x}{bb:02x}", to=(x, 0, x + 1, h))
            img.put(accent_hex, to=(60, 40, 180, 84))
            img.put("#FFFFFF", to=(120, 42, 178, 82))
            img.write(filepath, format="png")
            return filepath

    def load_photo(self, image_path: str, size: tuple[int, int] = (200, 120)):
        """Memuat gambar obat ke format Tkinter dengan kualitas halus."""
        cache_key = f"{image_path}_{size[0]}x{size[1]}"
        if cache_key in self._photo_cache:
            return self._photo_cache[cache_key]

        if image_path and os.path.exists(image_path):
            try:
                from PIL import Image, ImageTk

                pil_img = Image.open(image_path).convert("RGBA")
                pil_img = pil_img.resize(size, Image.Resampling.LANCZOS)
                tk_img = ImageTk.PhotoImage(pil_img)
                self._photo_cache[cache_key] = tk_img
                return tk_img
            except ImportError:
                try:
                    raw = tk.PhotoImage(file=image_path)
                    w, h = raw.width(), raw.height()
                    sx = max(1, round(w / size[0]))
                    sy = max(1, round(h / size[1]))
                    if sx > 1 or sy > 1:
                        raw = raw.subsample(sx, sy)
                    self._photo_cache[cache_key] = raw
                    return raw
                except tk.TclError:
                    pass
        return None


class ClinicRepository:
    """Mengelola penyimpanan dan pemuatan data klinik ke/dari file JSON."""

    def __init__(self, data_file: str = "klinik_data.json", asset_manager: MedicineAssetManager | None = None):
        self.data_file = data_file
        self.assets = asset_manager or MedicineAssetManager()
        self.users: list[UserAccount] = []
        self.doctors: list[Doctor] = []
        self.medicines: list[Medicine] = []
        self.consultations: list[ConsultationRecord] = []
        self.checkups: list[CheckupRecord] = []
        self.orders: list[MedicineOrderRecord] = []
        self.load_or_seed()

    def _seed_defaults(self):
        self.users = [
            UserAccount("admin", "admin123", "Dr. Hendra Wijaya (Admin Klinik)", "admin", "0812-0000-1111"),
            UserAccount("pasien", "pasien123", "Siti Rahmawati", "user", "0813-5555-7777"),
        ]
        self.doctors = [
            Doctor("DOC-01", "dr. Aditya Pratama, Sp.PD", "Penyakit Dalam", "Senin - Jumat (08:00 - 14:00)", "Poli 01", True),
            Doctor("DOC-02", "dr. Maya Kusuma, Sp.A", "Kesehatan Anak", "Senin - Sabtu (10:00 - 16:00)", "Poli 02", True),
            Doctor("DOC-03", "dr. Bagas Nugroho, Sp.JP", "Jantung & Pembuluh Darah", "Selasa & Kamis (13:00 - 18:00)", "Poli 03", True),
            Doctor("DOC-04", "drg. Nadia Paramita", "Kesehatan Gigi & Mulut", "Rabu - Sabtu (09:00 - 15:00)", "Poli Gigi", True),
        ]

        raw_meds = [
            ("MED-01", "Paracetamol 500mg", "Analgesik & Antipiretik", 15000, 85, "Meredakan demam dan nyeri ringan hingga sedang.", "#0D9488", "blister"),
            ("MED-02", "Amoxicillin 500mg", "Antibiotik", 28000, 50, "Antibiotik spektrum luas sesuai anjuran dokter.", "#0284C7", "capsule"),
            ("MED-03", "Cetirizine 10mg", "Antihistamin / Alergi", 22000, 60, "Mengatasi bersin, pilek, dan gatal akibat alergi.", "#0EA5E9", "blister"),
            ("MED-04", "Omeprazole 20mg", "Saluran Cerna", 32000, 40, "Mengurangi produksi asam lambung berlebih dan maag.", "#0F766E", "capsule"),
            ("MED-05", "Vitamin C 1000mg", "Suplemen & Imunitas", 35000, 95, "Membantu menjaga daya tahan tubuh harian.", "#059669", "supplement"),
            ("MED-06", "Sirup Batuk & Flu Herbal", "Respirasi & Tenggorokan", 29000, 55, "Melegakan tenggorokan dan meredakan batuk berdahak.", "#0369A1", "bottle"),
        ]

        self.medicines = []
        for med_id, name, cat, price, stock, desc, color, form_type in raw_meds:
            img_path = self.assets.ensure_default_medicine_image(med_id, name, color, form_type)
            self.medicines.append(Medicine(med_id, name, cat, price, stock, desc, img_path, color, form_type))

        self.consultations = [
            ConsultationRecord(
                "CNS-101",
                "pasien",
                "Siti Rahmawati",
                "dr. Aditya Pratama, Sp.PD",
                "Nyeri ulu hati dan perut terasa kembung sejak 2 hari terakhir.",
                "Disarankan makan teratur porsi kecil, hindari pedas/asam, dan konsumsi obat lambung sesuai petunjuk.",
                "Selesai",
                "2026-12-08 09:30",
            )
        ]

        self.checkups = [
            CheckupRecord(
                "CHK-201",
                "pasien",
                "Siti Rahmawati",
                "Medical Check-Up Dasar (Darah Rutin & Tensi)",
                "dr. Aditya Pratama, Sp.PD",
                "2026-12-15",
                "09:00",
                "Terjadwal",
                "Menunggu pemeriksaan",
            ),
            CheckupRecord(
                "CHK-200",
                "pasien",
                "Siti Rahmawati",
                "Pemeriksaan Tekanan Darah & Gula Darah",
                "dr. Bagas Nugroho, Sp.JP",
                "2026-11-28",
                "13:30",
                "Selesai",
                "TD 118/76 mmHg, Gula Darah Puasa 92 mg/dL (Normal).",
            ),
        ]

        self.orders = [
            MedicineOrderRecord(
                "ORD-301",
                "pasien",
                "Siti Rahmawati",
                "Omeprazole 20mg",
                1,
                32000,
                "2026-12-08 10:05",
                "Selesai",
            )
        ]

    def load_or_seed(self):
        if not os.path.exists(self.data_file):
            self._seed_defaults()
            self.save()
            return

        try:
            with open(self.data_file, "r", encoding="utf-8") as f:
                payload = json.load(f)

            self.users = [UserAccount.from_dict(u) for u in payload.get("users", [])]
            self.doctors = [Doctor.from_dict(d) for d in payload.get("doctors", [])]
            self.medicines = []
            for m in payload.get("medicines", []):
                med = Medicine.from_dict(m)
                if not med.image_path or not os.path.exists(med.image_path):
                    med.image_path = self.assets.ensure_default_medicine_image(
                        med.med_id, med.name, med.accent_color, med.form_type
                    )
                self.medicines.append(med)
            self.consultations = [ConsultationRecord.from_dict(c) for c in payload.get("consultations", [])]
            self.checkups = [CheckupRecord.from_dict(k) for k in payload.get("checkups", [])]
            self.orders = [MedicineOrderRecord.from_dict(o) for o in payload.get("orders", [])]

            if not self.users or not self.doctors or not self.medicines:
                self._seed_defaults()
                self.save()
        except (json.JSONDecodeError, KeyError, TypeError):
            self._seed_defaults()
            self.save()

    def regenerate_default_medicine_images(self):
        """Membuat ulang seluruh gambar obat bawaan dengan gaya visual terbaru."""
        default_forms = {
            "MED-01": "blister",
            "MED-02": "capsule",
            "MED-03": "blister",
            "MED-04": "capsule",
            "MED-05": "supplement",
            "MED-06": "bottle",
        }
        for med in self.medicines:
            ftype = default_forms.get(med.med_id, med.form_type)
            med.form_type = ftype
            med.image_path = self.assets.ensure_default_medicine_image(
                med.med_id, med.name, med.accent_color, ftype, force_overwrite=True
            )
        self.assets._photo_cache.clear()
        self.save()

    def save(self):
        payload = {
            "users": [u.to_dict() for u in self.users],
            "doctors": [d.to_dict() for d in self.doctors],
            "medicines": [m.to_dict() for m in self.medicines],
            "consultations": [c.to_dict() for c in self.consultations],
            "checkups": [k.to_dict() for k in self.checkups],
            "orders": [o.to_dict() for o in self.orders],
        }
        with open(self.data_file, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)

    def authenticate(self, username: str, password: str) -> UserAccount | None:
        for user in self.users:
            if user.username.lower() == username.strip().lower() and user.password == password:
                return user
        return None

    def register_user(self, username: str, password: str, full_name: str, phone: str) -> tuple[bool, str]:
        clean_user = username.strip()
        clean_name = full_name.strip()
        if len(clean_user) < 3:
            return False, "Username minimal 3 karakter."
        if len(password) < 4:
            return False, "Password minimal 4 karakter."
        if not clean_name:
            return False, "Nama lengkap wajib diisi."
        if any(u.username.lower() == clean_user.lower() for u in self.users):
            return False, "Username sudah terdaftar, gunakan username lain."

        new_account = UserAccount(clean_user, password, clean_name, role="user", phone=phone.strip())
        self.users.append(new_account)
        self.save()
        return True, "Registrasi berhasil! Silakan login menggunakan akun baru Anda."


# ==============================================================================
# 3. MODERN CLINIC THEME & ESTHETIC GRADIENT WIDGETS
# ==============================================================================

class ClinicTheme:
    """Palet warna modern & estetik khas klinik kesehatan (Soft Mint, Teal, Slate)."""

    BG_APP = "#F4F8F9"
    BG_SURFACE = "#FFFFFF"
    BG_SOFT = "#EDF7F6"
    BG_TINT_BLUE = "#EFF6FF"

    SIDEBAR_BG = "#0D3B4C"
    SIDEBAR_HOVER = "#145369"
    SIDEBAR_ACTIVE = "#0F766E"
    SIDEBAR_TEXT = "#E6F4F1"

    GRAD_TEAL_START = "#0F766E"
    GRAD_TEAL_END = "#0284C7"
    GRAD_MINT_START = "#0D9488"
    GRAD_MINT_END = "#10B981"

    TEXT_PRIMARY = "#0F172A"
    TEXT_SECONDARY = "#475569"
    TEXT_MUTED = "#64748B"

    BORDER_SUBTLE = "#E2E8F0"
    BORDER_ACCENT = "#CCFBF1"

    SUCCESS = "#059669"
    WARNING = "#D97706"
    DANGER = "#E11D48"
    INFO = "#0284C7"


def format_rupiah(amount: int) -> str:
    return f"Rp {amount:,.0f}".replace(",", ".")


class GradientCanvas(tk.Canvas):
    """Canvas modern dengan gradasi halus & ornamen geometris lembut."""

    def __init__(
        self,
        parent,
        color_start: str = ClinicTheme.GRAD_TEAL_START,
        color_end: str = ClinicTheme.GRAD_TEAL_END,
        height: int = 110,
        direction: str = "horizontal",
        **kwargs,
    ):
        super().__init__(parent, height=height, highlightthickness=0, bd=0, **kwargs)
        self.color_start = color_start
        self.color_end = color_end
        self.fixed_height = height
        self.direction = direction
        self.bind("<Configure>", self._redraw_gradient)

    @staticmethod
    def _interpolate_hex(c1: str, c2: str, t: float) -> str:
        c1 = c1.lstrip("#")
        c2 = c2.lstrip("#")
        r1, g1, b1 = int(c1[0:2], 16), int(c1[2:4], 16), int(c1[4:6], 16)
        r2, g2, b2 = int(c2[0:2], 16), int(c2[2:4], 16), int(c2[4:6], 16)
        r = int(r1 + (r2 - r1) * t)
        g = int(g1 + (g2 - g1) * t)
        b = int(b1 + (b2 - b1) * t)
        return f"#{r:02x}{g:02x}{b:02x}"

    def _redraw_gradient(self, _event=None):
        w = max(1, self.winfo_width())
        h = max(1, self.winfo_height())
        self.delete("grad_bar")

        if self.direction == "vertical":
            steps = max(1, h)
            for i in range(steps):
                t = i / max(1, steps - 1)
                col = self._interpolate_hex(self.color_start, self.color_end, t)
                self.create_line(0, i, w, i, fill=col, tags="grad_bar")
        else:
            steps = max(1, w)
            for i in range(steps):
                t = i / max(1, steps - 1)
                col = self._interpolate_hex(self.color_start, self.color_end, t)
                self.create_line(i, 0, i, h, fill=col, tags="grad_bar")

        self.tag_lower("grad_bar")


class GradientButton(tk.Canvas):
    """Tombol gradasi modern dengan sudut membulat lembut dan efek hover."""

    def __init__(
        self,
        parent,
        text: str,
        command,
        color_start: str = "#0D9488",
        color_end: str = "#0284C7",
        hover_start: str = "#0F766E",
        hover_end: str = "#0369A1",
        width: int = 180,
        height: int = 38,
        radius: int = 8,
        font=("Segoe UI", 10, "bold"),
    ):
        bg_parent = ClinicTheme.BG_SURFACE
        try:
            bg_parent = parent.cget("bg")
        except tk.TclError:
            pass

        super().__init__(
            parent,
            width=width,
            height=height,
            highlightthickness=0,
            bd=0,
            cursor="hand2",
            bg=bg_parent,
        )
        self.text = text
        self.command = command
        self.c1 = color_start
        self.c2 = color_end
        self.hc1 = hover_start
        self.hc2 = hover_end
        self.btn_w = width
        self.btn_h = height
        self.radius = min(radius, height // 2, width // 2)
        self.font = font
        self._hover = False

        self.bind("<Configure>", lambda _e: self._paint())
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)
        self._paint()

    def _on_enter(self, _event):
        self._hover = True
        self._paint()

    def _on_leave(self, _event):
        self._hover = False
        self._paint()

    def _on_click(self, _event):
        if callable(self.command):
            self.command()

    def _round_rect_coords(self, x1: int, y1: int, x2: int, y2: int, r: int) -> list[int]:
        pts = [
            x1 + r, y1,
            x2 - r, y1,
            x2, y1,
            x2, y1 + r,
            x2, y2 - r,
            x2, y2,
            x2 - r, y2,
            x1 + r, y2,
            x1, y2,
            x1, y2 - r,
            x1, y1 + r,
            x1, y1,
        ]
        return pts

    def _paint(self):
        self.delete("all")
        w = max(4, self.winfo_width() or self.btn_w)
        h = max(4, self.winfo_height() or self.btn_h)
        start = self.hc1 if self._hover else self.c1
        end = self.hc2 if self._hover else self.c2
        r = min(self.radius, h // 2 - 1, w // 2 - 1)

        # Strip gradasi lalu potong tepi sudut agar tampak membulat halus
        for x in range(w):
            t = x / max(1, w - 1)
            col = GradientCanvas._interpolate_hex(start, end, t)
            self.create_line(x, 0, x, h, fill=col)

        bg_mask = self.cget("bg")
        # Masking sudut membulat dengan poligon sudut latar belakang
        for cx, cy, sx, sy in [(0, 0, 1, 1), (w, 0, -1, 1), (0, h, 1, -1), (w, h, -1, -1)]:
            corner_poly = [
                cx, cy,
                cx + sx * r, cy,
                cx, cy + sy * r,
            ]
            self.create_polygon(corner_poly, fill=bg_mask, outline=bg_mask)

        # Busur sudut halus
        self.create_arc(0, 0, 2 * r, 2 * r, start=90, extent=90, fill=start, outline=start)
        self.create_arc(w - 2 * r, 0, w, 2 * r, start=0, extent=90, fill=end, outline=end)
        self.create_arc(0, h - 2 * r, 2 * r, h, start=180, extent=90, fill=start, outline=start)
        self.create_arc(w - 2 * r, h - 2 * r, w, h, start=270, extent=90, fill=end, outline=end)

        self.create_text(w // 2, h // 2, text=self.text, fill="#FFFFFF", font=self.font)


class ModernCard(tk.Frame):
    """Kartu kontainer modern dengan aksen garis tipis di atas & padding lega."""

    def __init__(self, parent, accent: str = "#0D9488", padx: int = 20, pady: int = 18, **kwargs):
        super().__init__(
            parent,
            bg=ClinicTheme.BG_SURFACE,
            highlightbackground=ClinicTheme.BORDER_SUBTLE,
            highlightthickness=1,
            **kwargs,
        )
        top_strip = tk.Frame(self, bg=accent, height=3)
        top_strip.pack(fill="x", side="top")

        self.body = tk.Frame(self, bg=ClinicTheme.BG_SURFACE, padx=padx, pady=pady)
        self.body.pack(fill="both", expand=True)


# ==============================================================================
# 4. AUTHENTICATION VIEW (LOGIN & REGISTER)
# ==============================================================================

class AuthView(tk.Frame):
    """Halaman Login & Register modern dengan gradasi khas klinik."""

    def __init__(self, parent, repo: ClinicRepository, on_login_success):
        super().__init__(parent, bg=ClinicTheme.BG_APP)
        self.repo = repo
        self.on_login_success = on_login_success
        self._mode = "login"
        self._build_ui()

    def _build_ui(self):
        left_panel = GradientCanvas(
            self,
            color_start="#0D3B4C",
            color_end="#0D9488",
            direction="vertical",
        )
        left_panel.pack(side="left", fill="both", expand=True)
        left_panel.bind("<Configure>", lambda _e, c=left_panel: self._draw_left_branding(c))

        right_panel = tk.Frame(self, bg=ClinicTheme.BG_APP, padx=40, pady=32)
        right_panel.pack(side="right", fill="y")
        right_panel.configure(width=450)
        right_panel.pack_propagate(False)

        card = ModernCard(right_panel, accent="#0D9488", padx=26, pady=22)
        card.pack(fill="both", expand=True)
        body = card.body

        tk.Label(
            body,
            text="KLINIK SEHAT MEDIKA",
            font=("Segoe UI", 16, "bold"),
            fg=ClinicTheme.SIDEBAR_BG,
            bg=ClinicTheme.BG_SURFACE,
        ).pack(anchor="w")
        tk.Label(
            body,
            text="Portal Layanan Kesehatan Terpadu",
            font=("Segoe UI", 9),
            fg=ClinicTheme.TEXT_MUTED,
            bg=ClinicTheme.BG_SURFACE,
        ).pack(anchor="w", pady=(2, 16))

        # Switcher tab modern (tanpa border kotak bawaan Notebook)
        switcher = tk.Frame(body, bg="#F1F5F9", padx=4, pady=4)
        switcher.pack(fill="x", pady=(0, 18))

        self.btn_tab_login = tk.Button(
            switcher,
            text="Masuk",
            font=("Segoe UI", 9, "bold"),
            bd=0,
            pady=6,
            cursor="hand2",
            command=lambda: self._switch_mode("login"),
        )
        self.btn_tab_login.pack(side="left", fill="x", expand=True)

        self.btn_tab_reg = tk.Button(
            switcher,
            text="Daftar Baru",
            font=("Segoe UI", 9, "bold"),
            bd=0,
            pady=6,
            cursor="hand2",
            command=lambda: self._switch_mode("register"),
        )
        self.btn_tab_reg.pack(side="left", fill="x", expand=True)

        self.form_container = tk.Frame(body, bg=ClinicTheme.BG_SURFACE)
        self.form_container.pack(fill="both", expand=True)

        self._switch_mode("login")

    def _draw_left_branding(self, canvas: GradientCanvas):
        canvas._redraw_gradient()
        canvas.delete("brand")
        w = max(320, canvas.winfo_width())
        h = max(420, canvas.winfo_height())

        # Lingkaran & gelombang halus
        canvas.create_oval(w - 230, -70, w + 80, 240, fill="#14B8A6", outline="", stipple="gray50", tags="brand")
        canvas.create_oval(-90, h - 230, 170, h + 30, fill="#0284C7", outline="", stipple="gray50", tags="brand")

        cx = max(50, w // 2)
        cy = max(120, h // 2 - 48)

        # Emblem medis estetik
        canvas.create_oval(cx - 44, cy - 44, cx + 44, cy + 44, fill="#FFFFFF", outline="", tags="brand")
        canvas.create_rectangle(cx - 9, cy - 25, cx + 9, cy + 25, fill="#0D9488", outline="", tags="brand")
        canvas.create_rectangle(cx - 25, cy - 9, cx + 25, cy + 9, fill="#0D9488", outline="", tags="brand")

        canvas.create_text(
            cx,
            cy + 76,
            text="KLINIK SEHAT MEDIKA",
            fill="#FFFFFF",
            font=("Segoe UI", 22, "bold"),
            tags="brand",
        )
        canvas.create_text(
            cx,
            cy + 112,
            text="Konsultasi Dokter • Katalog Obat Bergambar • Jadwal Check-Up\nRekam Riwayat Medis Digital untuk Pasien & Admin Klinik",
            fill="#E0F2FE",
            font=("Segoe UI", 11),
            justify="center",
            tags="brand",
        )

    def _switch_mode(self, mode: str):
        self._mode = mode
        if mode == "login":
            self.btn_tab_login.configure(bg=ClinicTheme.BG_SURFACE, fg=ClinicTheme.GRAD_TEAL_START)
            self.btn_tab_reg.configure(bg="#F1F5F9", fg=ClinicTheme.TEXT_SECONDARY)
        else:
            self.btn_tab_reg.configure(bg=ClinicTheme.BG_SURFACE, fg=ClinicTheme.GRAD_TEAL_START)
            self.btn_tab_login.configure(bg="#F1F5F9", fg=ClinicTheme.TEXT_SECONDARY)

        for child in self.form_container.winfo_children():
            child.destroy()

        if mode == "login":
            self._render_login_form(self.form_container)
        else:
            self._render_register_form(self.form_container)

    def _render_login_form(self, parent):
        tk.Label(parent, text="Username", font=("Segoe UI", 9, "bold"), fg=ClinicTheme.TEXT_PRIMARY, bg=ClinicTheme.BG_SURFACE).pack(anchor="w")
        self.login_user_entry = ttk.Entry(parent, font=("Segoe UI", 10))
        self.login_user_entry.pack(fill="x", pady=(4, 12), ipady=5)

        tk.Label(parent, text="Password", font=("Segoe UI", 9, "bold"), fg=ClinicTheme.TEXT_PRIMARY, bg=ClinicTheme.BG_SURFACE).pack(anchor="w")
        self.login_pass_entry = ttk.Entry(parent, font=("Segoe UI", 10), show="•")
        self.login_pass_entry.pack(fill="x", pady=(4, 18), ipady=5)
        self.login_pass_entry.bind("<Return>", lambda _e: self._handle_login())

        GradientButton(
            parent,
            text="MASUK KE SISTEM",
            command=self._handle_login,
            width=320,
            height=40,
        ).pack(fill="x", pady=(0, 16))

        demo_box = tk.Frame(parent, bg=ClinicTheme.BG_SOFT, padx=14, pady=12)
        demo_box.pack(fill="x")
        tk.Label(
            demo_box,
            text="Akun Uji Coba:\n• Admin :  admin  /  admin123\n• Pasien:  pasien  /  pasien123",
            font=("Segoe UI", 9),
            fg=ClinicTheme.TEXT_SECONDARY,
            bg=ClinicTheme.BG_SOFT,
            justify="left",
        ).pack(anchor="w")

    def _render_register_form(self, parent):
        tk.Label(parent, text="Nama Lengkap", font=("Segoe UI", 9, "bold"), fg=ClinicTheme.TEXT_PRIMARY, bg=ClinicTheme.BG_SURFACE).pack(anchor="w")
        self.reg_name_entry = ttk.Entry(parent, font=("Segoe UI", 10))
        self.reg_name_entry.pack(fill="x", pady=(3, 9), ipady=4)

        tk.Label(parent, text="No. Telepon / WhatsApp", font=("Segoe UI", 9, "bold"), fg=ClinicTheme.TEXT_PRIMARY, bg=ClinicTheme.BG_SURFACE).pack(anchor="w")
        self.reg_phone_entry = ttk.Entry(parent, font=("Segoe UI", 10))
        self.reg_phone_entry.pack(fill="x", pady=(3, 9), ipady=4)

        tk.Label(parent, text="Username", font=("Segoe UI", 9, "bold"), fg=ClinicTheme.TEXT_PRIMARY, bg=ClinicTheme.BG_SURFACE).pack(anchor="w")
        self.reg_user_entry = ttk.Entry(parent, font=("Segoe UI", 10))
        self.reg_user_entry.pack(fill="x", pady=(3, 9), ipady=4)

        tk.Label(parent, text="Password", font=("Segoe UI", 9, "bold"), fg=ClinicTheme.TEXT_PRIMARY, bg=ClinicTheme.BG_SURFACE).pack(anchor="w")
        self.reg_pass_entry = ttk.Entry(parent, font=("Segoe UI", 10), show="•")
        self.reg_pass_entry.pack(fill="x", pady=(3, 14), ipady=4)

        GradientButton(
            parent,
            text="DAFTAR AKUN PASIEN",
            command=self._handle_register,
            color_start="#0284C7",
            color_end="#0D9488",
            width=320,
            height=40,
        ).pack(fill="x")

    def _handle_login(self):
        user = self.repo.authenticate(self.login_user_entry.get(), self.login_pass_entry.get())
        if not user:
            messagebox.showerror("Login Gagal", "Username atau password tidak sesuai.")
            return
        self.login_pass_entry.delete(0, "end")
        self.on_login_success(user)

    def _handle_register(self):
        ok, msg = self.repo.register_user(
            username=self.reg_user_entry.get(),
            password=self.reg_pass_entry.get(),
            full_name=self.reg_name_entry.get(),
            phone=self.reg_phone_entry.get(),
        )
        if not ok:
            messagebox.showwarning("Registrasi Gagal", msg)
            return

        messagebox.showinfo("Berhasil", msg)
        self._switch_mode("login")


# ==============================================================================
# 5. MAIN CLINIC WORKSPACE (DASHBOARD & ALL MODULES)
# ==============================================================================

class ClinicWorkspaceView(tk.Frame):
    """Workspace utama modern dengan sidebar navigasi, header gradasi, dan semua fitur klinik."""

    def __init__(self, parent, repo: ClinicRepository, current_user: UserAccount, on_logout):
        super().__init__(parent, bg=ClinicTheme.BG_APP)
        self.repo = repo
        self.current_user = current_user
        self.on_logout = on_logout
        self.nav_buttons: dict[str, tk.Button] = {}
        self.active_page_key = ""

        self._build_layout()
        self.show_page("dashboard")

    def _build_layout(self):
        sidebar = tk.Frame(self, bg=ClinicTheme.SIDEBAR_BG, width=238)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        side_banner = GradientCanvas(
            sidebar,
            color_start="#092B38",
            color_end="#0F766E",
            height=90,
            direction="horizontal",
        )
        side_banner.pack(fill="x")
        side_banner.bind("<Configure>", lambda _e, c=side_banner: self._draw_sidebar_header(c))

        role_badge = "ADMINISTRATOR" if self.current_user.role == "admin" else "PASIEN"
        info_box = tk.Frame(sidebar, bg="#124A5E", padx=14, pady=10)
        info_box.pack(fill="x", padx=10, pady=(10, 12))
        tk.Label(
            info_box,
            text=self.current_user.full_name,
            font=("Segoe UI", 10, "bold"),
            fg="#FFFFFF",
            bg="#124A5E",
            wraplength=200,
            justify="left",
        ).pack(anchor="w")
        tk.Label(
            info_box,
            text=f"● {role_badge}",
            font=("Segoe UI", 8, "bold"),
            fg="#5EEAD4",
            bg="#124A5E",
        ).pack(anchor="w", pady=(3, 0))

        menu_items = [
            ("dashboard", "📊  Dashboard"),
            ("doctors", "🩺  Daftar Dokter"),
            ("medicines", "💊  Daftar Obat & Gambar"),
            ("consultation", "💬  Konsultasi"),
            ("checkup", "🩺  Jadwal Check-Up"),
            ("history_consult", "📋  Riwayat Konsultasi"),
            ("history_meds", "🧾  Riwayat Obat"),
            ("history_checkup", "🔬  Riwayat Pemeriksaan"),
        ]

        for key, label in menu_items:
            btn = tk.Button(
                sidebar,
                text=label,
                font=("Segoe UI", 9, "bold"),
                fg=ClinicTheme.SIDEBAR_TEXT,
                bg=ClinicTheme.SIDEBAR_BG,
                activebackground=ClinicTheme.SIDEBAR_HOVER,
                activeforeground="#FFFFFF",
                bd=0,
                anchor="w",
                padx=16,
                pady=9,
                cursor="hand2",
                command=lambda k=key: self.show_page(k),
            )
            btn.pack(fill="x", padx=8, pady=1)
            self.nav_buttons[key] = btn

        tk.Button(
            sidebar,
            text="🚪  Keluar",
            font=("Segoe UI", 9, "bold"),
            fg="#FFE4E6",
            bg="#881337",
            activebackground="#9F1239",
            activeforeground="#FFFFFF",
            bd=0,
            pady=9,
            cursor="hand2",
            command=self.on_logout,
        ).pack(side="bottom", fill="x", padx=12, pady=14)

        right_area = tk.Frame(self, bg=ClinicTheme.BG_APP)
        right_area.pack(side="right", fill="both", expand=True)

        self.top_banner = GradientCanvas(
            right_area,
            color_start="#0F766E",
            color_end="#0284C7",
            height=76,
            direction="horizontal",
        )
        self.top_banner.pack(fill="x")
        self.top_banner.bind("<Configure>", lambda _e: self._redraw_top_banner())

        self.content_container = tk.Frame(right_area, bg=ClinicTheme.BG_APP, padx=22, pady=18)
        self.content_container.pack(fill="both", expand=True)

    def _draw_sidebar_header(self, canvas: GradientCanvas):
        canvas._redraw_gradient()
        canvas.delete("sb_text")
        w = max(120, canvas.winfo_width())
        canvas.create_text(w // 2, 34, text="SEHAT MEDIKA", fill="#FFFFFF", font=("Segoe UI", 13, "bold"), tags="sb_text")
        canvas.create_text(w // 2, 56, text="MODERN CLINIC SUITE", fill="#CCFBF1", font=("Segoe UI", 8, "bold"), tags="sb_text")

    def _redraw_top_banner(self):
        self.top_banner._redraw_gradient()
        self.top_banner.delete("top_txt")
        titles = {
            "dashboard": ("Dashboard Klinik", "Ringkasan layanan kesehatan, statistik aktif, dan akses cepat"),
            "doctors": ("Daftar Dokter", "Jadwal praktik dokter, spesialisasi poli, dan status ketersediaan"),
            "medicines": ("Daftar Obat & Katalog Visual", "Koleksi obat klinik dengan ilustrasi visual, stok, dan pemesanan"),
            "consultation": ("Konsultasi Medis", "Kirim keluhan kesehatan atau tanggapi konsultasi pasien"),
            "checkup": ("Jadwal Check-Up", "Atur jadwal pemeriksaan rutin dan pantau hasil pemeriksaan"),
            "history_consult": ("Riwayat Konsultasi", "Rekap konsultasi medis dan saran dokter"),
            "history_meds": ("Riwayat Obat", "Catatan pemesanan dan pengambilan obat"),
            "history_checkup": ("Riwayat Pemeriksaan", "Arsip jadwal dan hasil medical check-up"),
        }
        main_title, sub_title = titles.get(self.active_page_key, ("Klinik Sehat Medika", ""))
        self.top_banner.create_text(24, 27, text=main_title, anchor="w", fill="#FFFFFF", font=("Segoe UI", 15, "bold"), tags="top_txt")
        self.top_banner.create_text(24, 51, text=sub_title, anchor="w", fill="#E0F2FE", font=("Segoe UI", 9), tags="top_txt")

    def show_page(self, page_key: str):
        self.active_page_key = page_key
        for key, btn in self.nav_buttons.items():
            if key == page_key:
                btn.configure(bg=ClinicTheme.SIDEBAR_ACTIVE, fg="#FFFFFF")
            else:
                btn.configure(bg=ClinicTheme.SIDEBAR_BG, fg=ClinicTheme.SIDEBAR_TEXT)

        self._redraw_top_banner()

        for widget in self.content_container.winfo_children():
            widget.destroy()

        builders = {
            "dashboard": self._render_dashboard,
            "doctors": self._render_doctors,
            "medicines": self._render_medicines,
            "consultation": self._render_consultation,
            "checkup": self._render_checkup,
            "history_consult": self._render_history_consult,
            "history_meds": self._render_history_meds,
            "history_checkup": self._render_history_checkup,
        }
        builders.get(page_key, self._render_dashboard)(self.content_container)

    # --------------------------------------------------------------------------
    # PAGE 1: DASHBOARD
    # --------------------------------------------------------------------------
    def _render_dashboard(self, parent):
        stats_row = tk.Frame(parent, bg=ClinicTheme.BG_APP)
        stats_row.pack(fill="x", pady=(0, 18))

        user_consults = [c for c in self.repo.consultations if self.current_user.role == "admin" or c.patient_username == self.current_user.username]
        user_checkups = [k for k in self.repo.checkups if self.current_user.role == "admin" or k.patient_username == self.current_user.username]
        user_orders = [o for o in self.repo.orders if self.current_user.role == "admin" or o.patient_username == self.current_user.username]

        cards_data = [
            ("Dokter Aktif", f"{len(self.repo.doctors)} Dokter", "#0F766E", "#14B8A6", "doctors"),
            ("Katalog Obat", f"{len(self.repo.medicines)} Obat", "#0369A1", "#0EA5E9", "medicines"),
            ("Konsultasi", f"{len(user_consults)} Sesi", "#0D3B4C", "#0284C7", "consultation"),
            ("Jadwal Check-Up", f"{len(user_checkups)} Jadwal", "#047857", "#10B981", "checkup"),
        ]

        for idx, (title, val, c1, c2, target) in enumerate(cards_data):
            card = GradientCanvas(stats_row, color_start=c1, color_end=c2, height=104, direction="horizontal")
            card.grid(row=0, column=idx, sticky="nsew", padx=(0 if idx == 0 else 12, 0))
            stats_row.columnconfigure(idx, weight=1)
            card.configure(cursor="hand2")
            card.bind("<Configure>", lambda _e, cv=card, t=title, v=val: self._draw_stat_card(cv, t, v))
            card.bind("<Button-1>", lambda _e, pg=target: self.show_page(pg))

        lower = tk.Frame(parent, bg=ClinicTheme.BG_APP)
        lower.pack(fill="both", expand=True)

        left_card = ModernCard(lower, accent="#0D9488", padx=22, pady=20)
        left_card.pack(side="left", fill="both", expand=True, padx=(0, 12))

        tk.Label(left_card.body, text="Selamat Datang di Klinik Sehat Medika", font=("Segoe UI", 13, "bold"), fg=ClinicTheme.TEXT_PRIMARY, bg=ClinicTheme.BG_SURFACE).pack(anchor="w")
        tk.Label(
            left_card.body,
            text=(
                "Layanan kesehatan terpadu dengan antarmuka modern untuk memudahkan pasien maupun staf klinik.\n\n"
                "• Lihat jadwal dokter & ketersediaan poli layanan\n"
                "• Telusuri katalog obat bergambar & lakukan pemesanan obat\n"
                "• Konsultasi keluhan medis dan atur jadwal check-up rutin\n"
                "• Pantau riwayat konsultasi, obat, serta hasil pemeriksaan"
            ),
            font=("Segoe UI", 10),
            fg=ClinicTheme.TEXT_SECONDARY,
            bg=ClinicTheme.BG_SURFACE,
            justify="left",
        ).pack(anchor="w", pady=(8, 18))

        btn_row = tk.Frame(left_card.body, bg=ClinicTheme.BG_SURFACE)
        btn_row.pack(anchor="w")
        GradientButton(btn_row, "Mulai Konsultasi", lambda: self.show_page("consultation"), width=155, height=36).pack(side="left", padx=(0, 10))
        GradientButton(btn_row, "Jadwalkan Check-Up", lambda: self.show_page("checkup"), color_start="#0284C7", color_end="#0D9488", width=165, height=36).pack(side="left")

        right_card = ModernCard(lower, accent="#0284C7", padx=20, pady=20, width=340)
        right_card.pack(side="right", fill="both")
        right_card.pack_propagate(False)

        tk.Label(right_card.body, text="Ringkasan Aktivitas", font=("Segoe UI", 12, "bold"), fg=ClinicTheme.TEXT_PRIMARY, bg=ClinicTheme.BG_SURFACE).pack(anchor="w", pady=(0, 10))

        for label, count in [
            ("Riwayat Obat", len(user_orders)),
            ("Riwayat Konsultasi", len(user_consults)),
            ("Riwayat Pemeriksaan", len(user_checkups)),
        ]:
            pill = tk.Frame(right_card.body, bg=ClinicTheme.BG_SOFT, padx=12, pady=7)
            pill.pack(fill="x", pady=3)
            tk.Label(pill, text=label, font=("Segoe UI", 9, "bold"), fg=ClinicTheme.TEXT_SECONDARY, bg=ClinicTheme.BG_SOFT).pack(side="left")
            tk.Label(pill, text=f"{count} catatan", font=("Segoe UI", 9, "bold"), fg=ClinicTheme.GRAD_TEAL_START, bg=ClinicTheme.BG_SOFT).pack(side="right")

        tk.Label(right_card.body, text="Check-Up Mendatang", font=("Segoe UI", 10, "bold"), fg=ClinicTheme.TEXT_PRIMARY, bg=ClinicTheme.BG_SURFACE).pack(anchor="w", pady=(14, 6))
        upcoming = [k for k in user_checkups if k.status == "Terjadwal"]
        if upcoming:
            nxt = upcoming[0]
            box = tk.Frame(right_card.body, bg=ClinicTheme.BG_TINT_BLUE, padx=12, pady=10)
            box.pack(fill="x")
            tk.Label(
                box,
                text=f"{nxt.checkup_date} • {nxt.checkup_time}\n{nxt.package_name}\n{nxt.doctor_name}",
                font=("Segoe UI", 9),
                fg=ClinicTheme.TEXT_PRIMARY,
                bg=ClinicTheme.BG_TINT_BLUE,
                justify="left",
            ).pack(anchor="w")
        else:
            tk.Label(right_card.body, text="Belum ada jadwal check-up aktif.", font=("Segoe UI", 9), fg=ClinicTheme.TEXT_MUTED, bg=ClinicTheme.BG_SURFACE).pack(anchor="w")

    def _draw_stat_card(self, canvas: GradientCanvas, title: str, value: str):
        canvas._redraw_gradient()
        canvas.delete("st_txt")
        w = max(120, canvas.winfo_width())
        canvas.create_oval(w - 64, -22, w + 18, 60, fill="#FFFFFF", outline="", stipple="gray25", tags="st_txt")
        canvas.create_text(18, 26, text=title, anchor="w", fill="#E0F2FE", font=("Segoe UI", 9, "bold"), tags="st_txt")
        canvas.create_text(18, 58, text=value, anchor="w", fill="#FFFFFF", font=("Segoe UI", 17, "bold"), tags="st_txt")
        canvas.create_text(w - 16, 84, text="Buka →", anchor="e", fill="#CCFBF1", font=("Segoe UI", 9, "bold"), tags="st_txt")

    # --------------------------------------------------------------------------
    # PAGE 2: DAFTAR DOKTER
    # --------------------------------------------------------------------------
    def _render_doctors(self, parent):
        top_bar = tk.Frame(parent, bg=ClinicTheme.BG_APP)
        top_bar.pack(fill="x", pady=(0, 12))
        tk.Label(top_bar, text="Jadwal & Profil Dokter", font=("Segoe UI", 12, "bold"), fg=ClinicTheme.TEXT_PRIMARY, bg=ClinicTheme.BG_APP).pack(side="left")

        if self.current_user.role == "admin":
            GradientButton(top_bar, "+ Tambah Dokter", self._open_add_doctor_modal, width=150, height=34).pack(side="right")

        card = ModernCard(parent, accent="#0D9488", padx=12, pady=12)
        card.pack(fill="both", expand=True)

        cols = ("id", "name", "specialty", "schedule", "room", "status")
        tree = ttk.Treeview(card.body, columns=cols, show="headings", height=13)
        for col, title, w in [
            ("id", "ID", 80),
            ("name", "Nama Dokter", 230),
            ("specialty", "Spesialisasi", 190),
            ("schedule", "Jadwal Praktik", 225),
            ("room", "Ruangan", 95),
            ("status", "Status", 110),
        ]:
            tree.heading(col, text=title)
            tree.column(col, width=w, anchor="w")

        for doc in self.repo.doctors:
            status_str = "Tersedia" if doc.available else "Tidak Tersedia"
            tree.insert("", "end", values=(doc.doc_id, doc.name, doc.specialty, doc.schedule, doc.room, status_str))

        tree.pack(fill="both", expand=True)

        if self.current_user.role == "admin":
            act_row = tk.Frame(parent, bg=ClinicTheme.BG_APP)
            act_row.pack(fill="x", pady=(10, 0))
            ttk.Button(
                act_row,
                text="Toggle Status Dokter Terpilih",
                command=lambda: self._toggle_doctor_status(tree),
            ).pack(side="left")

    def _toggle_doctor_status(self, tree: ttk.Treeview):
        sel = tree.selection()
        if not sel:
            messagebox.showinfo("Info", "Pilih dokter pada tabel terlebih dahulu.")
            return
        doc_id = tree.item(sel[0], "values")[0]
        for d in self.repo.doctors:
            if d.doc_id == doc_id:
                d.available = not d.available
                break
        self.repo.save()
        self.show_page("doctors")

    def _open_add_doctor_modal(self):
        win = tk.Toplevel(self)
        win.title("Tambah Dokter Baru")
        win.geometry("380x320")
        win.configure(bg=ClinicTheme.BG_SURFACE)
        win.grab_set()

        fields = {}
        for key, lbl in [
            ("name", "Nama Dokter"),
            ("specialty", "Spesialisasi"),
            ("schedule", "Jadwal Praktik"),
            ("room", "Ruangan"),
        ]:
            tk.Label(win, text=lbl, font=("Segoe UI", 9, "bold"), bg=ClinicTheme.BG_SURFACE).pack(anchor="w", padx=20, pady=(10, 2))
            ent = ttk.Entry(win, font=("Segoe UI", 10))
            ent.pack(fill="x", padx=20)
            fields[key] = ent

        def save_doc():
            name = fields["name"].get().strip()
            spec = fields["specialty"].get().strip()
            sched = fields["schedule"].get().strip()
            room = fields["room"].get().strip() or "Poli Umum"
            if not name or not spec or not sched:
                messagebox.showwarning("Validasi", "Nama, spesialisasi, dan jadwal wajib diisi.", parent=win)
                return
            new_id = f"DOC-{len(self.repo.doctors) + 1:02d}"
            self.repo.doctors.append(Doctor(new_id, name, spec, sched, room, True))
            self.repo.save()
            win.destroy()
            self.show_page("doctors")

        GradientButton(win, "Simpan Dokter", save_doc, width=200, height=36).pack(pady=18)

    # --------------------------------------------------------------------------
    # PAGE 3: DAFTAR OBAT BESERTA GAMBAR
    # --------------------------------------------------------------------------
    def _render_medicines(self, parent):
        top_bar = tk.Frame(parent, bg=ClinicTheme.BG_APP)
        top_bar.pack(fill="x", pady=(0, 12))
        tk.Label(top_bar, text="Katalog Obat & Ilustrasi Sediaan", font=("Segoe UI", 12, "bold"), fg=ClinicTheme.TEXT_PRIMARY, bg=ClinicTheme.BG_APP).pack(side="left")

        if self.current_user.role == "admin":
            GradientButton(top_bar, "+ Tambah Obat", self._open_add_medicine_modal, width=140, height=34).pack(side="right")
            ttk.Button(top_bar, text="Regenerate Gambar Bawaan", command=self._handle_regen_images).pack(side="right", padx=(0, 8))

        canvas = tk.Canvas(parent, bg=ClinicTheme.BG_APP, highlightthickness=0)
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        grid_frame = tk.Frame(canvas, bg=ClinicTheme.BG_APP)

        grid_frame.bind("<Configure>", lambda _e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=grid_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        cols_per_row = 3
        for idx, med in enumerate(self.repo.medicines):
            r = idx // cols_per_row
            c = idx % cols_per_row

            card = ModernCard(grid_frame, accent=med.accent_color, padx=14, pady=14, width=280)
            card.grid(row=r, column=c, padx=8, pady=8, sticky="nsew")
            grid_frame.columnconfigure(c, weight=1)
            body = card.body

            photo = self.repo.assets.load_photo(med.image_path, size=(220, 132))
            img_box = tk.Frame(body, bg=ClinicTheme.BG_SOFT, height=136)
            img_box.pack(fill="x", pady=(0, 10))
            img_box.pack_propagate(False)

            if photo is not None:
                tk.Label(img_box, image=photo, bg=ClinicTheme.BG_SOFT).pack(expand=True)
            else:
                tk.Label(img_box, text="Ilustrasi Obat", fg=ClinicTheme.TEXT_MUTED, bg=ClinicTheme.BG_SOFT, font=("Segoe UI", 9)).pack(expand=True)

            tk.Label(body, text=med.name, font=("Segoe UI", 11, "bold"), fg=ClinicTheme.TEXT_PRIMARY, bg=ClinicTheme.BG_SURFACE, anchor="w").pack(fill="x")
            tk.Label(body, text=med.category, font=("Segoe UI", 8, "bold"), fg=med.accent_color, bg=ClinicTheme.BG_SURFACE, anchor="w").pack(fill="x", pady=(1, 4))
            tk.Label(
                body,
                text=med.description,
                font=("Segoe UI", 9),
                fg=ClinicTheme.TEXT_SECONDARY,
                bg=ClinicTheme.BG_SURFACE,
                wraplength=245,
                justify="left",
            ).pack(anchor="w", pady=(0, 10))

            meta_row = tk.Frame(body, bg=ClinicTheme.BG_SURFACE)
            meta_row.pack(fill="x", pady=(0, 10))
            tk.Label(meta_row, text=format_rupiah(med.price), font=("Segoe UI", 10, "bold"), fg=ClinicTheme.TEXT_PRIMARY, bg=ClinicTheme.BG_SURFACE).pack(side="left")
            stock_fg = ClinicTheme.SUCCESS if med.stock > 10 else ClinicTheme.DANGER
            tk.Label(meta_row, text=f"Stok: {med.stock}", font=("Segoe UI", 9, "bold"), fg=stock_fg, bg=ClinicTheme.BG_SURFACE).pack(side="right")

            act_row = tk.Frame(body, bg=ClinicTheme.BG_SURFACE)
            act_row.pack(fill="x")
            GradientButton(
                act_row,
                text="Pesan Obat",
                command=lambda m=med: self._open_order_medicine_modal(m),
                color_start=med.accent_color,
                color_end="#0284C7",
                width=125,
                height=32,
                font=("Segoe UI", 9, "bold"),
            ).pack(side="left")

            if self.current_user.role == "admin":
                ttk.Button(act_row, text="+10 Stok", command=lambda m=med: self._restock_medicine(m, 10)).pack(side="right")

    def _handle_regen_images(self):
        self.repo.regenerate_default_medicine_images()
        messagebox.showinfo("Gambar Diperbarui", "Gambar ilustrasi obat bawaan telah diperbarui.")
        self.show_page("medicines")

    def _restock_medicine(self, med: Medicine, qty: int):
        med.stock += qty
        self.repo.save()
        self.show_page("medicines")

    def _open_order_medicine_modal(self, med: Medicine):
        if med.stock <= 0:
            messagebox.showwarning("Stok Habis", f"Stok {med.name} sedang habis.")
            return

        win = tk.Toplevel(self)
        win.title(f"Pesan Obat - {med.name}")
        win.geometry("340x235")
        win.configure(bg=ClinicTheme.BG_SURFACE)
        win.grab_set()

        tk.Label(win, text=med.name, font=("Segoe UI", 12, "bold"), fg=ClinicTheme.TEXT_PRIMARY, bg=ClinicTheme.BG_SURFACE).pack(pady=(16, 4))
        tk.Label(win, text=f"{format_rupiah(med.price)} / pcs  •  Stok: {med.stock}", font=("Segoe UI", 9), fg=ClinicTheme.TEXT_SECONDARY, bg=ClinicTheme.BG_SURFACE).pack()

        tk.Label(win, text="Jumlah Pesanan", font=("Segoe UI", 9, "bold"), fg=ClinicTheme.TEXT_PRIMARY, bg=ClinicTheme.BG_SURFACE).pack(pady=(14, 4))
        qty_var = tk.IntVar(value=1)
        ttk.Spinbox(win, from_=1, to=med.stock, textvariable=qty_var, width=10, font=("Segoe UI", 10)).pack()

        def confirm_order():
            try:
                q = int(qty_var.get())
            except (ValueError, tk.TclError):
                messagebox.showwarning("Input Salah", "Masukkan angka jumlah yang valid.", parent=win)
                return
            if q < 1 or q > med.stock:
                messagebox.showwarning("Jumlah Tidak Valid", f"Jumlah harus antara 1 sampai {med.stock}.", parent=win)
                return

            med.stock -= q
            total = med.price * q
            from datetime import datetime

            order = MedicineOrderRecord(
                order_id=f"ORD-{str(uuid.uuid4())[:6].upper()}",
                patient_username=self.current_user.username,
                patient_name=self.current_user.full_name,
                medicine_name=med.name,
                quantity=q,
                total_price=total,
                ordered_at=datetime.now().strftime("%Y-%m-%d %H:%M"),
                status="Selesai",
            )
            self.repo.orders.insert(0, order)
            self.repo.save()
            win.destroy()
            messagebox.showinfo("Pesanan Berhasil", f"Pesanan {q}x {med.name} ({format_rupiah(total)}) berhasil dicatat.")
            self.show_page("medicines")

        GradientButton(win, "Konfirmasi Pesanan", confirm_order, width=200, height=36).pack(pady=18)

    def _open_add_medicine_modal(self):
        win = tk.Toplevel(self)
        win.title("Tambah Obat Baru")
        win.geometry("400x450")
        win.configure(bg=ClinicTheme.BG_SURFACE)
        win.grab_set()

        selected_img = {"path": ""}

        def pick_image():
            path = filedialog.askopenfilename(
                parent=win,
                title="Pilih Gambar Obat",
                filetypes=[("Gambar", "*.png *.jpg *.jpeg *.gif"), ("Semua File", "*.*")],
            )
            if path:
                selected_img["path"] = path
                lbl_path.config(text=os.path.basename(path))

        tk.Label(win, text="Nama Obat", font=("Segoe UI", 9, "bold"), bg=ClinicTheme.BG_SURFACE).pack(anchor="w", padx=20, pady=(10, 2))
        e_name = ttk.Entry(win, font=("Segoe UI", 10))
        e_name.pack(fill="x", padx=20)

        tk.Label(win, text="Kategori", font=("Segoe UI", 9, "bold"), bg=ClinicTheme.BG_SURFACE).pack(anchor="w", padx=20, pady=(8, 2))
        e_cat = ttk.Entry(win, font=("Segoe UI", 10))
        e_cat.insert(0, "Obat Umum")
        e_cat.pack(fill="x", padx=20)

        tk.Label(win, text="Jenis Sediaan (Ilustrasi Otomatis)", font=("Segoe UI", 9, "bold"), bg=ClinicTheme.BG_SURFACE).pack(anchor="w", padx=20, pady=(8, 2))
        c_form = ttk.Combobox(win, values=["capsule", "blister", "bottle", "supplement"], state="readonly", font=("Segoe UI", 10))
        c_form.current(0)
        c_form.pack(fill="x", padx=20)

        tk.Label(win, text="Harga (Rp)", font=("Segoe UI", 9, "bold"), bg=ClinicTheme.BG_SURFACE).pack(anchor="w", padx=20, pady=(8, 2))
        e_price = ttk.Entry(win, font=("Segoe UI", 10))
        e_price.insert(0, "20000")
        e_price.pack(fill="x", padx=20)

        tk.Label(win, text="Stok Awal", font=("Segoe UI", 9, "bold"), bg=ClinicTheme.BG_SURFACE).pack(anchor="w", padx=20, pady=(8, 2))
        e_stock = ttk.Entry(win, font=("Segoe UI", 10))
        e_stock.insert(0, "30")
        e_stock.pack(fill="x", padx=20)

        tk.Label(win, text="Deskripsi Singkat", font=("Segoe UI", 9, "bold"), bg=ClinicTheme.BG_SURFACE).pack(anchor="w", padx=20, pady=(8, 2))
        e_desc = ttk.Entry(win, font=("Segoe UI", 10))
        e_desc.pack(fill="x", padx=20)

        img_row = tk.Frame(win, bg=ClinicTheme.BG_SURFACE)
        img_row.pack(fill="x", padx=20, pady=(10, 4))
        ttk.Button(img_row, text="Pilih Gambar...", command=pick_image).pack(side="left")
        lbl_path = tk.Label(img_row, text="(Otomatis dibuat jika kosong)", font=("Segoe UI", 8), fg=ClinicTheme.TEXT_MUTED, bg=ClinicTheme.BG_SURFACE)
        lbl_path.pack(side="left", padx=8)

        def save_med():
            name = e_name.get().strip()
            cat = e_cat.get().strip() or "Obat Umum"
            ftype = c_form.get() or "capsule"
            desc = e_desc.get().strip() or "Gunakan sesuai anjuran dokter atau apoteker."
            try:
                price = int(e_price.get().strip())
                stock = int(e_stock.get().strip())
            except ValueError:
                messagebox.showwarning("Validasi", "Harga dan stok harus berupa angka.", parent=win)
                return
            if not name or price <= 0 or stock < 0:
                messagebox.showwarning("Validasi", "Nama obat, harga positif, dan stok valid wajib diisi.", parent=win)
                return

            med_id = f"MED-{len(self.repo.medicines) + 1:02d}"
            img_path = selected_img["path"] or self.repo.assets.ensure_default_medicine_image(med_id, name, "#0D9488", ftype)
            self.repo.medicines.append(Medicine(med_id, name, cat, price, stock, desc, img_path, "#0D9488", ftype))
            self.repo.save()
            win.destroy()
            self.show_page("medicines")

        GradientButton(win, "Simpan Obat", save_med, width=200, height=36).pack(pady=14)

    # --------------------------------------------------------------------------
    # PAGE 4: KONSULTASI
    # --------------------------------------------------------------------------
    def _render_consultation(self, parent):
        form_card = ModernCard(parent, accent="#0D9488", padx=18, pady=14)
        form_card.pack(fill="x", pady=(0, 14))

        tk.Label(form_card.body, text="Ajukan Konsultasi Medis", font=("Segoe UI", 11, "bold"), fg=ClinicTheme.TEXT_PRIMARY, bg=ClinicTheme.BG_SURFACE).pack(anchor="w")

        row1 = tk.Frame(form_card.body, bg=ClinicTheme.BG_SURFACE)
        row1.pack(fill="x", pady=(8, 0))

        tk.Label(row1, text="Dokter:", font=("Segoe UI", 9, "bold"), bg=ClinicTheme.BG_SURFACE).pack(side="left")
        doc_choices = [f"{d.name} ({d.specialty})" for d in self.repo.doctors]
        doc_combo = ttk.Combobox(row1, values=doc_choices, state="readonly", width=38, font=("Segoe UI", 9))
        if doc_choices:
            doc_combo.current(0)
        doc_combo.pack(side="left", padx=(6, 14))

        tk.Label(row1, text="Keluhan:", font=("Segoe UI", 9, "bold"), bg=ClinicTheme.BG_SURFACE).pack(side="left")
        complaint_entry = ttk.Entry(row1, font=("Segoe UI", 9))
        complaint_entry.pack(side="left", fill="x", expand=True, padx=(6, 12))

        def submit_consult():
            keluhan = complaint_entry.get().strip()
            if not keluhan:
                messagebox.showwarning("Validasi", "Tuliskan keluhan Anda terlebih dahulu.")
                return
            idx = max(0, doc_combo.current())
            doc_name = self.repo.doctors[idx].name if self.repo.doctors else "Dokter Umum"
            from datetime import datetime

            rec = ConsultationRecord(
                consult_id=f"CNS-{str(uuid.uuid4())[:6].upper()}",
                patient_username=self.current_user.username,
                patient_name=self.current_user.full_name,
                doctor_name=doc_name,
                complaint=keluhan,
                response="Menunggu tanggapan dokter...",
                status="Menunggu",
                created_at=datetime.now().strftime("%Y-%m-%d %H:%M"),
            )
            self.repo.consultations.insert(0, rec)
            self.repo.save()
            complaint_entry.delete(0, "end")
            messagebox.showinfo("Terkirim", "Konsultasi Anda telah dikirim.")
            self.show_page("consultation")

        GradientButton(row1, "Kirim", submit_consult, width=110, height=32, font=("Segoe UI", 9, "bold")).pack(side="right")

        list_card = ModernCard(parent, accent="#0284C7", padx=12, pady=12)
        list_card.pack(fill="both", expand=True)

        cols = ("id", "patient", "doctor", "complaint", "response", "status", "time")
        tree = ttk.Treeview(list_card.body, columns=cols, show="headings", height=10)
        for col, title, w in [
            ("id", "ID", 85),
            ("patient", "Pasien", 130),
            ("doctor", "Dokter", 170),
            ("complaint", "Keluhan", 210),
            ("response", "Tanggapan Dokter", 240),
            ("status", "Status", 95),
            ("time", "Waktu", 115),
        ]:
            tree.heading(col, text=title)
            tree.column(col, width=w, anchor="w")

        visible = [
            c for c in self.repo.consultations
            if self.current_user.role == "admin" or c.patient_username == self.current_user.username
        ]
        for c in visible:
            tree.insert("", "end", values=(c.consult_id, c.patient_name, c.doctor_name, c.complaint, c.response, c.status, c.created_at))

        tree.pack(fill="both", expand=True)

        if self.current_user.role == "admin":
            resp_card = ModernCard(parent, accent="#10B981", padx=14, pady=10)
            resp_card.pack(fill="x", pady=(10, 0))
            tk.Label(resp_card.body, text="Balas Konsultasi:", font=("Segoe UI", 9, "bold"), bg=ClinicTheme.BG_SURFACE).pack(side="left")
            reply_entry = ttk.Entry(resp_card.body, font=("Segoe UI", 9))
            reply_entry.pack(side="left", fill="x", expand=True, padx=10)

            def send_reply():
                sel = tree.selection()
                if not sel:
                    messagebox.showinfo("Info", "Pilih konsultasi pada tabel terlebih dahulu.")
                    return
                txt = reply_entry.get().strip()
                if not txt:
                    messagebox.showwarning("Validasi", "Tanggapan tidak boleh kosong.")
                    return
                cid = tree.item(sel[0], "values")[0]
                for item in self.repo.consultations:
                    if item.consult_id == cid:
                        item.response = txt
                        item.status = "Selesai"
                        break
                self.repo.save()
                self.show_page("consultation")

            GradientButton(resp_card.body, "Simpan Balasan", send_reply, width=140, height=30, font=("Segoe UI", 9, "bold")).pack(side="right")

    # --------------------------------------------------------------------------
    # PAGE 5: JADWAL CHECK-UP
    # --------------------------------------------------------------------------
    def _render_checkup(self, parent):
        form_card = ModernCard(parent, accent="#0D9488", padx=18, pady=14)
        form_card.pack(fill="x", pady=(0, 14))

        tk.Label(form_card.body, text="Buat Jadwal Pemeriksaan / Check-Up", font=("Segoe UI", 11, "bold"), fg=ClinicTheme.TEXT_PRIMARY, bg=ClinicTheme.BG_SURFACE).pack(anchor="w")

        grid_f = tk.Frame(form_card.body, bg=ClinicTheme.BG_SURFACE)
        grid_f.pack(fill="x", pady=(8, 0))

        packages = [
            "Medical Check-Up Dasar (Darah Rutin & Tensi)",
            "Cek Kesehatan Jantung & Kolesterol",
            "Cek Gula Darah & Metabolik",
            "Pemeriksaan Kesehatan Anak Rutin",
            "Pemeriksaan Gigi & Mulut",
        ]
        doc_choices = [d.name for d in self.repo.doctors]

        tk.Label(grid_f, text="Paket:", font=("Segoe UI", 9, "bold"), bg=ClinicTheme.BG_SURFACE).grid(row=0, column=0, sticky="w", padx=(0, 6), pady=4)
        pkg_combo = ttk.Combobox(grid_f, values=packages, state="readonly", width=34, font=("Segoe UI", 9))
        pkg_combo.current(0)
        pkg_combo.grid(row=0, column=1, sticky="w", padx=(0, 14), pady=4)

        tk.Label(grid_f, text="Dokter:", font=("Segoe UI", 9, "bold"), bg=ClinicTheme.BG_SURFACE).grid(row=0, column=2, sticky="w", padx=(0, 6), pady=4)
        doc_combo = ttk.Combobox(grid_f, values=doc_choices, state="readonly", width=26, font=("Segoe UI", 9))
        if doc_choices:
            doc_combo.current(0)
        doc_combo.grid(row=0, column=3, sticky="w", pady=4)

        tk.Label(grid_f, text="Tanggal:", font=("Segoe UI", 9, "bold"), bg=ClinicTheme.BG_SURFACE).grid(row=1, column=0, sticky="w", padx=(0, 6), pady=4)
        date_entry = ttk.Entry(grid_f, width=18, font=("Segoe UI", 9))
        date_entry.insert(0, "2026-12-20")
        date_entry.grid(row=1, column=1, sticky="w", pady=4)

        tk.Label(grid_f, text="Jam:", font=("Segoe UI", 9, "bold"), bg=ClinicTheme.BG_SURFACE).grid(row=1, column=2, sticky="w", padx=(0, 6), pady=4)
        time_entry = ttk.Entry(grid_f, width=14, font=("Segoe UI", 9))
        time_entry.insert(0, "09:30")
        time_entry.grid(row=1, column=3, sticky="w", pady=4)

        def create_checkup():
            dt = date_entry.get().strip()
            tm = time_entry.get().strip()
            if not dt or not tm:
                messagebox.showwarning("Validasi", "Tanggal dan jam wajib diisi.")
                return
            rec = CheckupRecord(
                checkup_id=f"CHK-{str(uuid.uuid4())[:6].upper()}",
                patient_username=self.current_user.username,
                patient_name=self.current_user.full_name,
                package_name=pkg_combo.get(),
                doctor_name=doc_combo.get() or "Dokter Umum",
                checkup_date=dt,
                checkup_time=tm,
                status="Terjadwal",
                result_notes="Menunggu pemeriksaan klinis",
            )
            self.repo.checkups.insert(0, rec)
            self.repo.save()
            messagebox.showinfo("Jadwal Tersimpan", f"Jadwal check-up {dt} pukul {tm} berhasil dibuat.")
            self.show_page("checkup")

        GradientButton(grid_f, "Simpan Jadwal", create_checkup, width=140, height=32, font=("Segoe UI", 9, "bold")).grid(row=1, column=4, padx=(16, 0))

        list_card = ModernCard(parent, accent="#0284C7", padx=12, pady=12)
        list_card.pack(fill="both", expand=True)

        cols = ("id", "patient", "package", "doctor", "date", "time", "status")
        tree = ttk.Treeview(list_card.body, columns=cols, show="headings", height=10)
        for col, title, w in [
            ("id", "ID", 85),
            ("patient", "Pasien", 135),
            ("package", "Paket Check-Up", 230),
            ("doctor", "Dokter", 170),
            ("date", "Tanggal", 105),
            ("time", "Jam", 80),
            ("status", "Status", 100),
        ]:
            tree.heading(col, text=title)
            tree.column(col, width=w, anchor="w")

        visible = [
            k for k in self.repo.checkups
            if self.current_user.role == "admin" or k.patient_username == self.current_user.username
        ]
        for k in visible:
            tree.insert("", "end", values=(k.checkup_id, k.patient_name, k.package_name, k.doctor_name, k.checkup_date, k.checkup_time, k.status))

        tree.pack(fill="both", expand=True)

        if self.current_user.role == "admin":
            done_card = ModernCard(parent, accent="#10B981", padx=14, pady=10)
            done_card.pack(fill="x", pady=(10, 0))
            tk.Label(done_card.body, text="Hasil Pemeriksaan:", font=("Segoe UI", 9, "bold"), bg=ClinicTheme.BG_SURFACE).pack(side="left")
            note_entry = ttk.Entry(done_card.body, font=("Segoe UI", 9))
            note_entry.insert(0, "Kondisi stabil, hasil pemeriksaan normal.")
            note_entry.pack(side="left", fill="x", expand=True, padx=10)

            def mark_checkup_done():
                sel = tree.selection()
                if not sel:
                    messagebox.showinfo("Info", "Pilih jadwal check-up pada tabel terlebih dahulu.")
                    return
                kid = tree.item(sel[0], "values")[0]
                for item in self.repo.checkups:
                    if item.checkup_id == kid:
                        item.status = "Selesai"
                        item.result_notes = note_entry.get().strip() or "Pemeriksaan selesai."
                        break
                self.repo.save()
                self.show_page("checkup")

            GradientButton(done_card.body, "Selesaikan", mark_checkup_done, width=130, height=30, font=("Segoe UI", 9, "bold")).pack(side="right")

    # --------------------------------------------------------------------------
    # PAGE 6, 7, 8: RIWAYAT KONSULTASI, RIWAYAT OBAT, RIWAYAT PEMERIKSAAN
    # --------------------------------------------------------------------------
    def _render_history_consult(self, parent):
        card = ModernCard(parent, accent="#0D9488", padx=12, pady=12)
        card.pack(fill="both", expand=True)

        cols = ("id", "time", "patient", "doctor", "complaint", "response", "status")
        tree = ttk.Treeview(card.body, columns=cols, show="headings", height=16)
        for col, title, w in [
            ("id", "ID", 85),
            ("time", "Waktu", 120),
            ("patient", "Pasien", 130),
            ("doctor", "Dokter", 170),
            ("complaint", "Keluhan", 190),
            ("response", "Tanggapan Dokter", 260),
            ("status", "Status", 95),
        ]:
            tree.heading(col, text=title)
            tree.column(col, width=w, anchor="w")

        rows = [
            c for c in self.repo.consultations
            if self.current_user.role == "admin" or c.patient_username == self.current_user.username
        ]
        for c in rows:
            tree.insert("", "end", values=(c.consult_id, c.created_at, c.patient_name, c.doctor_name, c.complaint, c.response, c.status))

        tree.pack(fill="both", expand=True)

    def _render_history_meds(self, parent):
        card = ModernCard(parent, accent="#0284C7", padx=12, pady=12)
        card.pack(fill="both", expand=True)

        cols = ("id", "time", "patient", "medicine", "qty", "total", "status")
        tree = ttk.Treeview(card.body, columns=cols, show="headings", height=16)
        for col, title, w in [
            ("id", "ID Order", 105),
            ("time", "Waktu", 130),
            ("patient", "Pasien", 145),
            ("medicine", "Nama Obat", 210),
            ("qty", "Jumlah", 80),
            ("total", "Total", 130),
            ("status", "Status", 100),
        ]:
            tree.heading(col, text=title)
            tree.column(col, width=w, anchor="w")

        rows = [
            o for o in self.repo.orders
            if self.current_user.role == "admin" or o.patient_username == self.current_user.username
        ]
        for o in rows:
            tree.insert("", "end", values=(o.order_id, o.ordered_at, o.patient_name, o.medicine_name, f"{o.quantity} pcs", format_rupiah(o.total_price), o.status))

        tree.pack(fill="both", expand=True)

    def _render_history_checkup(self, parent):
        card = ModernCard(parent, accent="#059669", padx=12, pady=12)
        card.pack(fill="both", expand=True)

        cols = ("id", "date", "time", "patient", "package", "doctor", "status", "result")
        tree = ttk.Treeview(card.body, columns=cols, show="headings", height=16)
        for col, title, w in [
            ("id", "ID", 85),
            ("date", "Tanggal", 100),
            ("time", "Jam", 75),
            ("patient", "Pasien", 130),
            ("package", "Pemeriksaan", 200),
            ("doctor", "Dokter", 160),
            ("status", "Status", 95),
            ("result", "Hasil", 250),
        ]:
            tree.heading(col, text=title)
            tree.column(col, width=w, anchor="w")

        rows = [
            k for k in self.repo.checkups
            if self.current_user.role == "admin" or k.patient_username == self.current_user.username
        ]
        for k in rows:
            tree.insert("", "end", values=(k.checkup_id, k.checkup_date, k.checkup_time, k.patient_name, k.package_name, k.doctor_name, k.status, k.result_notes))

        tree.pack(fill="both", expand=True)


# ==============================================================================
# 6. MAIN APPLICATION CONTROLLER
# ==============================================================================

class ClinicApp(tk.Tk):
    """Kelas utama aplikasi desktop Klinik Sehat Medika."""

    def __init__(self):
        super().__init__()
        self.title("Klinik Sehat Medika — Sistem Informasi & Layanan Kesehatan")
        self.geometry("1180x730")
        self.minsize(1000, 620)
        self.configure(bg=ClinicTheme.BG_APP)

        self._configure_ttk_styles()
        self.asset_manager = MedicineAssetManager("assets_obat")
        self.repo = ClinicRepository("klinik_data.json", self.asset_manager)
        self.current_view: tk.Frame | None = None

        self.show_auth_view()

    def _configure_ttk_styles(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Treeview",
            background="#FFFFFF",
            foreground=ClinicTheme.TEXT_PRIMARY,
            rowheight=30,
            fieldbackground="#FFFFFF",
            borderwidth=0,
            font=("Segoe UI", 9),
        )
        style.configure(
            "Treeview.Heading",
            background="#EDF7F6",
            foreground=ClinicTheme.TEXT_PRIMARY,
            relief="flat",
            font=("Segoe UI", 9, "bold"),
        )
        style.map("Treeview", background=[("selected", "#CCFBF1")], foreground=[("selected", "#0F172A")])

    def _swap_view(self, new_view: tk.Frame):
        if self.current_view is not None:
            self.current_view.destroy()
        self.current_view = new_view
        self.current_view.pack(fill="both", expand=True)

    def show_auth_view(self):
        auth_view = AuthView(self, self.repo, on_login_success=self.show_workspace_view)
        self._swap_view(auth_view)

    def show_workspace_view(self, user: UserAccount):
        workspace = ClinicWorkspaceView(self, self.repo, user, on_logout=self.show_auth_view)
        self._swap_view(workspace)


if __name__ == "__main__":
    app = ClinicApp()
    app.mainloop()