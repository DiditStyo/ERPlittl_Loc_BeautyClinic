import customtkinter as ctk
from tkinter import messagebox
from app.file_handler import ambil_daftar_nama_A_Z, update_catatan_dan_aesthetic_pasien

class VoiceConsultationDialog(ctk.CTkToplevel):
    def __init__(self, parent, data_pasien_aktif=None, callback_hasil=None):
        super().__init__(parent)
        self.title("🎙️ Voice Note Medis - Smart BI V5 Pro")
        self.geometry("550x500")
        self.lift()
        self.attributes("-topmost", True)
        self.grab_set()

        self.data_pasien_aktif = data_pasien_aktif
        self.callback_hasil = callback_hasil
        self.daftar_pasien = ambil_daftar_nama_A_Z() or ["Pasien Umum"]

        self._build_ui()

    def _build_ui(self):
        ctk.CTkLabel(self, text="🎙️ Voice Note & Transkrip Medis", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(15, 5))

        # Dynamic Patient Selector (Poin 4: Tidak Ter-lock)
        frame_select = ctk.CTkFrame(self, fg_color="transparent")
        frame_select.pack(pady=5)
        
        ctk.CTkLabel(frame_select, text="Pilih Target Pasien: ", font=ctk.CTkFont(weight="bold")).pack(side="left")
        
        default_nama = self.data_pasien_aktif[1] if self.data_pasien_aktif else self.daftar_pasien[0]
        self.combo_pasien = ctk.CTkOptionMenu(frame_select, values=self.daftar_pasien)
        if default_nama in self.daftar_pasien:
            self.combo_pasien.set(default_nama)
        self.combo_pasien.pack(side="left")

        # Text Box Transkrip
        self.txt_transkrip = ctk.CTkTextbox(self, height=200, font=("Courier New", 11))
        self.txt_transkrip.pack(fill="both", expand=True, padx=20, pady=10)
        self.txt_transkrip.insert("1.0", "Ketik atau tempelkan transkrip keluhan suara pasien di sini...")

        # Frame Button Action
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=(0, 15))

        btn_save_db = ctk.CTkButton(
            btn_frame,
            text="💾 Auto-Save ke Database Pasien",
            fg_color="#2eb85c",
            hover_color="#228b44",
            command=self.simpan_langsung_ke_db
        )
        btn_save_db.pack(fill="x")

    def simpan_langsung_ke_db(self):
        teks = self.txt_transkrip.get("1.0", "end-1c").strip()
        nama_pasien = self.combo_pasien.get()

        if not teks or "Ketik atau tempelkan" in teks:
            messagebox.showwarning("Peringatan", "Teks transkrip masih kosong!", parent=self)
            return

        sukses, msg = update_catatan_dan_aesthetic_pasien(
            nama_pasien=nama_pasien,
            tgl_entri="",
            keluhan_suara=teks
        )

        if sukses:
            messagebox.showinfo("Sukses Auto-Save", f"Keluhan untuk pasien '{nama_pasien}' berhasil disimpan!", parent=self)
            self.destroy()
        else:
            messagebox.showerror("Gagal", msg, parent=self)