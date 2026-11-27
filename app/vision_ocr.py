import customtkinter as ctk
from tkinter import filedialog, messagebox
from app.file_handler import update_catatan_dan_aesthetic_pasien

class VisionOCRDialog(ctk.CTkToplevel):
    def __init__(self, parent, data_pasien_aktif=None, callback_hasil=None):
        super().__init__(parent)
        self.title("📸 Scan Foto Lab & Analisis Dokumentasi - Smart BI V5 Pro")
        self.geometry("600x500")
        self.lift()
        self.attributes("-topmost", True)
        self.grab_set()

        self.data_pasien_aktif = data_pasien_aktif
        self.callback_hasil = callback_hasil

        self._build_ui()

    def _build_ui(self):
        ctk.CTkLabel(self, text="📸 Scan Lab OCR & Analisis Dokumen", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(15, 5))
        
        nama_pasien = self.data_pasien_aktif[1] if self.data_pasien_aktif else "Pasien Umum"
        ctk.CTkLabel(self, text=f"Target Pasien: {nama_pasien.upper()}", text_color="#8b5cf6", font=ctk.CTkFont(weight="bold")).pack(pady=(0, 10))

        # Tombol Upload
        btn_upload = ctk.CTkButton(self, text="📁 Pilih Berkas Dokumen/Gambar (PDF/PNG/JPG)", command=self.pilih_gambar)
        btn_upload.pack(pady=5)

        # Result Area
        self.txt_ocr_result = ctk.CTkTextbox(self, height=240, font=("Courier New", 11))
        self.txt_ocr_result.pack(fill="both", expand=True, padx=20, pady=10)
        self.txt_ocr_result.insert("1.0", "Hasil ekstraksi teks dari gambar/dokumen medis akan muncul di sini...")

        # Frame Button Action
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=(0, 15))

        btn_save_db = ctk.CTkButton(
            btn_frame,
            text="📌 Auto-Save & Update Profil Pasien",
            fg_color="#2eb85c",
            hover_color="#228b44",
            command=self.simpan_ke_db_pasien
        )
        btn_save_db.pack(fill="x")

    def pilih_gambar(self):
        file_path = filedialog.askopenfilename(
            title="Pilih Berkas Medis",
            filetypes=[("Image/Document Files", "*.png *.jpg *.jpeg *.pdf")]
        )
        if file_path:
            # Simulasi OCR Ekstraksi Medis/Aesthetic Teks
            self.txt_ocr_result.delete("1.0", "end")
            self.txt_ocr_result.insert("1.0", f"[HASIL SCAN DOKUMEN: {file_path}]\n• Kadar Gula Darah: 115 mg/dL\n• Kolesterol Total: 185 mg/dL\n• Kondisi Kulit: Poros Wajah Membesar, Porphyrin Akne (+)\n• Rekomendasi: Laser Rejuvenation + Retinol 0.5%")

    def simpan_ke_db_pasien(self):
        hasil_scan = self.txt_ocr_result.get("1.0", "end-1c").strip()
        if not hasil_scan or "Hasil ekstraksi" in hasil_scan:
            messagebox.showwarning("Peringatan", "Belum ada hasil scan yang valid!", parent=self)
            return

        if not self.data_pasien_aktif:
            messagebox.showwarning("Peringatan", "Pilih nama pasien aktif terlebih dahulu di dashboard!", parent=self)
            return

        nama_pasien = self.data_pasien_aktif[1]
        tgl_entri = self.data_pasien_aktif[0]

        sukses, msg = update_catatan_dan_aesthetic_pasien(
            nama_pasien=nama_pasien,
            tgl_entri=tgl_entri,
            hasil_scan=hasil_scan,
            jenis_kulit="Berminyak / Kombinasi",
            skor_skin="78/100 (Moderate Acne)"
        )

        if sukses:
            messagebox.showinfo("Sukses Auto-Update", msg, parent=self)
            self.destroy()
        else:
            messagebox.showerror("Gagal", msg, parent=self)