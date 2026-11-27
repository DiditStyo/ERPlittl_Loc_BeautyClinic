import customtkinter as ctk

class ComparisonMatrixDialog(ctk.CTkToplevel):
    def __init__(self, parent, data_rows):
        super().__init__(parent)
        self.data_rows = data_rows
        
        self.title("⚔️ Head-to-Head Comparison Matrix - BI Enterprise")
        self.geometry("650x580")
        self.resizable(False, False)

        self.lift()
        self.attributes("-topmost", True)
        self.grab_set()

        self._build_ui()

    def _build_ui(self):
        ctk.CTkLabel(
            self, 
            text="⚔️ MATRIKS PERBANDINGAN ANGGOTA (HEAD-TO-HEAD)", 
            font=ctk.CTkFont(size=15, weight="bold")
        ).pack(pady=(15, 10))

        frame_select = ctk.CTkFrame(self)
        frame_select.pack(fill="x", padx=20, pady=5)
        frame_select.grid_columnconfigure((0, 1), weight=1)

        nama_list = [f"{r[1].title()}" for r in self.data_rows]

        ctk.CTkLabel(frame_select, text="Anggota Pertama (A):", font=ctk.CTkFont(size=11, weight="bold")).grid(row=0, column=0, padx=10, pady=(5,0), sticky="w")
        self.drop_a = ctk.CTkOptionMenu(frame_select, values=nama_list, command=self.proses_komparasi)
        self.drop_a.grid(row=1, column=0, padx=10, pady=(0,10), sticky="ew")

        ctk.CTkLabel(frame_select, text="Anggota Kedua (B):", font=ctk.CTkFont(size=11, weight="bold")).grid(row=0, column=1, padx=10, pady=(5,0), sticky="w")
        self.drop_b = ctk.CTkOptionMenu(frame_select, values=nama_list, command=self.proses_komparasi)
        if len(nama_list) > 1:
            self.drop_b.set(nama_list[1])
        self.drop_b.grid(row=1, column=1, padx=10, pady=(0,10), sticky="ew")

        self.card_container = ctk.CTkFrame(self, fg_color="#111827", corner_radius=10)
        self.card_container.pack(fill="both", expand=True, padx=20, pady=(10, 20))

        self.proses_komparasi(None)

    def proses_komparasi(self, choice):
        for w in self.card_container.winfo_children():
            w.destroy()

        nama_a = self.drop_a.get()
        nama_b = self.drop_b.get()

        row_a = next((r for r in self.data_rows if r[1].title() == nama_a), None)
        row_b = next((r for r in self.data_rows if r[1].title() == nama_b), None)

        if not row_a or not row_b:
            return

        if nama_a == nama_b:
            ctk.CTkLabel(
                self.card_container, 
                text="⚠️ Silakan pilih dua anggota yang berbeda untuk membandingkan matriks.", 
                font=ctk.CTkFont(size=12),
                text_color="#f9b115"
            ).pack(expand=True)
            return

        try:
            bb_a, bb_b = float(row_a[7]), float(row_b[7])
            bmi_a, bmi_b = float(row_a[9]), float(row_b[9])
            tg_a, tg_b = float(row_a[6]), float(row_b[6])
            kal_a = float(row_a[13]) if row_a[13] != "-" else 0.0
            kal_b = float(row_b[13]) if row_b[13] != "-" else 0.0
        except ValueError:
            bb_a, bb_b, bmi_a, bmi_b, tg_a, tg_b, kal_a, kal_b = 0, 0, 0, 0, 0, 0, 0, 0

        grid_frame = ctk.CTkFrame(self.card_container, fg_color="transparent")
        grid_frame.pack(fill="both", expand=True, padx=15, pady=15)
        grid_frame.grid_columnconfigure((0, 1, 2), weight=1)

        ctk.CTkLabel(grid_frame, text=f"👤 {nama_a.upper()}", font=ctk.CTkFont(size=13, weight="bold"), text_color="#00bcff").grid(row=0, column=0, pady=5)
        ctk.CTkLabel(grid_frame, text="PARAMETIK MEDIS", font=ctk.CTkFont(size=11, weight="bold"), text_color="gray60").grid(row=0, column=1, pady=5)
        ctk.CTkLabel(grid_frame, text=f"👤 {nama_b.upper()}", font=ctk.CTkFont(size=13, weight="bold"), text_color="#2eb85c").grid(row=0, column=2, pady=5)

        metrics = [
            ("Jabatan", row_a[11], row_b[11]),
            ("Usia (Tahun)", f"{row_a[3]} Thn", f"{row_b[3]} Thn"),
            ("Tinggi Badan", f"{tg_a} cm", f"{tg_b} cm"),
            ("Berat Badan", f"{bb_a} kg", f"{bb_b} kg"),
            ("Indeks BMI", f"{bmi_a}", f"{bmi_b}"),
            ("Kategori Gizi", row_a[10], row_b[10]),
            ("Target Kalori", f"{kal_a:.0f} kkal", f"{kal_b:.0f} kkal"),
        ]

        for i, (label, val_a, val_b) in enumerate(metrics, start=1):
            bg = "#1f2937" if i % 2 == 0 else "transparent"
            r_frame = ctk.CTkFrame(grid_frame, fg_color=bg)
            r_frame.grid(row=i, column=0, columnspan=3, sticky="ew", pady=2)
            r_frame.grid_columnconfigure((0, 1, 2), weight=1)

            ctk.CTkLabel(r_frame, text=val_a, font=ctk.CTkFont(size=11, weight="bold")).grid(row=0, column=0, pady=4)
            ctk.CTkLabel(r_frame, text=label, font=ctk.CTkFont(size=10), text_color="gray70").grid(row=0, column=1, pady=4)
            ctk.CTkLabel(r_frame, text=val_b, font=ctk.CTkFont(size=11, weight="bold")).grid(row=0, column=2, pady=4)

        selisih_bb = abs(bb_a - bb_b)
        selisih_bmi = abs(bmi_a - bmi_b)
        
        diff_txt = f"📊 INSIGHT KOMPARASI: Selisih Berat Badan: {selisih_bb:.1f} kg | Selisih BMI: {selisih_bmi:.1f} poin"
        lbl_diff = ctk.CTkLabel(self.card_container, text=diff_txt, font=ctk.CTkFont(size=11, weight="bold"), text_color="#f9b115")
        lbl_diff.pack(pady=(5, 15))