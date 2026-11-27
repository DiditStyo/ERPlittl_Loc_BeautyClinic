import customtkinter as ctk

class SimulasiTargetDialog(ctk.CTkToplevel):
    def __init__(self, parent, nama, bb_aktual, bb_ideal, target_kalori_dasar):
        super().__init__(parent)
        self.nama = nama
        self.bb_aktual = float(bb_aktual)
        self.bb_ideal = float(bb_ideal)
        self.kalori_dasar = float(target_kalori_dasar) if target_kalori_dasar != "-" else 2000.0

        self.title(f"🎯 Target Tracker & Simulasi Capaian - {nama}")
        self.geometry("480x580")
        self.resizable(False, False)

        self.lift()
        self.attributes("-topmost", True)
        self.grab_set()

        self._build_ui()

    def _build_ui(self):
        ctk.CTkLabel(
            self, 
            text=f"🎯 SIMULASI TARGET KESEHATAN\n{self.nama.upper()}", 
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=(15, 10))

        card_summary = ctk.CTkFrame(self, fg_color="#1f2937", corner_radius=10)
        card_summary.pack(fill="x", padx=20, pady=5)

        selisih = self.bb_aktual - self.bb_ideal
        if abs(selisih) < 0.5:
            gap_txt = "BERAT BADAN SUDAH IDEAL! 🎉"
            gap_color = "#2eb85c"
            self.mode_target = "MAINTAIN"
        elif selisih > 0:
            gap_txt = f"BUTUH TURUN: {selisih:.1f} KG"
            gap_color = "#d32f2f"
            self.mode_target = "TURUN"
        else:
            gap_txt = f"BUTUH NAIK: {abs(selisih):.1f} KG"
            gap_color = "#f9b115"
            self.mode_target = "NAIK"

        f_gap = ctk.CTkFrame(card_summary, fg_color="transparent")
        f_gap.pack(pady=10)

        ctk.CTkLabel(f_gap, text=f"Aktual: {self.bb_aktual} kg  ➔  Ideal Target: {self.bb_ideal} kg", font=ctk.CTkFont(size=12)).pack()
        ctk.CTkLabel(f_gap, text=gap_txt, font=ctk.CTkFont(size=15, weight="bold"), text_color=gap_color).pack(pady=(5, 0))

        ctk.CTkLabel(self, text="Pilih Rencana Kecepatan Program (Pace):", font=ctk.CTkFont(size=11, weight="bold")).pack(anchor="w", padx=20, pady=(15, 5))

        self.opt_pace = ctk.CTkOptionMenu(
            self, 
            values=[
                "0.25 kg / minggu (Santai & Konsisten)",
                "0.50 kg / minggu (Standar Medis Rekomendasi)",
                "0.75 kg / minggu (Program Intensif)",
                "1.00 kg / minggu (Program Maksimal)"
            ],
            command=self.hitung_simulasi
        )
        self.opt_pace.pack(fill="x", padx=20, pady=5)

        self.res_frame = ctk.CTkFrame(self, fg_color="#111827", corner_radius=10)
        self.res_frame.pack(fill="both", expand=True, padx=20, pady=(15, 20))

        self.lbl_estimasi_waktu = ctk.CTkLabel(self.res_frame, text="", font=ctk.CTkFont(size=13, weight="bold"), text_color="#00bcff")
        self.lbl_estimasi_waktu.pack(pady=(15, 5))

        self.lbl_asupan_kalori = ctk.CTkLabel(self.res_frame, text="", font=ctk.CTkFont(size=12))
        self.lbl_asupan_kalori.pack(pady=5)

        self.lbl_rekomendasi_tips = ctk.CTkLabel(self.res_frame, text="", font=ctk.CTkFont(size=11), text_color="gray70", justify="left")
        self.lbl_rekomendasi_tips.pack(pady=10, padx=15)

        self.hitung_simulasi(self.opt_pace.get())

    def hitung_simulasi(self, choice):
        pace_val = float(choice.split(" ")[0])
        selisih_abs = abs(self.bb_aktual - self.bb_ideal)

        if self.mode_target == "MAINTAIN":
            self.lbl_estimasi_waktu.configure(text="🎯 Status: Pertahankan Pola Hidup Sehat Saat Ini!")
            self.lbl_asupan_kalori.configure(text=f"Asupan Kalori Maintenance: ± {self.kalori_dasar:.0f} kkal / hari")
            self.lbl_rekomendasi_tips.configure(text="• Tetap jaga kualitas tidur 7-8 jam per hari.\n• Imbangi dengan olahraga teratur 150 menit/minggu.")
            return

        minggu_dibutuhkan = selisih_abs / pace_val
        bulan_dibutuhkan = minggu_dibutuhkan / 4.33
        perubahan_kalori_harian = (pace_val * 7700) / 7

        if self.mode_target == "TURUN":
            target_kalori_harian = max(1200.0, self.kalori_dasar - perubahan_kalori_harian)
            txt_waktu = f"⏱ Estimasi Capaian Target: ± {minggu_dibutuhkan:.1f} Minggu ({bulan_dibutuhkan:.1f} Bulan)"
            txt_kalori = f"🔥 Target Asupan Defisit Kalori: ± {target_kalori_harian:.0f} kkal / hari\n(Defisit -{perubahan_kalori_harian:.0f} kkal dari kebutuhan dasar)"
            txt_tips = (
                f"💡 TIPS SUKSES TURUN BERAT BADAN:\n"
                f"• Utamakan asupan protein tinggi & serat (sayur/buah).\n"
                f"• Kurangi konsumsi gula berlebih dan minuman kemasan.\n"
                f"• Kombinasikan latihan beban + kardio secara teratur."
            )
        else:
            target_kalori_harian = self.kalori_dasar + perubahan_kalori_harian
            txt_waktu = f"⏱ Estimasi Capaian Target: ± {minggu_dibutuhkan:.1f} Minggu ({bulan_dibutuhkan:.1f} Bulan)"
            txt_kalori = f"💪 Target Asupan Surplus Kalori: ± {target_kalori_harian:.0f} kkal / hari\n(Surplus +{perubahan_kalori_harian:.0f} kkal dari kebutuhan dasar)"
            txt_tips = (
                f"💡 TIPS SUKSES MENAIKKAN BERAT BADAN SEHAT:\n"
                f"• Tingkatkan porsi makan dengan nutrisi padat (kacang-kacangan, alpukat, susu).\n"
                f"• Lakukan latihan beban (strength training) untuk membentuk massa otot.\n"
                f"• Jangan lewatkan waktu makan utama dan camilan sehat."
            )

        self.lbl_estimasi_waktu.configure(text=txt_waktu)
        self.lbl_asupan_kalori.configure(text=txt_kalori)
        self.lbl_rekomendasi_tips.configure(text=txt_tips)