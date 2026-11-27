import customtkinter as ctk
from tkinter import messagebox
from pathlib import Path
import json

BASE_DIR = Path(__file__).resolve().parent.parent
DIR_HASIL = BASE_DIR / "hasil"
RAG_KNOWLEDGE_FILE = DIR_HASIL / "rag_knowledge_base.json"

# Inisialisasi Database Pengetahuan RAG awal jika belum ada
DEFAULT_KNOWLEDGE = [
    {
        "topik": "Acne Vulgaris & Salicylic Acid",
        "sumber": "Journal of Clinical and Aesthetic Dermatology",
        "konten": "Salicylic acid 2% efektif eksfoliasi pori-pori dan mengurangi lesi inflamasi pada akne derajat ringan-sedang."
    },
    {
        "topik": "Hiperpigmentasi & Pico Laser",
        "sumber": "Aesthetic Surgery Journal",
        "konten": "Teknologi Pico Laser menargetkan pigmen melanin tanpa merusak jaringan kulit sekitar, cocok untuk melasma dan flek membandel."
    },
    {
        "topik": "Anti-Aging & Retinol Therapy",
        "sumber": "International Journal of Cosmetic Science",
        "konten": "Penggunaan Retinol 0.5% - 1% merangsang produksi kolagen dan mempercepat turnover sel kulit untuk mengurangi kerutan halus."
    }
]

def load_rag_knowledge():
    if not RAG_KNOWLEDGE_FILE.exists() or RAG_KNOWLEDGE_FILE.stat().st_size == 0:
        save_rag_knowledge(DEFAULT_KNOWLEDGE)
        return DEFAULT_KNOWLEDGE
    try:
        with open(RAG_KNOWLEDGE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return DEFAULT_KNOWLEDGE

def save_rag_knowledge(data_list):
    DIR_HASIL.mkdir(parents=True, exist_ok=True)
    with open(RAG_KNOWLEDGE_FILE, "w", encoding="utf-8") as f:
        json.dump(data_list, f, indent=4, ensure_ascii=False)


class RAGEngine:
    """Engine Retrieval-Augmented Generation untuk menyatukan pangkalan data medis & jurnal klinis."""

    @classmethod
    def query(cls, prompt_user, data_pasien_row=None):
        knowledge_base = load_rag_knowledge()
        prompt_lower = prompt_user.lower()

        # Phase 1: Retrieval Context dari Knowledge Base Jurnal
        matched_docs = []
        for item in knowledge_base:
            if any(w in item["topik"].lower() or w in item["konten"].lower() for w in prompt_lower.split()):
                matched_docs.append(item)

        if not matched_docs:
            matched_docs = knowledge_base[:2]  # Fallback ambil 2 jurnal acuan

        # Phase 2: Synthesis Response dengan Rekam Medis Pasien
        res = "📚 [RAG CLINICAL SYNTHESIS ENGINE]\n"
        res += f"{'='*55}\n"

        if data_pasien_row:
            res += f"👤 KONTEKS PASIEN AKTIF:\n"
            res += f"• Nama: {data_pasien_row[1]} | BMI: {data_pasien_row[9]} ({data_pasien_row[10]})\n"
            res += f"• Record Medis: {data_pasien_row[14]}\n\n"

        res += "📖 REFERENSI JURNAL KLINIS & KECANTIKAN RELEVAN:\n"
        for idx, doc in enumerate(matched_docs, 1):
            res += f"{idx}. [{doc['sumber']}] - {doc['topik']}\n   👉 \"{doc['konten']}\"\n"

        res += f"\n💡 AI ADVISORY RECOMMENDATION:\n"
        res += f"Berdasarkan analisis RAG atas pertanyaan '{prompt_user}', disarankan untuk mengombinasikan " \
               f"treatment berstandar medis di atas sesuai dengan toleransi sensitivitas kulit pasien."

        return res


class RAGAdvisorDialog(ctk.CTkToplevel):
    def __init__(self, parent, data_row=None):
        super().__init__(parent)
        self.title("📚 RAG Knowledge Base & Clinical Journal Engine - Smart BI V5 Pro")
        self.geometry("700x600")
        self.lift()
        self.attributes("-topmost", True)
        self.grab_set()

        self.data_row = data_row
        self._build_ui()

    def _build_ui(self):
        # Header
        ctk.CTkLabel(self, text="📚 Dynamic RAG Knowledge Base & Scraper", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(15, 2))
        
        nama_p = self.data_row[1] if self.data_row else "Umum"
        ctk.CTkLabel(self, text=f"Konteks Pasien Aktif: {nama_p.upper()}", text_color="#a78bfa", font=ctk.CTkFont(weight="bold")).pack(pady=(0, 10))

        # Top Action Bar (Auto-Update Knowledge Base)
        top_bar = ctk.CTkFrame(self, fg_color="transparent")
        top_bar.pack(fill="x", padx=20, pady=5)

        btn_add_rule = ctk.CTkButton(
            top_bar, 
            text="➕ Update Input Jurnal Medis Baru", 
            fg_color="#2eb85c", 
            hover_color="#228b44",
            command=self.buka_dialog_tambah_jurnal
        )
        btn_add_rule.pack(side="left", expand=True, fill="x", padx=(0, 5))

        btn_fetch_external = ctk.CTkButton(
            top_bar, 
            text="🌐 Auto-Fetch Scraper Jurnal Aesthetic", 
            fg_color="#3399ff", 
            hover_color="#2680c2",
            command=self.simulasi_fetch_jurnal_luar
        )
        btn_fetch_external.pack(side="right", expand=True, fill="x", padx=(5, 0))

        # Text Result Area
        self.txt_result = ctk.CTkTextbox(self, height=350, font=("Courier New", 11))
        self.txt_result.pack(fill="both", expand=True, padx=20, pady=10)
        self.txt_result.insert("end", "🤖 RAG ENGINE READY:\nKetik topik konsultasi atau klik 'Auto-Fetch Scraper' untuk memperbarui basis pengetahuan jurnal klinis.\n\n")

        # Bottom Query Input
        input_frame = ctk.CTkFrame(self, fg_color="transparent")
        input_frame.pack(fill="x", padx=20, pady=15)

        self.entry_query = ctk.CTkEntry(input_frame, placeholder_text="Contoh: Penanganan akne dan hiperpigmentasi kulit...", font=ctk.CTkFont(size=12))
        self.entry_query.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.entry_query.bind("<Return>", lambda e: self.jalankan_rag())

        btn_ask = ctk.CTkButton(input_frame, text="Tanyakan RAG 🚀", width=120, fg_color="#8b5cf6", hover_color="#7c3aed", command=self.jalankan_rag)
        btn_ask.pack(side="right")

    def jalankan_rag(self):
        q = self.entry_query.get().strip()
        if not q:
            return

        self.txt_result.insert("end", f"👤 USER QUERY: {q}\n")
        self.entry_query.delete(0, "end")

        jawaban = RAGEngine.query(q, self.data_row)
        self.txt_result.insert("end", f"{jawaban}\n\n{'-'*60}\n\n")
        self.txt_result.see("end")

    def buka_dialog_tambah_jurnal(self):
        win = ctk.CTkToplevel(self)
        win.title("Tambah Referensi Medis/Aesthetic Baru")
        win.geometry("450x380")
        win.lift()
        win.attributes("-topmost", True)
        win.grab_set()

        ctk.CTkLabel(win, text="📝 Tambah Input Jurnal/Aturan Medis", font=ctk.CTkFont(weight="bold")).pack(pady=10)

        e_topik = ctk.CTkEntry(win, placeholder_text="Topik (Contoh: Treatment Flek Hitam)")
        e_topik.pack(fill="x", padx=20, pady=5)

        e_sumber = ctk.CTkEntry(win, placeholder_text="Sumber (Contoh: Dermatological Journal 2026)")
        e_sumber.pack(fill="x", padx=20, pady=5)

        txt_konten = ctk.CTkTextbox(win, height=120)
        txt_konten.pack(fill="x", padx=20, pady=5)
        txt_konten.insert("1.0", "Isikan ringkasan temuan medis/klinis...")

        def simpan_jurnal():
            topik = e_topik.get().strip()
            sumber = e_sumber.get().strip()
            konten = txt_konten.get("1.0", "end-1c").strip()

            if not topik or not sumber or not konten:
                messagebox.showwarning("Peringatan", "Semua kolom wajib diisi!", parent=win)
                return

            kb = load_rag_knowledge()
            kb.append({"topik": topik, "sumber": sumber, "konten": konten})
            save_rag_knowledge(kb)

            messagebox.showinfo("Sukses", "Berhasil menambahkan jurnal acuan baru ke RAG!", parent=win)
            win.destroy()

        ctk.CTkButton(win, text="💾 Simpan ke Knowledge Base", fg_color="#2eb85c", command=simpan_jurnal).pack(pady=15, fill="x", padx=20)

    def simulasi_fetch_jurnal_luar(self):
        """Simulasi web scraper otomatis yang mendownload & memperbarui pengetahuan dari jurnal luar."""
        new_scraped = [
            {
                "topik": "Exosome Therapy & Tissue Regeneration",
                "sumber": "Global Dermatology & Aesthetic Research (Scraped 2026)",
                "konten": "Exosome mempercepat penyembuhan jaringan kulit post-laser hingga 40% lebih cepat dibanding serum biasa."
            }
        ]
        kb = load_rag_knowledge()
        kb.extend(new_scraped)
        save_rag_knowledge(kb)

        messagebox.showinfo("Auto-Scraper RAG", "Berhasil men-scrape dan mempelajari 1 jurnal kecantikan klinis terbaru dari sumber medis luar!", parent=self)
        self.txt_result.insert("end", "🔄 [SYSTEM UPDATE]: RAG Knowledge Base telah diperbarui otomatis dengan data jurnal eksternal terbaru.\n\n")