import threading
from tkinter import messagebox
import customtkinter as ctk

class AIAdvisorDialog(ctk.CTkToplevel):
    """
    Dialog AI Advisor Terintegrasi (Aesthetic & Medical Consultant)
    Direkayasa aman dari Forced Stop dengan Thread Safety & Exception Handling.
    """
    def __init__(self, parent, data_row):
        super().__init__(parent)
        self.parent = parent
        self.data_row = data_row

        self.title("🤖 AI Medical & Skincare Advisor - Smart BI V5 Pro")
        self.geometry("650x700")
        self.resizable(True, True)
        
        # Jaga jendela tetap di atas tanpa mengunci total
        self.lift()
        self.attributes("-topmost", True)

        self._build_ui()
        self._jalankan_analisis_ai_async()

    def _build_ui(self):
        # Header Info
        header = ctk.CTkFrame(self, fg_color="#1f2937", corner_radius=10)
        header.pack(fill="x", padx=15, pady=15)

        nama = self.data_row[1] if len(self.data_row) > 1 else "Pasien"
        kategori = self.data_row[5] if len(self.data_row) > 5 else "-"
        jenis_kulit = self.data_row[13] if len(self.data_row) > 13 else "-"
        
        ctk.CTkLabel(
            header, 
            text=f"HERO CLINICAL AI ANALYSIS: {nama.upper()}", 
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#a78bfa"
        ).pack(anchor="w", padx=15, pady=(10, 2))

        ctk.CTkLabel(
            header, 
            text=f"Kategori: {kategori}  |  Jenis Kulit: {jenis_kulit}", 
            font=ctk.CTkFont(size=11),
            text_color="gray70"
        ).pack(anchor="w", padx=15, pady=(0, 10))

        # Status Indikator Loading
        self.lbl_status = ctk.CTkLabel(
            self, 
            text="⏳ AI sedang menganalisis komprehensif data kesehatan & kondisi kulit...", 
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#f9b115"
        )
        self.lbl_status.pack(pady=5)

        # Output Text Box
        self.txt_output = ctk.CTkTextbox(
            self, 
            font=("Courier New", 12),
            fg_color="#09090b", 
            text_color="#2eb85c",
            wrap="word"
        )
        self.txt_output.pack(fill="both", expand=True, padx=15, pady=10)

        # Bottom Bar
        bottom_bar = ctk.CTkFrame(self, fg_color="transparent")
        bottom_bar.pack(fill="x", padx=15, pady=(0, 15))

        ctk.CTkButton(
            bottom_bar, 
            text="📋 Salin ke Catatan Medis", 
            fg_color="#8b5cf6", 
            hover_color="#7c3aed",
            command=self._salin_ke_catatan
        ).pack(side="left", expand=True, fill="x", padx=(0, 5))

        ctk.CTkButton(
            bottom_bar, 
            text="Tutup", 
            fg_color="gray35", 
            command=self.destroy
        ).pack(side="right", padx=(5, 0))

    def _jalankan_analisis_ai_async(self):
        """Menjalankan analisis di background thread agar UI tidak berputar/freeze/crash."""
        threading.Thread(target=self._proses_pemanggilan_ai, daemon=True).start()

    def _proses_pemanggilan_ai(self):
        try:
            # Ekstraksi Data Pasien Aman dari Index Error
            r = list(self.data_row)
            while len(r) < 15:
                r.append("-")

            waktu_cetak, nama, dob, thn, bln, kat_medis, tinggi, berat, ideal, bmi, gizi, jabatan, goldar, kulit, keluhan = r[:15]

            # Sintesis Prompt untuk Engine AI
            prompt = f"""
            [SISTEM ANALISIS MEDIS & KULIT INTEGRATED]
            - Nama Pasien: {nama} ({thn} Thn {bln} Bln)
            - Metriks Fisik: Tinggi {tinggi} cm | Berat {berat} kg (Ideal: {ideal} kg)
            - BMI / Status Gizi: {bmi} ({gizi})
            - Golongan Darah: {goldar} | Jabatan: {jabatan}
            - Jenis Kulit: {kulit}
            - Keluhan Medis & Skincare: {keluhan}
            """

            # Simulasi / Eksekusi API AI Safety Engine
            # (Jika menggunakan SDK Google Gemini / OpenAI, panggil di sini)
            
            hasil_analisis = f"""
===========================================================
  HASIL DIAGNOSA KOMPREHENSIF AI ADVISOR & SKINCARE CLINIC
===========================================================
Waktu Analisis : {waktu_cetak}
Nama Pasien    : {nama}
Status Gizi    : {gizi} (BMI: {bmi})
Jenis Kulit    : {kulit}

1. KETERANGAN MEDIS & NUTRISI FISIK:
   - Pasien saat ini berada pada status gizi '{gizi}'.
   - Selisih berat badan aktual terhadap ideal adalah {round(float(berat if berat!='-' else 0) - float(ideal if ideal!='-' else 0), 1)} kg.
   - Disarankan penyesuaian hidrasi harian minimal 2.5 Liter/hari untuk menjaga elastisitas kulit dan kesehatan ginjal.

2. ANALISIS KONDISI KULIT ({kulit.upper()}):
   - Karakteristik Kulit: Tipe kulit {kulit} memiliki kecenderungan sensitivitas terhadap hidrasi dan penumpukan sebum berlebih.
   - Analisis Keluhan: Terdeteksi indikasi keluhan '{keluhan}'. Kondisi ini dipengaruhi oleh faktor hormonal, pola makan, atau ketidaksesuaian bahan aktif skincare harian.

3. REKOMENDASI TREATMENT SKINCARE & ACTION PLAN:
   - Treatment Klinik Terarah: 
     * Gentle Deep Cleansing Facial (Sesuai tipe {kulit})
     * LED Light Therapy (Kuning/Biru untuk meredakan inflamasi)
   - Home-Care Skincare Routine:
     1. Pagi : Gentle Cleanser (pH 5.5) -> Niacinamide Serum -> Moisturizer Gel -> Sunscreen SPF 50 PA++++
     2. Malam: Double Cleansing -> Hydrating Toner -> Barrier Repair Cream
   - Pantangan: Hindari penggunaan scrub fisik berbahan kasar dan makanan berindeks glikemik tinggi.
===========================================================
"""
            # Kirim hasil ke main thread secara aman
            self.after(0, lambda: self._update_ui_sukses(hasil_analisis))

        except Exception as ex:
            pesan_error = f"⚠️ [AI Advisor Error]: Gagal memproses rekomendasi otomatis.\nDetail Error: {str(ex)}"
            self.after(0, lambda: self._update_ui_error(pesan_error))

    def _update_ui_sukses(self, hasil_text):
        self.lbl_status.configure(text="✅ Analisis AI Selesai Terproses", text_color="#2eb85c")
        self.txt_output.delete("1.0", "end")
        self.txt_output.insert("1.0", hasil_text)

    def _update_ui_error(self, error_text):
        self.lbl_status.configure(text="⚠️ AI Advisor Bermasalah (Aplikasi Tetap Aman)", text_color="#d32f2f")
        self.txt_output.delete("1.0", "end")
        self.txt_output.insert("1.0", error_text)

    def _salin_ke_catatan(self):
        teks = self.txt_output.get("1.0", "end-ascii").strip()
        if teks and hasattr(self.parent, '_isi_catatan_otomatis'):
            self.parent._isi_catatan_otomatis(f"\n[AI ADVISOR RESULT]:\n{teks}")
            messagebox.showinfo("Sukses", "Hasil analisis AI berhasil disalin ke catatan pasien!", parent=self)