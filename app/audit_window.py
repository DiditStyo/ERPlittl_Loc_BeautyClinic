import customtkinter as ctk
from tkinter import messagebox, filedialog
from pathlib import Path
from app.logger import baca_seluruh_log

class AuditLogDialog(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("📜 System Audit Trail & Security Logs - BI Enterprise")
        self.geometry("700x550")
        self.resizable(False, False)

        self.lift()
        self.attributes("-topmost", True)
        self.grab_set()

        self._build_ui()

    def _build_ui(self):
        ctk.CTkLabel(
            self, 
            text="📜 AUDIT TRAIL & REKAM JEJAK SISTEM", 
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=(15, 5))

        f_top = ctk.CTkFrame(self, fg_color="transparent")
        f_top.pack(fill="x", padx=20, pady=5)

        self.entry_filter = ctk.CTkEntry(f_top, placeholder_text="Filter log (Ketik username / jenis aksi)...")
        self.entry_filter.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.entry_filter.bind("<KeyRelease>", self.filter_log_realtime)

        btn_export = ctk.CTkButton(
            f_top, 
            text="💾 Ekspor Log (.txt)", 
            fg_color="#2eb85c", 
            hover_color="#228b44",
            width=130,
            command=self.ekspor_log_file
        )
        btn_export.pack(side="right")

        self.txt_log = ctk.CTkTextbox(
            self, 
            font=("Courier New", 11), 
            fg_color="#050505", 
            text_color="#2ed85c"
        )
        self.txt_log.pack(fill="both", expand=True, padx=20, pady=(10, 20))

        self.muat_data_log()

    def muat_data_log(self):
        self.semua_log = baca_seluruh_log()
        self.tampilkan_log(self.semua_log)

    def tampilkan_log(self, list_log):
        self.txt_log.configure(state="normal")
        self.txt_log.delete("1.0", "end")
        
        if not list_log:
            self.txt_log.insert("1.0", "📭 Belum ada riwayat aktivitas log tercatat.")
        else:
            teks_gabungan = "\n".join(reversed(list_log))
            self.txt_log.insert("1.0", teks_gabungan)
            
        self.txt_log.configure(state="disabled")

    def filter_log_realtime(self, event):
        txt = self.entry_filter.get().strip().lower()
        if not txt:
            self.tampilkan_log(self.semua_log)
        else:
            log_terfilter = [line for line in self.semua_log if txt in line.lower()]
            self.tampilkan_log(log_terfilter)

    def ekspor_log_file(self):
        if not self.semua_log:
            messagebox.showwarning("Log Kosong", "Tidak ada data log untuk diekspor.")
            return

        path_simpan = filedialog.asksaveasfilename(
            title="Simpan Audit Log",
            defaultextension=".txt",
            filetypes=[("Text File", "*.txt")]
        )
        if path_simpan:
            try:
                with open(path_simpan, "w", encoding="utf-8") as f:
                    f.write("\n".join(self.semua_log))
                messagebox.showinfo("Sukses", f"Audit Log berhasil diekspor ke:\n{Path(path_simpan).name}")
            except Exception as e:
                messagebox.showerror("Error", f"Gagal mengekspor log: {e}")