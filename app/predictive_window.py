import customtkinter as ctk
from tkinter import messagebox
from app.predictive_ml import HealthPredictor

class PredictiveWindow(ctk.CTkToplevel):
    def __init__(self, parent, csv_file_path, data_pasien_aktif=None):
        super().__init__(parent)
        self.title("🔮 Predictive Risk ML Analytics - Smart BI V5 Pro")
        self.geometry("680x600")
        self.lift()
        self.attributes("-topmost", True)
        self.grab_set()

        self.predictor = HealthPredictor(csv_file_path)
        self.data_pasien_aktif = data_pasien_aktif
        self._build_ui()

    def _build_ui(self):
        # Auto-Fill Data Pasien Aktif (Poin 5)
        nama_p = self.data_pasien_aktif[1] if self.data_pasien_aktif else "Pasien Umum"
        usia_p = self.data_pasien_aktif[3] if self.data_pasien_aktif else "28"

        ctk.CTkLabel(self, text="🔮 Predictive Analytics ML", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=(15, 2))
        ctk.CTkLabel(self, text=f"Target Pasien: {nama_p.upper()}", text_color="#a78bfa", font=ctk.CTkFont(weight="bold")).pack(pady=(0, 15))

        # Form Input Skin & Health
        form_frame = ctk.CTkFrame(self)
        form_frame.pack(padx=20, pady=5, fill="x")

        self.inputs = {}
        fields = [
            ("Usia Pasien (Tahun):", str(usia_p)),
            ("Skor Hidrasi Kulit (0-100%):", "65"),
            ("Indeks Akne / Pori (0-100):", "35"),
            ("Indeks UV / Flek / Pigmen (0-100):", "25")
        ]

        for i, (label_text, default_val) in enumerate(fields):
            lbl = ctk.CTkLabel(form_frame, text=label_text, font=ctk.CTkFont(weight="bold"))
            lbl.grid(row=i, column=0, padx=15, pady=8, sticky="w")
            
            entry = ctk.CTkEntry(form_frame, width=160)
            entry.insert(0, default_val)
            entry.grid(row=i, column=1, padx=15, pady=8, sticky="e")
            self.inputs[label_text] = entry

        btn_predict = ctk.CTkButton(
            self, 
            text="⚡ Jalankan Predictive Risk ML", 
            fg_color="#8b5cf6", 
            hover_color="#7c3aed", 
            font=ctk.CTkFont(weight="bold"),
            command=self.run_prediction
        )
        btn_predict.pack(pady=15, fill="x", padx=20)

        self.result_frame = ctk.CTkFrame(self, fg_color="#1E1E1E")
        self.result_frame.pack(padx=20, pady=10, fill="both", expand=True)

        self.lbl_result = ctk.CTkLabel(self.result_frame, text="Klik tombol di atas untuk melihat prediksi ML", font=ctk.CTkFont(size=13))
        self.lbl_result.pack(expand=True, pady=20)

    def run_prediction(self):
        try:
            usia = float(self.inputs["Usia Pasien (Tahun):"].get())
            hidrasi = float(self.inputs["Skor Hidrasi Kulit (0-100%):"].get())
            akne = float(self.inputs["Indeks Akne / Pori (0-100):"].get())
            uv = float(self.inputs["Indeks UV / Flek / Pigmen (0-100):"].get())

            pred, proba = self.predictor.train_aesthetic_skin_model(usia, hidrasi, akne, uv)
            prob_text = "\n".join([f"  • {k}: {v}%" for k, v in proba.items()])

            res_str = (
                f"✨ HASIL PREDIKSI MODEL ML (PASIEN ACTIVE):\n\n"
                f"🏷️ Risk Category: {pred.upper()}\n\n"
                f"📊 Probabilitas Klasifikasi:\n{prob_text}"
            )
            self.lbl_result.configure(text=res_str, text_color="#2eb85c", font=ctk.CTkFont(size=13, weight="bold"))
        except ValueError:
            messagebox.showerror("Error Input", "Masukkan angka valid!", parent=self)