import json
import hashlib
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
USERS_FILE = BASE_DIR / "app" / "users.json"

def hash_password(password: str) -> str:
    """Mengubah password plain text menjadi SHA-256 hash."""
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

class AuthManager:
    def __init__(self):
        self.current_user = None
        self.current_role = None
        self.users = self._load_users()

    def _load_users(self):
        """Memuat data user dari file JSON. 
        Jika file belum ada, kembalikan dict kosong tanpa membuat file default (agar memicu First-Time Setup).
        """
        if not USERS_FILE.exists():
            return {}

        try:
            with open(USERS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                # Migrasi otomatis jika masih ada password plain text
                updated = False
                for uname, info in list(data.items()):
                    if "password" in info:
                        info["password_hash"] = hash_password(info.pop("password"))
                        updated = True
                if updated:
                    self._save_users_to_file(data)
                return data
        except Exception:
            return {}

    def _save_users_to_file(self, data):
        """Menyimpan data user ke file users.json."""
        USERS_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(USERS_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

    # ==========================================
    # LOGIKA FIRST TIME SETUP & INTEGRASI GUI
    # ==========================================
    def is_first_run(self) -> bool:
        """Cek apakah file users.json belum ada atau datanya masih kosong."""
        return not USERS_FILE.exists() or len(self.users) == 0

    def create_master_admin(self, username, password):
        """Membuat akun Master Admin pertama kali saat First-Time Setup."""
        username = username.strip().lower()
        if not username or not password:
            return False, "Username dan Password tidak boleh kosong!"

        # Inisialisasi data bersih hanya dengan 1 akun Master Admin
        self.users = {
            username: {
                "password_hash": hash_password(password),
                "role": "admin"
            }
        }
        self._save_users_to_file(self.users)
        self.current_user = username
        self.current_role = "admin"
        return True, f"Master Admin '{username}' berhasil dibuat!"

    # ==========================================
    # FITUR AUTENTIKASI STANDARD
    # ==========================================
    def login(self, username, password):
        username = username.strip().lower()
        if username in self.users:
            input_hash = hash_password(password)
            if self.users[username].get("password_hash") == input_hash:
                self.current_user = username
                self.current_role = self.users[username].get("role", "user")
                return True, "Login Berhasil!"
        return False, "Username atau Password salah!"

    def logout(self):
        self.current_user = None
        self.current_role = None

    def is_admin(self):
        return self.current_role == "admin"

    # ==========================================
    # FITUR CRUD MANAJEMEN USER (ADMIN ONLY)
    # ==========================================
    def tambah_user(self, username, password, role="user"):
        username = username.strip().lower()
        if username in self.users:
            return False, f"Username '{username}' sudah terdaftar!"
        
        self.users[username] = {
            "password_hash": hash_password(password),
            "role": role
        }
        self._save_users_to_file(self.users)
        return True, f"Akun '{username}' berhasil ditambahkan!"

    def edit_user_role(self, username, new_role):
        username = username.strip().lower()
        if username not in self.users:
            return False, "Username tidak ditemukan!"
        
        self.users[username]["role"] = new_role
        self._save_users_to_file(self.users)
        return True, f"Role akun '{username}' diperbarui menjadi '{new_role.upper()}'!"

    def reset_password(self, username, new_password):
        username = username.strip().lower()
        if username not in self.users:
            return False, "Username tidak ditemukan!"
        
        self.users[username]["password_hash"] = hash_password(new_password)
        self._save_users_to_file(self.users)
        return True, f"Password untuk akun '{username}' berhasil di-reset!"

    def hapus_user(self, username):
        username = username.strip().lower()
        if username not in self.users:
            return False, "Username tidak ditemukan!"
        if username == self.current_user:
            return False, "Anda tidak bisa menghapus akun yang sedang digunakan untuk login!"
        
        del self.users[username]
        self._save_users_to_file(self.users)
        return True, f"Akun '{username}' berhasil dihapus dari sistem!"