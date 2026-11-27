from app.person import Person
from app.calculator import hitung_berat_ideal
from app.input_helper import input_required, input_optional, input_float, input_tanggal_dan_hitung_umur
from app.file_handler import simpan_ke_txt, simpan_ke_csv, baca_riwayat_csv, buat_grafik_tren

def menu_hitung_baru():
    print("\n" + "=" * 45)
    print("     [1] INPUT DATA KESEHATAN BARU     ")
    print("=" * 45)

    try:
        nama = input_required("Masukkan Nama: ")
        tanggal_lahir, umur_tahun, usia_bulan = input_tanggal_dan_hitung_umur("Masukkan Tanggal Lahir (YYYY-MM-DD): ")
        tinggi = input_float("Masukkan Tinggi Badan (cm): ")
        berat = input_float("Masukkan Berat Badan Saat Ini (kg): ")

        jabatan = input_optional("Masukkan Jabatan (Opsional - Tekan Enter jika kosong): ")
        golongan = input_optional("Masukkan Golongan Darah (Opsional - Tekan Enter jika kosong): ")

        p = Person(
            nama=nama,
            tanggal_lahir=tanggal_lahir,
            umur_tahun=umur_tahun,
            usia_bulan=usia_bulan,
            tinggi_badan=tinggi,
            berat_aktual=berat,
            jabatan=jabatan,
            golongan_darah=golongan
        )

        # 🔥 PERBAIKAN DI SINI: Ditambahkan variabel ', target_kalori' di ujung kiri
        laporan_hasil, bmi, status, bb_ideal, target_kalori = hitung_berat_ideal(p)
        print(laporan_hasil)

        opsi_simpan = input("\n💾 Simpan hasil ke file (.txt & .csv)? (y/n): ").strip().lower()
        if opsi_simpan == "y":
            simpan_ke_txt(p, laporan_hasil)
            # 🔥 PERBAIKAN DI SINI: Ditambahkan argumen 'target_kalori' saat memanggil fungsi simpan
            simpan_ke_csv(p, bmi, status, bb_ideal, target_kalori)
            print("✅ Sukses! Data dicatat di folder hasil.")

    except ValueError as e:
        print(f"❌ Terjadi Kesalahan Input: {e}")

def main():
    while True:
        print("\n" + "=" * 45)
        print("     KALKULATOR BERAT BADAN IDEAL SMART     ")
        print("=" * 45)
        print(" [1] Hitung Berat Badan Ideal Baru")
        print(" [2] Lihat Riwayat Data Terpilih (Terminal)")
        print(" [3] Lihat Grafik Tren Berat Badan (Pop-Up)")
        print(" [4] Keluar dari Program")
        print("=" * 45)
        
        pilihan = input("Pilih menu (1/2/3/4): ").strip()
        
        if pilihan == "1":
            menu_hitung_baru()
        elif pilihan == "2":
            baca_riwayat_csv()
            input("\nTekan [Enter] untuk kembali ke Menu Utama...")
        elif pilihan == "3":
            print("\n📈 --- MENU GRAFIK TREN ---")
            buat_grafik_tren()
            input("\nTekan [Enter] untuk kembali ke Menu Utama...")
        elif pilihan == "4":
            print("\n👋 Terima kasih telah menggunakan kalkulator berat badan ideal!")
            break
        else:
            print("❌ Pilihan tidak valid! Sila pilih angka 1 sampai 4.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n⛔ Program dihentikan oleh pengguna.")