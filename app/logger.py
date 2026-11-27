from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
LOG_DIR = BASE_DIR / "logs"
LOG_FILE_PATH = LOG_DIR / "system_audit.log"

def catat_log(user: str, aksi: str, detail: str = "-"):
    """Mencatat log aktivitas sistem ke file logs/system_audit.log"""
    try:
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        waktu_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{waktu_str}] | USER: {user.upper()} | AKSI: {aksi} | DETAIL: {detail}\n"
        
        with open(LOG_FILE_PATH, "a", encoding="utf-8") as f:
            f.write(log_entry)
    except Exception as e:
        print(f"Gagal mencatat log: {e}")

def baca_seluruh_log():
    """Membaca seluruh riwayat log dari file log."""
    if not LOG_FILE_PATH.exists():
        return []
    try:
        with open(LOG_FILE_PATH, "r", encoding="utf-8") as f:
            lines = f.readlines()
            return [line.strip() for line in lines if line.strip()]
    except Exception:
        return []