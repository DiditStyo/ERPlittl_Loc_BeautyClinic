import csv
import json
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DIR_HASIL = BASE_DIR / "hasil"
DIR_HASIL.mkdir(parents=True, exist_ok=True)

# Single Source of Truth database rekam medis pasien
CSV_PASIEN_PATH = DIR_HASIL / "hasil_tes_kesehatan.csv"
CSV_INVENTORI_PATH = DIR_HASIL / "database_inventori.csv"
CSV_KEUANGAN_PATH = DIR_HASIL / "database_keuangan.csv"

def inisialisasi_database_lengkap():
    if not CSV_PASIEN_PATH.exists() or CSV_PASIEN_PATH.stat().st_size == 0:
        with open(CSV_PASIEN_PATH, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                "Waktu Cetak", "Nama", "Tanggal Lahir", "Umur (Tahun)", "Usia (Bulan)",
                "Kategori Medis", "Tinggi (cm)", "Berat Aktual (kg)", "Berat Ideal (kg)",
                "BMI", "Status Gizi", "Jabatan", "Golongan Darah", "Jenis Kulit", "Keluhan Medis"
            ])

    if not CSV_INVENTORI_PATH.exists() or CSV_INVENTORI_PATH.stat().st_size == 0:
        with open(CSV_INVENTORI_PATH, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                "SKU", "NamaBarang", "SifatBarang", "Kategori",
                "HargaBeliHPP", "HargaJual", "StokKuantitas", "ReorderLevel", "Satuan", "TotalTerjual"
            ])

    if not CSV_KEUANGAN_PATH.exists() or CSV_KEUANGAN_PATH.stat().st_size == 0:
        with open(CSV_KEUANGAN_PATH, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                "IDTransaksi", "Tanggal", "TipeTransaksi", "Kategori",
                "JumlahRp", "Keterangan", "MetodePembayaran", "SKUBarangTerkait", "QtyBarang"
            ])

inisialisasi_database_lengkap()

# --- FUNGSI DATA PASIEN ---
def ambil_daftar_nama_A_Z():
    if not CSV_PASIEN_PATH.exists():
        return []
    nama_set = set()
    with open(CSV_PASIEN_PATH, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)
        for row in reader:
            if row and len(row) > 1 and row[1].strip():
                nama_set.add(" ".join(row[1].strip().split()).title())
    return sorted(list(nama_set))

def ambil_list_tanggal_entri_nama(nama):
    if not CSV_PASIEN_PATH.exists(): return []
    tgl_list = []
    with open(CSV_PASIEN_PATH, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)
        for row in reader:
            if row and len(row) > 1 and " ".join(row[1].strip().split()).lower() == " ".join(nama.strip().split()).lower():
                tgl_list.append(row[0])
    return tgl_list

def cek_apakah_data_sudah_ada(nama, dob):
    if not CSV_PASIEN_PATH.exists(): return False, None
    with open(CSV_PASIEN_PATH, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)
        for row in reader:
            if row and len(row) > 2 and " ".join(row[1].strip().split()).lower() == " ".join(nama.strip().split()).lower() and row[2].strip() == dob.strip():
                return True, row[1]
    return False, None

def simpan_ke_csv(person, bmi, status_gizi, bb_ideal, target_kalori, catatan_dokter="-", jenis_kulit="Normal"):
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    val_dob = getattr(person, "tanggal_lahir", getattr(person, "dob", "-"))
    val_umur_thn = str(getattr(person, "umur", getattr(person, "umur_tahun", 0)))
    val_umur_bln = str(getattr(person, "usia_bulan", getattr(person, "bulan", 0)))
    val_kategori = person.kategori().value if hasattr(person, "kategori") else "Dewasa"
    val_tinggi = str(getattr(person, "tinggi_badan", getattr(person, "tinggi", 0)))
    val_berat = str(getattr(person, "berat_aktual", getattr(person, "berat", 0)))
    val_jabatan = str(getattr(person, "jabatan", "-"))
    val_goldar = str(getattr(person, "golongan_darah", getattr(person, "gol_darah", "-")))
    val_kalori = str(round(float(target_kalori), 1)) if target_kalori else "2000"

    with open(CSV_PASIEN_PATH, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            now_str, person.nama, val_dob, val_umur_thn, val_umur_bln,
            val_kategori, val_tinggi, val_berat, str(round(bb_ideal, 1)),
            str(round(bmi, 1)), status_gizi, val_jabatan, val_goldar,
            val_kalori, catatan_dokter, jenis_kulit, "-", "-", "-"
        ])

def simpan_ke_txt(person, laporan_teks):
    filename = DIR_HASIL / f"{person.nama.replace(' ', '_')}_laporan.txt"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(laporan_teks)

def edit_baris_database_csv(tgl_entri, nama_lama, nama_baru, gol_darah, dob, tinggi, berat, jabatan, catatan, jenis_kulit="Normal", keluhan_medis="-", tgl_booking="-", jam_booking="-"):
    if not CSV_PASIEN_PATH.exists(): return
    rows = []
    with open(CSV_PASIEN_PATH, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader, None)
        if header: rows.append(header)
        for r in reader:
            if r and len(r) > 1 and r[0] == tgl_entri and " ".join(r[1].strip().split()).lower() == " ".join(nama_lama.strip().split()).lower():
                while len(r) < 19:
                    r.append("-")
                r[1] = nama_baru
                r[2] = dob
                r[6] = str(tinggi)
                r[7] = str(berat)
                r[11] = jabatan
                r[12] = gol_darah
                r[14] = catatan
                r[15] = jenis_kulit
                r[16] = keluhan_medis
                r[17] = tgl_booking
                r[18] = jam_booking
            rows.append(r)

    with open(CSV_PASIEN_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerows(rows)

def hapus_seluruh_data_nama_dari_csv(nama):
    if not CSV_PASIEN_PATH.exists(): return
    rows = []
    with open(CSV_PASIEN_PATH, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader, None)
        if header: rows.append(header)
        for r in reader:
            if r and len(r) > 1 and " ".join(r[1].strip().split()).lower() != " ".join(nama.strip().split()).lower():
                rows.append(r)

    with open(CSV_PASIEN_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerows(rows)

def proses_bulk_import_csv(file_path):
    count = 0
    with open(file_path, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)
        with open(CSV_PASIEN_PATH, "a", newline="", encoding="utf-8") as f_out:
            writer = csv.writer(f_out)
            for r in reader:
                if r:
                    writer.writerow(r)
                    count += 1
    return True, {"total_orang": count}

def eksport_dokumen_multi_format(filepath, teks_laporan, is_kelompok=False, rows_data=None):
    p = Path(filepath)
    with open(p, "w", encoding="utf-8") as f:
        f.write(teks_laporan)

# FUNGSI UPDATE CATATAN MEDIS & AESTHETIC PASIEN (DARI VISION OCR / VOICE)
def update_catatan_dan_aesthetic_pasien(nama, catatan_baru, jenis_kulit=None):
    """
    Memperbarui kolom 'Catatan Dokter / Keterangan Klinis' (dan jenis kulit jika ada)
    pada entri terbaru pasien berdasarkan nama.
    """
    if not CSV_PASIEN_PATH.exists():
        return False, "Database pasien tidak ditemukan!"

    rows = []
    updated = False
    
    with open(CSV_PASIEN_PATH, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader, None)
        if header:
            rows.append(header)
        
        # Tampung semua baris data
        all_data = list(reader)

    # Cari baris entri paling terakhir untuk nama pasien ini
    target_idx = -1
    for i in range(len(all_data) - 1, -1, -1):
        r = all_data[i]
        if r and len(r) > 1 and " ".join(r[1].strip().split()).lower() == " ".join(nama.strip().split()).lower():
            target_idx = i
            break

    if target_idx != -1:
        row = all_data[target_idx]
        # Pastikan panjang elemen kolom aman (minimal 15 kolom)
        while len(row) < 15:
            row.append("-")
        
        # Gabungkan catatan lama dengan catatan baru hasil Scan OCR / Voice
        catatan_lama = row[14].strip()
        if catatan_lama and catatan_lama != "-":
            row[14] = f"{catatan_lama} | {catatan_baru}"
        else:
            row[14] = catatan_baru
            
        # Update jenis kulit jika disuplai
        if jenis_kulit and len(row) > 13:
            row[13] = jenis_kulit
            
        updated = True

    # Tulis kembali ke CSV
    rows.extend(all_data)
    with open(CSV_PASIEN_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerows(rows)

    if updated:
        return True, f"Catatan medis pasien '{nama}' berhasil diperbarui!"
    else:
        return False, f"Pasien atas nama '{nama}' tidak ditemukan di database."

# --- FUNGSI INVENTORI & STOK ---
def tambah_barang_inventori(nama, sifat, kategori, hpp, harga_jual, qty, satuan="pcs", reorder=5):
    sku = f"SKU-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    with open(CSV_INVENTORI_PATH, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([sku, nama, sifat, kategori, hpp, harga_jual, qty, reorder, satuan, 0])
    return True, f"Barang '{nama}' ({sku}) berhasil didaftarkan!"

def ambil_daftar_inventori_lengkap():
    if not CSV_INVENTORI_PATH.exists(): return []
    rows = []
    with open(CSV_INVENTORI_PATH, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)
        for r in reader:
            if r and len(r) > 1: rows.append(r)
    return rows

# --- FUNGSI KEUANGAN ---
def tambah_transaksi_keuangan(tipe, kategori, jumlah_rp, keterangan="-", metode="Cash", sku_terkait="-", qty=0):
    id_trx = f"TRX-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    tgl_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(CSV_KEUANGAN_PATH, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([id_trx, tgl_str, tipe.upper(), kategori, jumlah_rp, keterangan, metode, sku_terkait, qty])
    return True, f"Transaksi {id_trx} dicatat!"

def ambil_riwayat_keuangan_lengkap():
    if not CSV_KEUANGAN_PATH.exists(): return []
    rows = []
    with open(CSV_KEUANGAN_PATH, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)
        for r in reader:
            if r and len(r) >= 5: rows.append(r)
    return rows

def load_ringkasan_keuangan_komprehensif():
    if not CSV_KEUANGAN_PATH.exists():
        return {"income": 0, "opex": 0, "net_profit": 0}

    total_income, total_opex = 0, 0
    with open(CSV_KEUANGAN_PATH, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)
        for r in reader:
            if len(r) >= 5:
                try:
                    val = float(r[4])
                    if r[2].upper() == "INCOME": total_income += val
                    elif r[2].upper() in ["PENGELUARAN", "OPEX"]: total_opex += val
                except ValueError: pass

    return {"income": total_income, "opex": total_opex, "net_profit": total_income - total_opex}

def baca_riwayat_csv():
    if not CSV_PASIEN_PATH.exists():
        print("Belum ada data rekam medis.")
        return
    with open(CSV_PASIEN_PATH, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        for row in reader:
            if row:
                print(" | ".join(row[:11]))

def buat_grafik_tren():
    import matplotlib.pyplot as plt
    if not CSV_PASIEN_PATH.exists():
        print("Belum ada data untuk grafik.")
        return
    nama_list = ambil_daftar_nama_A_Z()
    if not nama_list:
        print("Belum ada data nama di database.")
        return
    print("\nDaftar Pasien:")
    for i, nm in enumerate(nama_list, 1):
        print(f"[{i}] {nm}")
    pilih = input("Pilih nomor pasien: ").strip()
    try:
        idx = int(pilih) - 1
        nama_target = nama_list[idx]
    except (ValueError, IndexError):
        print("Pilihan tidak valid.")
        return
    
    tgl_list = []
    bb_list = []
    with open(CSV_PASIEN_PATH, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)
        for r in reader:
            if r and len(r) > 7 and " ".join(r[1].strip().split()).lower() == nama_target.lower():
                tgl_list.append(r[0][:10])
                try:
                    bb_list.append(float(r[7]))
                except ValueError:
                    pass
    if not bb_list:
        print(f"Tidak ada data berat untuk {nama_target}.")
        return
    plt.figure(figsize=(8, 4))
    plt.plot(tgl_list, bb_list, marker="o", color="#00bcff")
    plt.title(f"Tren Berat Badan - {nama_target}")
    plt.xlabel("Tanggal")
    plt.ylabel("Berat (kg)")
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.show()