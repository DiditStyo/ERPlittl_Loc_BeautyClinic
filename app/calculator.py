from app.person import Person, Kategori

def berat_ideal_bayi(p: Person) -> float:
    return 3.0 + (p.usia_bulan * 0.7)

def berat_ideal_balita(p: Person) -> float:
    umur_tahun_desimal = p.usia_bulan / 12
    return (umur_tahun_desimal * 2) + 8

def berat_ideal_anak(p: Person) -> float:
    return (p.umur * 7 - 5) / 2

def berat_ideal_dewasa(p: Person) -> float:
    berat_dasar = p.tinggi_badan - 100
    if p.tinggi_badan > 150:
        return berat_dasar - (0.10 * berat_dasar)
    else:
        return berat_dasar

def hitung_bmi_dan_kategori(p: Person) -> tuple[float, str, str]:
    tinggi_m = p.tinggi_badan / 100
    bmi = p.berat_aktual / (tinggi_m ** 2)
    
    if bmi < 18.5:
        status = "Kurus (Underweight)"
        definisi = "Berat badan di bawah proporsi normal. Disarankan meningkatkan asupan nutrisi seimbang."
    elif bmi < 23.0:
        status = "Normal (Ideal)"
        definisi = "Berat badan proporsional dan sehat. Pertahankan pola makan dan olahraga!"
    elif bmi < 25.0:
        status = "Kelebihan Berat Badan (Overweight)"
        definisi = "Berisiko kelebihan berat badan. Atur porsi makan dan tingkatkan aktivitas fisik."
    else:
        status = "Obesitas"
        definisi = "Berat badan jauh melebihi proporsi ideal. Disarankan mengatur defisit kalori aktif."
        
    return bmi, status, definisi

def hitung_kalori_dewasa_lansia(p: Person, status_gizi: str, is_lansia: bool = False) -> tuple[float, float, float, str]:
    """Menghitung BMR (Mifflin-St Jeor) dengan penyesuaian faktor usia lansia"""
    bmr = (10 * p.berat_aktual) + (6.25 * p.tinggi_badan) - (5 * p.umur) + 5
    
    # Faktor aktivitas: Lansia diasumsikan aktivitas ringan (1.2), Dewasa aktivitas sedang (1.375)
    faktor_aktif = 1.2 if is_lansia else 1.375
    tdee = bmr * faktor_aktif
    
    if "Kurus" in status_gizi:
        target_kalori = tdee + (300 if is_lansia else 400) # Lansia surplusnya tidak boleh terlalu drastis
        solusi = f"Surplus Kalori Nyaman (Target: {target_kalori:.0f} kkal/hari untuk menaikkan massa otot)."
    elif "Kelebihan" in status_gizi or "Obesitas" in status_gizi:
        target_kalori = tdee - (300 if is_lansia else 500) # Defisit aman lansia agar tidak lemas
        solusi = f"Defisit Kalori Aman (Target: {target_kalori:.0f} kkal/hari untuk mengontrol kadar lemak)."
    else:
        target_kalori = tdee
        solusi = f"Maintenance Kalori (Target: {target_kalori:.0f} kkal/hari untuk menjaga stabilitas energi tubuh)."
        
    return bmr, tdee, target_kalori, solusi

def hitung_berat_ideal(p: Person) -> tuple[str, float, str, float, float]:
    kategori = p.kategori()
    
    if kategori in [Kategori.BAYI, Kategori.BALITA, Kategori.ANAK]:
        if kategori == Kategori.BAYI: bb_ideal = berat_ideal_bayi(p)
        elif kategori == Kategori.BALITA: bb_ideal = berat_ideal_balita(p)
        else: bb_ideal = berat_ideal_anak(p)
    else:
        bb_ideal = berat_ideal_dewasa(p)
        
    bmi, status, definisi = hitung_bmi_dan_kategori(p)
    
    lines = [
        "\n📊 HASIL ANALISIS KESEHATAN SISTEM",
        "=" * 50,
        f"Nama            : {p.nama}",
        f"Tanggal Lahir   : {p.tanggal_lahir}",
        f"Umur Sistem     : {p.umur} Tahun ({p.usia_bulan} Bulan)",
        f"Kategori Medis  : {kategori.value}"
    ]
    
    if p.jabatan: lines.append(f"Jabatan         : {p.jabatan}")
    if p.golongan_darah: lines.append(f"Golongan Darah  : {p.golongan_darah}")
        
    lines.extend([
        "-" * 50,
        f"Tinggi Badan    : {p.tinggi_badan} cm",
        f"Berat Aktual    : {p.berat_aktual} kg",
        f"Berat BB Ideal  : {bb_ideal:.1f} kg",
        "-" * 50,
        f"Nilai BMI       : {bmi:.1f}",
        f"Status Gizi     : {status}",
        "\n💡 DEFINISI MEDIS:",
        definisi
    ])
    
    target_kalori_csv = 0.0
    # 🔥 Integrasi logika kalori untuk Dewasa & Lansia
    if kategori in [Kategori.DEWASA, Kategori.LANSIA]:
        bmr, tdee, target_kalori, solusi = hitung_kalori_dewasa_lansia(p, status, is_lansia=(kategori == Kategori.LANSIA))
        target_kalori_csv = target_kalori
        lines.extend([
            "-" * 50,
            f"🔥 ANALISIS ENERGI HARIAN ({kategori.value.upper()}):",
            f" Metabolisme Basal (BMR)  : {bmr:.0f} kkal/hari",
            f" Kebutuhan Energi (TDEE)  : {tdee:.0f} kkal/hari",
            f" Rekomendasi Nutrisi      : {solusi}"
        ])
        
    lines.append("=" * 50)
    text_report = "\n".join(lines)
    
    return text_report, bmi, status, bb_ideal, target_kalori_csv