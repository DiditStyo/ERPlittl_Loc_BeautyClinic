import customtkinter as ctk
from tkinter import messagebox
from app.file_handler import tambah_transaksi_keuangan, load_ringkasan_keuangan_komprehensif

class FinanceManagementDialog(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("💰 Manajer Keuangan & OpEx Harian - Smart BI V5 Pro")
        self.geometry("600x550")
        self.resizable(False, False)
        self.lift()
        self.attributes("-topmost", True)
        self.grab_set()

        self._build_ui()

    def _build_ui(self):
        # Header
        ctk.CTkLabel(self, text="💵 Catat Transaksi Keuangan Harian", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(15, 5))
        ctk.CTkLabel(self, text="Pencatatan Pendapatan Treatment/Jasa & Pengeluaran Operasional Harian", text_color="gray").pack(pady=(0, 10))

        # KPI Summary Box
        kpi_frame = ctk.CTkFrame(self, fg_color="gray15")
        kpi_frame.pack(fill="x", padx=20, pady=5)
        
        summary = load_ringkasan_keuangan_komprehensif()
        
        lbl_inc = ctk.CTkLabel(kpi_frame, text=f"Income: Rp {summary['income']:,.0f}", font=ctk.CTkFont(weight="bold"), text_color="#2eb85c")
        lbl_inc.pack(side="left", expand=True, pady=10)
        
        lbl_exp = ctk.CTkLabel(kpi_frame, text=f"OpEx: Rp {summary['opex']:,.0f}", font=ctk.CTkFont(weight="bold"), text_color="#e55353")
        lbl_exp.pack(side="left", expand=True, pady=10)

        lbl_net = ctk.CTkLabel(kpi_frame, text=f"Net Profit: Rp {summary['net_profit']:,.0f}", font=ctk.CTkFont(weight="bold"), text_color="#3399ff")
        lbl_net.pack(side="left", expand=True, pady=10)

        # Form Input
        form = ctk.CTkFrame(self)
        form.pack(fill="both", expand=True, padx=20, pady=10)

        ctk.CTkLabel(form, text="Tipe Transaksi:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.combo_tipe = ctk.CTkOptionMenu(form, values=["INCOME", "PENGELUARAN"])
        self.combo_tipe.grid(row=0, column=1, padx=10, pady=10, sticky="e")

        ctk.CTkLabel(form, text="Kategori:").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        self.entry_kat = ctk.CTkEntry(form, placeholder_text="Contoh: Jasa Treatment / Listrik / Gaji")
        self.entry_kat.grid(row=1, column=1, padx=10, pady=10, sticky="e")

        ctk.CTkLabel(form, text="Jumlah Rp:").grid(row=2, column=0, padx=10, pady=10, sticky="w")
        self.entry_nominal = ctk.CTkEntry(form, placeholder_text="Contoh: 150000")
        self.entry_nominal.grid(row=2, column=1, padx=10, pady=10, sticky="e")

        ctk.CTkLabel(form, text="Metode Pembayaran:").grid(row=3, column=0, padx=10, pady=10, sticky="w")
        self.combo_metode = ctk.CTkOptionMenu(form, values=["Kas Tunai", "Bank Transfer", "QRIS DANA/ShopeePay"])
        self.combo_metode.grid(row=3, column=1, padx=10, pady=10, sticky="e")

        ctk.CTkLabel(form, text="Keterangan:").grid(row=4, column=0, padx=10, pady=10, sticky="w")
        self.entry_ket = ctk.CTkEntry(form, placeholder_text="Keterangan transaksi...")
        self.entry_ket.grid(row=4, column=1, padx=10, pady=10, sticky="e")

        # Tombol Simpan
        btn_simpan = ctk.CTkButton(self, text="💾 Simpan Transaksi Keuangan", fg_color="#2eb85c", hover_color="#228b44", command=self.simpan_trx)
        btn_simpan.pack(pady=15, fill="x", padx=20)

    def simpan_trx(self):
        try:
            tipe = self.combo_tipe.get()
            kat = self.entry_kat.get().strip() or "Umum"
            nom = float(self.entry_nominal.get().strip())
            met = self.combo_metode.get()
            ket = self.entry_ket.get().strip() or "-"

            sukses, msg = tambah_transaksi_keuangan(tipe, kat, nom, ket, metode=met)
            if sukses:
                messagebox.showinfo("Sukses", msg, parent=self)
                self.destroy()
            else:
                messagebox.showerror("Error", msg, parent=self)
        except ValueError:
            messagebox.showerror("Input Error", "Masukkan angka nominal yang valid!", parent=self)