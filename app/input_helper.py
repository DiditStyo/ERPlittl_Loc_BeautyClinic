from datetime import datetime

def input_required(prompt: str) -> str:
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("❌ Input ini wajib diisi, tidak boleh kosong!")

def input_optional(prompt: str) -> str | None:
    value = input(prompt).strip()
    return value if value else None

def input_float(prompt: str) -> float:
    while True:
        value = input(prompt).strip()
        try:
            val = float(value)
            if val <= 0:
                print("❌ Angka harus lebih besar dari 0!")
                continue
            return val
        except ValueError:
            print("❌ Input harus berupa angka (contoh: 165.5 atau 50)")

def input_tanggal_dan_hitung_umur(prompt: str) -> tuple[str, int, int]:
    while True:
        value = input(prompt).strip()
        try:
            tgl_lahir = datetime.strptime(value, "%Y-%m-%d")
            hari_ini = datetime.now()
            
            if tgl_lahir > hari_ini:
                print("❌ Tanggal lahir tidak boleh di masa depan!")
                continue
                
            tahun = hari_ini.year - tgl_lahir.year
            if (hari_ini.month, hari_ini.day) < (tgl_lahir.month, tgl_lahir.day):
                tahun -= 1
                
            total_bulan = (hari_ini.year - tgl_lahir.year) * 12 + (hari_ini.month - tgl_lahir.month)
            if hari_ini.day < tgl_lahir.day:
                total_bulan -= 1
                
            return value, max(0, tahun), max(0, total_bulan)
        except ValueError:
            print("❌ Format salah! Gunakan format YYYY-MM-DD (Contoh: 1996-07-01)")