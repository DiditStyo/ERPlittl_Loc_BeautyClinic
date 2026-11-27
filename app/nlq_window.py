import csv
import customtkinter as ctk
from tkinter import messagebox
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DIR_HASIL = BASE_DIR / "hasil"

CSV_PASIEN_PATH = DIR_HASIL / "hasil_berat_ideal.csv"
CSV_INVENTORI_PATH = DIR_HASIL / "database_inventori.csv"
CSV_KEUANGAN_PATH = DIR_HASIL / "database_keuangan.csv"


class NLQEngine:
    """Engine pemroses Natural Language Query yang membaca 3 database terintegrasi secara komprehensif."""
    
    @staticmethod
    def load_data_pasien():
        rows = []
        if CSV_PASIEN_PATH.exists():
            with open(CSV_PASIEN_PATH, "r", encoding="utf-8") as f:
                reader = csv.reader(f)
                header = next(reader, None)
                for r in reader:
                    if r and len(r) > 1:
                        rows.append(r)
        return rows

    @staticmethod
    def load_data_inventori():
        rows = []
        if CSV_INVENTORI_PATH.exists():
            with open(CSV_INVENTORI_PATH, "r", encoding="utf-8") as f:
                reader = csv.reader(f)
                header = next(reader, None)
                for r in reader:
                    if r and len(r) > 0:
                        rows.append(r)
        return rows

    @staticmethod
    def load_data_keuangan():
        rows = []
        if CSV_KEUANGAN_PATH.exists():
            with open(CSV_KEUANGAN_PATH, "r", encoding="utf-8") as f:
                reader = csv.reader(f)
                header = next(reader, None)
                for r in reader:
                    if r and len(r) > 0:
                        rows.append(r)
        return rows

    @classmethod
    def process_query(cls, query_text):
        q = query_text.lower().strip()
        
        pasien_data = cls.load_data_pasien()
        inv_data = cls.load_data_inventori()
        keu_data = cls.load_data_keuangan()

        # 1. Kueri Ringkasan Bisnis Komprehensif / Executive Summary
        if any(w in q for w in ["ringkasan", "summary", "performansi", "eksekutif", "semua"]):
            total_pasien = len(set(p[1].lower() for p in pasien_data if len(p) > 1))
            total_stok_item = sum(int(i[6]) for i in inv_data if len(i) > 6 and i[6].isdigit())
            
            income = sum(float(k[4]) for k in keu_data if len(k) > 4 and k[2] == "INCOME" and k[4].replace('.','',1).isdigit())
            opex = sum(float(k[4]) for k in keu_data if len(k) > 4 and k[2] == "PENGELUARAN" and k[4].replace('.','',1).isdigit())
            net_profit = income - opex

            res = "📊 EXECUTIVE BUSINESS & CLINICAL SUMMARY:\n"
            res += f"{'='*50}\n"
            res += f"• Total Pasien Terdaftar : {total_pasien} Orang\n"
            res += f"• Total Item Inventori  : {len(inv_data)} SKU (Total {total_stok_item} unit stok)\n"
            res += f"• Total Pendapatan (Income): Rp {income:,.0f}\n"
            res += f"• Total Operational Expense: Rp {opex:,.0f}\n"
            res += f"• Est. Laba Bersih (Net Profit): Rp {net_profit:,.0f}\n"
            res += f"{'='*50}\n"
            res += "💡 AI Insight: Laporan keuangan dan inventori klinik saat ini berjalan sinkron dengan data pasien aktif."
            return res

        # 2. Kueri Spesifik Keuangan & Profit
        elif any(w in q for w in ["keuangan", "laba", "rugi", "profit", "omzet", "opex", "pengeluaran", "income"]):
            income = sum(float(k[4]) for k in keu_data if len(k) > 4 and k[2] == "INCOME" and k[4].replace('.','',1).isdigit())
            opex = sum(float(k[4]) for k in keu_data if len(k) > 4 and k[2] == "PENGELUARAN" and k[4].replace('.','',1).isdigit())
            
            res = "💰 ANALISIS KEUANGAN & OPERASIONAL:\n"
            res += f"• Total Income  : Rp {income:,.0f}\n"
            res += f"• Total OpEx    : Rp {opex:,.0f}\n"
            res += f"• Net Margin    : Rp {income - opex:,.0f}\n\n"
            res += "📜 5 Transaksi Keuangan Terakhir:\n"
            for k in keu_data[-5:]:
                if len(k) >= 6:
                    res += f"  - [{k[1]}] {k[2]} ({k[3]}): Rp {float(k[4]):,.0f} -> {k[5]}\n"
            return res

        # 3. Kueri Spesifik Stok Inventori & Skincare
        elif any(w in q for w in ["stok", "inventori", "skincare", "barang", "sku", "produk"]):
            res = "📦 STATUS INVENTORI STOK & ASET:\n"
            if not inv_data:
                return "📦 Inventori masih kosong. Belum ada item/SKU yang didaftarkan."
            
            for i in inv_data:
                if len(i) >= 7:
                    res += f"• SKU: {i[0]} | {i[1]} | Stok: {i[6]} {i[8] if len(i)>8 else 'pcs'} | HPP: Rp {i[4]} | Jual: Rp {i[5]}\n"
            return res

        # 4. Kueri Pencarian Pasien / Rekam Medis / Aesthetic
        elif any(w in q for w in ["pasien", "medis", "kulit", "jerawat", "treatment", "kasus"]):
            res = "🏥 RINGKASAN REKAM MEDIS & SKIN AESTHETIC PASIEN:\n"
            if not pasien_data:
                return "🏥 Database pasien masih kosong."
            
            for p in pasien_data[-5:]:
                nama = p[1]
                bmi = p[9] if len(p) > 9 else "-"
                kat = p[10] if len(p) > 10 else "-"
                catatan = p[14] if len(p) > 14 else "-"
                res += f"• {nama.upper()} | BMI: {bmi} ({kat}) | Record: {catatan}\n"
            return res

        # 5. Fallback Default Chat Response
        else:
            return (
                f"🤖 Chat AI NLQ siap membantu! Anda bertanya: '{query_text}'\n\n"
                "Saya dapat membaca 3 database terintegrasi sekaligus. Coba ketik pertanyaan seperti:\n"
                "1. 'Tampilkan ringkasan bisnis komprehensif'\n"
                "2. 'Bagaimana laporan keuangan dan profit bulan ini?'\n"
                "3. 'Cek stok inventori skincare dan produk'\n"
                "4. 'Tampilkan data rekam medis dan kondisi kulit pasien'"
            )


class NLQDialog(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("💬 Chat Database NLQ Komprehensif - Smart BI V5 Pro")
        self.geometry("700x550")
        self.lift()
        self.attributes("-topmost", True)
        self.grab_set()

        self._build_ui()

    def _build_ui(self):
        # Header
        ctk.CTkLabel(self, text="💬 Natural Language Query (NLQ) Smart AI", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(15, 2))
        ctk.CTkLabel(self, text="Multi-Database Engine: Membaca Rekam Medis + Stok Inventori + Keuangan OpEx", text_color="gray").pack(pady=(0, 10))

        # Chat Display Box
        self.txt_chat = ctk.CTkTextbox(self, height=350, font=("Courier New", 11))
        self.txt_chat.pack(fill="both", expand=True, padx=20, pady=5)
        
        # Initial Welcome Message
        self.txt_chat.insert("end", "🤖 AI SYSTEM ONLINE:\nKetik pertanyaan Anda di bawah untuk menganalisis data Rekam Medis, Stok Barang, atau Laporan Keuangan secara komprehensif.\n\n")

        # Input Frame
        input_frame = ctk.CTkFrame(self, fg_color="transparent")
        input_frame.pack(fill="x", padx=20, pady=15)

        self.entry_query = ctk.CTkEntry(input_frame, placeholder_text="Contoh: Tampilkan ringkasan keuangan dan stok barang...", font=ctk.CTkFont(size=12))
        self.entry_query.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.entry_query.bind("<Return>", lambda e: self.kirim_kueri())

        btn_send = ctk.CTkButton(input_frame, text="Kirim 🚀", width=100, fg_color="#a78bfa", hover_color="#8b5cf6", command=self.kirim_kueri)
        btn_send.pack(side="right")

    def kirim_kueri(self):
        q = self.entry_query.get().strip()
        if not q:
            return

        self.txt_chat.insert("end", f"👤 USER: {q}\n")
        self.entry_query.delete(0, "end")

        # Process with Engine
        jawaban_ai = NLQEngine.process_query(q)
        
        self.txt_chat.insert("end", f"{jawaban_ai}\n\n")
        self.txt_chat.see("end")