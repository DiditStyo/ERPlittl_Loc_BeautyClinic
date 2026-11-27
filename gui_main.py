import csv
import hashlib
import json
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# ==========================================
# INTEGRASI SISTEM MODUL APLIKASI & AI SUITE
# ==========================================
from app.ai_window import AIAdvisorDialog
from app.analytics_window import AnalyticsDialog
from app.audit_window import AuditLogDialog
from app.auth_handler import AuthManager
from app.calculator import hitung_berat_ideal
from app.comparison_window import ComparisonMatrixDialog
from app.file_handler import (
    ambil_daftar_inventori_lengkap,
    ambil_daftar_nama_A_Z,
    ambil_list_tanggal_entri_nama,
    ambil_riwayat_keuangan_lengkap,
    cek_apakah_data_sudah_ada,
    edit_baris_database_csv,
    eksport_dokumen_multi_format,
    hapus_seluruh_data_nama_dari_csv,
    load_ringkasan_keuangan_komprehensif,
    proses_bulk_import_csv,
    simpan_ke_csv,
    simpan_ke_txt,
    tambah_barang_inventori,
    tambah_transaksi_keuangan,
)
from app.logger import LOG_FILE_PATH, catat_log, baca_seluruh_log
from app.login_window import LoginDialog
from app.nlq_window import NLQDialog
from app.person import Person
from app.predictive_window import PredictiveWindow
from app.rag_window import RAGAdvisorDialog
from app.target_tracker_window import SimulasiTargetDialog
from app.user_manager_window import UserManagerDialog
from app.vision_ocr import VisionOCRDialog
from app.voice_consultation import VoiceConsultationDialog

BASE_DIR = Path(__file__).resolve().parent
HASIL_DIR = BASE_DIR / "hasil"
HASIL_DIR.mkdir(parents=True, exist_ok=True)

# DATABASE UTAMA REKAM MEDIS PASIEN (TERPUSAT KE hasil_tes_kesehatan.csv)
CSV_FILE_PATH = HASIL_DIR / "hasil_tes_kesehatan.csv"
CSV_KEUANGAN_PATH = HASIL_DIR / "database_keuangan.csv"
CSV_INVENTORI_PATH = HASIL_DIR / "database_inventori.csv"


class AppBBIdeal(ctk.CTk):

    def __init__(self):
        super().__init__()

        # Inisialisasi Auth Manager
        self.auth = AuthManager()

        self.title("Smart BI Enterprise Platform V5 Pro - Master Control Panel")
        self.geometry("1280x800")
        self.minsize(1050, 650)

        # GRID LAYOUT UTAMA (Sidebar 220px, Workspace sisa layar)
        self.grid_columnconfigure(0, weight=0, minsize=220)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.nama_aktif_detail = None
        self.trx_aktif_detail = None
        self.inv_aktif_detail = None
        self.laporan_aktif_teks = ""
        self.data_terakhir_aktif = None
        self.tombol_nama_widgets = {}
        self.tombol_trx_widgets = {}
        self.tombol_inv_widgets = {}
        self.group_checkbox_vars = {}
        self.group_checkbox_widgets = {}
        self.ai_menu_collapsed = False
        self.panel_kiri_widgets = []
        self.current_filtered_rows = []
        self.sub_dashboard_mode = "PASIEN"

        # Filter Keuangan Bulanan / Tahunan
        self.filter_tahun_keuangan = str(datetime.now().year)
        self.filter_bulan_keuangan = "Semua Bulan"

        self.protocol("WM_DELETE_WINDOW", self.keluar_aplikasi_total)

        self.withdraw()
        self.buka_dialog_login()

    def buka_dialog_login(self):
        if self.auth.is_first_run():
            self.buka_dialog_first_setup()
        else:
            dialog = LoginDialog(
                parent=self,
                auth_manager=self.auth,
                on_login_success=self.setelah_login_sukses,
            )
            dialog.lift()
            dialog.attributes("-topmost", True)
            dialog.protocol("WM_DELETE_WINDOW", self.keluar_aplikasi_total)

    def buka_dialog_first_setup(self):
        win_setup = ctk.CTkToplevel(self)
        win_setup.title("First-Time Setup - Master Admin")
        win_setup.geometry("400x320")
        win_setup.lift()
        win_setup.attributes("-topmost", True)
        win_setup.grab_set()
        win_setup.protocol("WM_DELETE_WINDOW", self.keluar_aplikasi_total)

        ctk.CTkLabel(
            win_setup,
            text="🚀 INISIALISASI SISTEM BARU",
            font=ctk.CTkFont(size=14, weight="bold"),
        ).pack(pady=(20, 5))

        ctk.CTkLabel(
            win_setup,
            text=(
                "Belum ada akun terdaftar di sistem.\nSilakan buat akun Master"
                " Admin pertama Anda:"
            ),
            font=ctk.CTkFont(size=11),
            text_color="gray70",
        ).pack(pady=(0, 15))

        e_user = ctk.CTkEntry(win_setup, placeholder_text="Username Admin")
        e_user.pack(fill="x", padx=30, pady=5)

        e_pass = ctk.CTkEntry(
            win_setup, placeholder_text="Password Admin", show="*"
        )
        e_pass.pack(fill="x", padx=30, pady=5)

        def proses_create_admin():
            u = e_user.get().strip()
            p = e_pass.get().strip()

            sukses, pesan = self.auth.create_master_admin(u, p)
            if sukses:
                messagebox.showinfo("Sukses", pesan, parent=win_setup)
                win_setup.destroy()
                self.setelah_login_sukses()
            else:
                messagebox.showerror("Error", pesan, parent=win_setup)

        ctk.CTkButton(
            win_setup,
            text="⚙️ BUAT AKUN ADMIN",
            fg_color="#2eb85c",
            hover_color="#228b44",
            font=ctk.CTkFont(weight="bold"),
            command=proses_create_admin,
        ).pack(fill="x", padx=30, pady=20)

    def keluar_aplikasi_total(self):
        self.destroy()

    def setelah_login_sukses(self):
        catat_log(
            self.auth.current_user,
            "LOGIN",
            "Berhasil masuk ke dalam sistem utama",
        )
        self.deiconify()
        self.membangun_sidebar_dan_layout()
        self.terapkan_hak_akses_role()

    def membangun_sidebar_dan_layout(self):
        for widget in self.winfo_children():
            widget.destroy()

        self.grid_columnconfigure(0, weight=0, minsize=220)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # SIDEBAR PANEL MENU KIRI
        self.sidebar_frame = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(10, weight=1)

        ctk.CTkLabel(
            self.sidebar_frame,
            text="BI ENTERPRISE\nV5 PRO",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).grid(row=0, column=0, padx=20, pady=(20, 5))

        role_label = (
            "ADMINISTRATOR" if self.auth.is_admin() else "USER BIASA"
        )
        badge_color = "#2eb85c" if self.auth.is_admin() else "#f9b115"
        ctk.CTkLabel(
            self.sidebar_frame,
            text=f"👤 {self.auth.current_user.upper()}\n[{role_label}]",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=badge_color,
        ).grid(row=1, column=0, padx=20, pady=(0, 15))

        # MENU SIDEBAR UTAMA
        self.btn_grafik = ctk.CTkButton(
            self.sidebar_frame,
            text="🩺 Data Pasien",
            height=35,
            fg_color="#2680c2",
            command=self.buka_menu_grafik,
        )
        self.btn_grafik.grid(row=2, column=0, padx=20, pady=4, sticky="ew")

        self.btn_dashboard = ctk.CTkButton(
            self.sidebar_frame,
            text="📊 Dashboard Grup",
            height=35,
            fg_color="#f9b115",
            hover_color="#d99a0e",
            text_color="black",
            command=self.buka_menu_dashboard,
        )
        self.btn_dashboard.grid(row=3, column=0, padx=20, pady=4, sticky="ew")

        self.btn_keuangan = ctk.CTkButton(
            self.sidebar_frame,
            text="💰 Keuangan & OpEx",
            height=35,
            fg_color="#2eb85c",
            hover_color="#228b44",
            text_color="white",
            command=self.buka_manajer_keuangan,
        )
        self.btn_keuangan.grid(row=4, column=0, padx=20, pady=4, sticky="ew")

        self.btn_input_inv = ctk.CTkButton(
            self.sidebar_frame,
            text="📦 Inventori Barang",
            height=35,
            fg_color="#8b5cf6",
            hover_color="#7c3aed",
            text_color="white",
            command=self.buka_input_inventori,
        )
        self.btn_input_inv.grid(row=5, column=0, padx=20, pady=4, sticky="ew")

        if self.auth.is_admin():
            self.btn_admin_panel = ctk.CTkButton(
                self.sidebar_frame,
                text="⚙️ Kelola Akun User",
                height=35,
                fg_color="#a1785c",
                hover_color="#866147",
                command=self.buka_admin_user_manager, # Fungsi di bawah
            )
            self.btn_admin_panel.grid(
                row=6, column=0, padx=20, pady=4, sticky="ew"
            )

            self.btn_audit_log = ctk.CTkButton(
                self.sidebar_frame,
                text="📜 Audit Log System",
                height=35,
                fg_color="#3399ff",
                hover_color="#2680c2",
                command=self.buka_audit_log_viewer, # Fungsi di bawah
            )
            self.btn_audit_log.grid(
                row=7, column=0, padx=20, pady=4, sticky="ew"
            )

        # FRAME HUB AI SUITE (COLLAPSIBLE)
        self.frame_ai_wrapper = ctk.CTkFrame(self.sidebar_frame, fg_color="gray15", corner_radius=10)
        self.frame_ai_wrapper.grid(row=8, column=0, padx=15, pady=8, sticky="ew")

        # Header AI (selalu tampil)
        ai_header = ctk.CTkFrame(self.frame_ai_wrapper, fg_color="transparent")
        ai_header.pack(fill="x", padx=5, pady=(5, 0))

        ctk.CTkLabel(
            ai_header,
            text="🤖 Smart AI Assistant",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#a78bfa"
        ).pack(side="left", padx=5, pady=(3, 3))

        self.btn_toggle_ai = ctk.CTkButton(
            ai_header,
            text="▼",
            width=28,
            height=24,
            fg_color="gray30",
            hover_color="gray40",
            text_color="gray10",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self.toggle_ai_suite,
        )
        self.btn_toggle_ai.pack(side="right", padx=2, pady=(3, 3))

        # Content AI (bisa di-collapse)
        self.frame_ai_content = ctk.CTkFrame(self.frame_ai_wrapper, fg_color="transparent")
        self.frame_ai_content.pack(fill="x", padx=5, pady=(2, 8))

        ctk.CTkButton(
            self.frame_ai_content,
            text="💬 Chat Database (NLQ)",
            anchor="w",
            height=28,
            fg_color="transparent",
            text_color=("gray90", "gray90"),
            hover_color=("gray30", "gray30"),
            command=self.buka_nlq_chat
        ).pack(fill="x", padx=5, pady=2)

        ctk.CTkButton(
            self.frame_ai_content,
            text="🎙️ Voice Note Medis",
            anchor="w",
            height=28,
            fg_color="transparent",
            text_color=("gray90", "gray90"),
            hover_color=("gray30", "gray30"),
            command=self.buka_voice_consultation
        ).pack(fill="x", padx=5, pady=2)

        ctk.CTkButton(
            self.frame_ai_content,
            text="📸 Scan Foto Lab (OCR)",
            anchor="w",
            height=28,
            fg_color="transparent",
            text_color=("gray90", "gray90"),
            hover_color=("gray30", "gray30"),
            command=self.buka_vision_ocr
        ).pack(fill="x", padx=5, pady=2)

        ctk.CTkButton(
            self.frame_ai_content,
            text="📚 RAG Knowledge Base",
            anchor="w",
            height=28,
            fg_color="transparent",
            text_color=("gray90", "gray90"),
            hover_color=("gray30", "gray30"),
            command=self.buka_rag_advisor
        ).pack(fill="x", padx=5, pady=2)

        ctk.CTkButton(
            self.frame_ai_content,
            text="🔮 Predictive Risk ML",
            anchor="w",
            height=28,
            fg_color="transparent",
            text_color=("gray90", "gray90"),
            hover_color=("gray30", "gray30"),
            command=self.buka_predictive_ml
        ).pack(fill="x", padx=5, pady=2)

        self.btn_logout = ctk.CTkButton(
            self.sidebar_frame,
            text="🚪 Logout Akun",
            height=30,
            fg_color="#d32f2f",
            hover_color="#b71c1c",
            command=self.eksekusi_logout,
        )
        self.btn_logout.grid(row=9, column=0, padx=20, pady=10, sticky="ew")

        self.appearance_optionmenu = ctk.CTkOptionMenu(
            self.sidebar_frame,
            values=["Dark", "Light"],
            command=ctk.set_appearance_mode,
        )
        self.appearance_optionmenu.grid(
            row=11, column=0, padx=20, pady=(10, 20)
        )

        self.konten_grafik_frame = ctk.CTkFrame(self, corner_radius=15)
        self.konten_dashboard_frame = ctk.CTkFrame(self, corner_radius=15)
        self.konten_keuangan_frame = ctk.CTkFrame(self, corner_radius=15)
        self.konten_inventori_frame = ctk.CTkFrame(self, corner_radius=15)
        self.konten_user_manager_frame = ctk.CTkFrame(self, corner_radius=15)
        self.konten_audit_frame = ctk.CTkFrame(self, corner_radius=15)

        self.buka_menu_grafik()

    def sembunyi_kan_semua_frame(self):
        self.konten_grafik_frame.grid_forget()
        self.konten_dashboard_frame.grid_forget()
        self.konten_keuangan_frame.grid_forget()
        self.konten_inventori_frame.grid_forget()
        self.konten_user_manager_frame.grid_forget() 
        self.konten_audit_frame.grid_forget()        

    def toggle_ai_suite(self):
        self.ai_menu_collapsed = not self.ai_menu_collapsed
        if self.ai_menu_collapsed:
            self.frame_ai_wrapper.grid_forget()
            self.btn_toggle_ai.configure(text="▶")
        else:
            self.frame_ai_wrapper.grid(row=8, column=0, padx=15, pady=8, sticky="ew")
            self.btn_toggle_ai.configure(text="▼")

    # ==========================================
    # HELPER LAYOUT WORKSPACE 2 KOLOM (GRID SERAGAM)
    # ==========================================
    def _buat_layout_workspace_standar(self, master_frame, judul_filter):
        master_frame.grid_columnconfigure(0, weight=0, minsize=260)
        master_frame.grid_columnconfigure(1, weight=1)
        master_frame.grid_rowconfigure(0, weight=1)

        panel_kiri = ctk.CTkFrame(master_frame, width=260, corner_radius=12)
        panel_kiri.grid(row=0, column=0, padx=(10, 5), pady=10, sticky="nsew")
        panel_kiri.pack_propagate(False)

        ctk.CTkLabel(
            panel_kiri,
            text=f"🎯 {judul_filter}",
            font=ctk.CTkFont(size=13, weight="bold"),
        ).pack(pady=(12, 4))

        entry_cari = ctk.CTkEntry(
            panel_kiri, placeholder_text="Ketik pencarian...", height=32
        )
        entry_cari.pack(fill="x", padx=10, pady=5)

        scroll_kiri = ctk.CTkScrollableFrame(panel_kiri)
        scroll_kiri.pack(fill="both", expand=True, padx=8, pady=(5, 10))

        panel_kanan = ctk.CTkFrame(master_frame, fg_color="transparent")
        panel_kanan.grid(row=0, column=1, padx=(5, 10), pady=10, sticky="nsew")
        panel_kanan.grid_columnconfigure(0, weight=1)
        panel_kanan.grid_rowconfigure(0, weight=0)
        panel_kanan.grid_rowconfigure(1, weight=1)

        # ACTION TOP BAR (7 TOMBOL GRID SERAGAM RAPI)
        action_top_bar = ctk.CTkFrame(panel_kanan, fg_color="transparent")
        action_top_bar.grid(row=0, column=0, pady=(0, 8), sticky="ew")
        for i in range(7):
            action_top_bar.grid_columnconfigure(i, weight=1)

        btn_font = ctk.CTkFont(size=10, weight="bold")

        btn_tambah = ctk.CTkButton(
            action_top_bar,
            text="🟠 Tambah",
            font=btn_font,
            height=34,
            fg_color="#f9b115",
            hover_color="#d99a0e",
            text_color="black",
        )
        btn_tambah.grid(row=0, column=0, padx=2, sticky="ew")

        btn_hapus = ctk.CTkButton(
            action_top_bar,
            text="🟡 Hapus",
            font=btn_font,
            height=34,
            fg_color="#eccc68",
            hover_color="#ffa502",
            text_color="black",
            state="disabled",
        )
        btn_hapus.grid(row=0, column=1, padx=2, sticky="ew")

        btn_edit = ctk.CTkButton(
            action_top_bar,
            text="🟤 Edit",
            font=btn_font,
            height=34,
            fg_color="#a1785c",
            hover_color="#866147",
            text_color="white",
            state="disabled",
        )
        btn_edit.grid(row=0, column=2, padx=2, sticky="ew")

        btn_target = ctk.CTkButton(
            action_top_bar,
            text="🎯 Target",
            font=btn_font,
            height=34,
            fg_color="#00bcff",
            hover_color="#0080ff",
            text_color="black",
        )
        btn_target.grid(row=0, column=3, padx=2, sticky="ew")

        btn_chart = ctk.CTkButton(
            action_top_bar,
            text="📊 Chart",
            font=btn_font,
            height=34,
            fg_color="#10b981",
            hover_color="#059669",
            text_color="white",
        )
        btn_chart.grid(row=0, column=4, padx=2, sticky="ew")

        btn_ai = ctk.CTkButton(
            action_top_bar,
            text="🤖 AI Advisor",
            font=btn_font,
            height=34,
            fg_color="#8b5cf6",
            hover_color="#7c3aed",
            text_color="white",
        )
        btn_ai.grid(row=0, column=5, padx=2, sticky="ew")

        btn_simpan = ctk.CTkButton(
            action_top_bar,
            text="💾 Simpan",
            font=btn_font,
            height=34,
            fg_color="#2eb85c",
            hover_color="#228b44",
            text_color="white",
        )
        btn_simpan.grid(row=0, column=6, padx=2, sticky="ew")

        layar_container = ctk.CTkScrollableFrame(
            panel_kanan, corner_radius=12, fg_color="black"
        )
        layar_container.grid(row=1, column=0, sticky="nsew", pady=2)

        return (
            entry_cari,
            scroll_kiri,
            btn_tambah,
            btn_hapus,
            btn_edit,
            btn_target,
            btn_chart,
            btn_ai,
            btn_simpan,
            layar_container,
        )

    # ==========================================
    # WORKSPACE 1: DATA PASIEN
    # ==========================================
    def buka_menu_grafik(self):
        self.sembunyi_kan_semua_frame()
        self.konten_grafik_frame.grid(
            row=0, column=1, padx=15, pady=15, sticky="nsew"
        )
        for widget in self.konten_grafik_frame.winfo_children():
            widget.destroy()

        (
            self.entry_cari_nama,
            self.scroll_daftar_nama,
            self.btn_act_tambah,
            self.btn_act_hapus,
            self.btn_act_edit,
            self.btn_act_target,
            self.btn_act_chart,
            self.btn_act_ai,
            self.btn_act_print,
            self.layar_hitam_container,
        ) = self._buat_layout_workspace_standar(
            self.konten_grafik_frame, "Filter Pasien"
        )

        self.entry_cari_nama.bind(
            "<KeyRelease>", self.filter_daftar_nama_realtime
        )
        self.btn_act_tambah.configure(command=self.trigger_tambah_baru_dialog)
        self.btn_act_hapus.configure(command=self.eksekusi_hapus_total_nama)
        self.btn_act_edit.configure(command=self.trigger_edit_riwayat_dialog)
        self.btn_act_target.configure(
            command=self.trigger_simulasi_target_dialog
        )
        self.btn_act_chart.configure(command=self.trigger_analytics_dialog)
        self.btn_act_ai.configure(command=self.trigger_ai_advisor_dialog)
        self.btn_act_print.configure(
            command=lambda: self.eksekusi_simpan_sebagai_dialog(False)
        )

        self.lbl_idle_status = ctk.CTkLabel(
            self.layar_hitam_container,
            text=(
                "🖥️ LAYAR UTAMA STANDBY\n\nSilakan klik salah satu nama"
                " pasien di kolom kiri\nuntuk menampilkan detail deskripsi"
                " kesehatan."
            ),
            font=ctk.CTkFont(size=13),
            text_color="gray50",
        )
        self.lbl_idle_status.pack(expand=True, pady=170)

        self.membangun_list_nama_awal()
        if self.tombol_nama_widgets:
            nama_pertama = list(self.tombol_nama_widgets.keys())[0]
            self.on_nama_karyawan_diklik(nama_pertama)
        self.terapkan_hak_akses_role()

    # ==========================================
    # WORKSPACE 3: KEUANGAN & OPEX
    # ==========================================
    def buka_manajer_keuangan(self):
        self.sembunyi_kan_semua_frame()
        self.konten_keuangan_frame.grid(
            row=0, column=1, padx=15, pady=15, sticky="nsew"
        )
        for widget in self.konten_keuangan_frame.winfo_children():
            widget.destroy()

        (
            self.entry_cari_trx,
            self.scroll_daftar_trx,
            btn_tambah,
            self.btn_trx_hapus,
            self.btn_trx_edit,
            btn_target,
            btn_chart,
            btn_ai,
            self.btn_trx_simpan,
            self.layar_keuangan_container,
        ) = self._buat_layout_workspace_standar(
            self.konten_keuangan_frame, "Filter Transaksi Keuangan"
        )

        self.entry_cari_trx.bind(
            "<KeyRelease>", self._filter_daftar_trx_realtime
        )
        btn_tambah.configure(command=self._dialog_tambah_transaksi)
        self.btn_trx_hapus.configure(command=self._eksekusi_hapus_transaksi)
        self.btn_trx_edit.configure(command=self._dialog_edit_transaksi)
        btn_target.configure(
            command=lambda: messagebox.showinfo(
                "Info Target", "Simulasi Target Cashflow Harian & OpEx Aktif"
            )
        )
        btn_chart.configure(
            command=lambda: messagebox.showinfo(
                "Info Chart",
                "Visualisasi Analisis Grafik Keuangan & Margin Profit",
            )
        )
        btn_ai.configure(command=self._analisis_ai_keuangan)
        self.btn_trx_simpan.configure(
            state="normal",
            command=lambda: self.eksekusi_simpan_sebagai_dialog(True),
        )

        self._muat_daftar_transaksi()
        self._refresh_tampilan_detail_keuangan()

    def _muat_daftar_transaksi(self):
        for widget in self.scroll_daftar_trx.winfo_children():
            widget.destroy()
        self.tombol_trx_widgets = {}

        list_trx = ambil_riwayat_keuangan_lengkap()
        for idx, r in enumerate(list_trx):
            text_btn = f"[{r[2]}] - {r[3]}\n⏱ {r[1]} | Rp {float(r[4]):,.0f}"
            card = ctk.CTkButton(
                self.scroll_daftar_trx,
                text=text_btn,
                anchor="w",
                height=45,
                fg_color="gray25",
                command=lambda data=r: self._on_trx_diklik(data),
            )
            card.pack(fill="x", pady=3, padx=2)
            self.tombol_trx_widgets[text_btn] = card

    def _filter_daftar_trx_realtime(self, event):
        txt = self.entry_cari_trx.get().strip().lower()
        for label_text, widget in self.tombol_trx_widgets.items():
            if txt in label_text.lower():
                widget.pack(fill="x", pady=3, padx=2)
            else:
                widget.pack_forget()

    def _refresh_tampilan_detail_keuangan(self):
        for widget in self.layar_keuangan_container.winfo_children():
            widget.destroy()

        summary = load_ringkasan_keuangan_komprehensif()
        txt = (
            f"💰 LAPORAN METRIKS KEUANGAN & OPEX HARIAN\n{'='*55}\n"
            f"• Total Revenue Income : Rp {summary['income']:,.0f}\n"
            f"• Total Pengeluaran OpEx: Rp {summary['opex']:,.0f}\n"
            f"• Net Profit Netto     : Rp {summary['net_profit']:,.0f}\n{'='*55}\n"
        )
        if self.trx_aktif_detail:
            r = self.trx_aktif_detail
            txt += (
                "\n🔍 DETAIL TRANSAKSI TERPILIH:\n"
                f"• ID Transaksi : {r[0]}\n"
                f"• Waktu Entri  : {r[1]}\n"
                f"• Jenis        : {r[2]}\n"
                f"• Kategori     : {r[3]}\n"
                f"• Nominal      : Rp {float(r[4]):,.0f}\n"
                f"• Keterangan   : {r[5]}\n"
            )

        self.laporan_aktif_teks = txt
        box = ctk.CTkTextbox(
            self.layar_keuangan_container,
            height=260,
            font=("Courier New", 12),
            fg_color="#050505",
            text_color="#2ed85c",
        )
        box.pack(fill="x", padx=10, pady=10)
        box.insert("1.0", txt)
        box.configure(state="disabled")

    def _on_trx_diklik(self, r):
        self.trx_aktif_detail = r
        self.btn_trx_hapus.configure(state="normal")
        self.btn_trx_edit.configure(state="normal")
        self._refresh_tampilan_detail_keuangan()

    def _dialog_tambah_transaksi(self):
        win = ctk.CTkToplevel(self)
        win.title("Catat Transaksi Keuangan")
        win.geometry("400x450")
        win.lift()
        win.attributes("-topmost", True)
        win.grab_set()

        ctk.CTkLabel(
            win,
            text="💳 INPUT TRANSAKSI BARU",
            font=ctk.CTkFont(weight="bold", size=14),
        ).pack(pady=15)
        form = ctk.CTkFrame(win, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=20)

        combo_tipe = ctk.CTkOptionMenu(form, values=["INCOME", "OPEX"])
        combo_tipe.pack(fill="x", pady=5)
        e_kat = ctk.CTkEntry(
            form, placeholder_text="Kategori (misal: Jasa Treatment / Gaji)"
        )
        e_kat.pack(fill="x", pady=5)
        e_jml = ctk.CTkEntry(form, placeholder_text="Jumlah Rp")
        e_jml.pack(fill="x", pady=5)
        e_ket = ctk.CTkEntry(form, placeholder_text="Keterangan Tambahan")
        e_ket.pack(fill="x", pady=5)

        def simpan():
            try:
                t = combo_tipe.get()
                k = e_kat.get().strip() or "Umum"
                j = float(e_jml.get().strip())
                ket = e_ket.get().strip() or "-"
                tambah_transaksi_keuangan(t, k, j, ket)
                messagebox.showinfo("Sukses", "Transaksi dicatat!", parent=win)
                win.destroy()
                self.buka_manajer_keuangan()
            except ValueError:
                messagebox.showerror(
                    "Error", "Jumlah Rp harus berupa angka!", parent=win
                )

        ctk.CTkButton(
            win, text="💾 Simpan Transaksi", fg_color="#2eb85c", command=simpan
        ).pack(pady=20, fill="x", padx=20)

    def _dialog_edit_transaksi(self):
        if not self.trx_aktif_detail:
            return
        r = self.trx_aktif_detail
        trx_id_target = r[0] # Ambil ID unik transaksi yang sedang dipilih
        
        win = ctk.CTkToplevel(self)
        win.title("Sunting Transaksi Keuangan")
        win.geometry("400x450")
        win.lift()
        win.attributes("-topmost", True)
        win.grab_set()

        ctk.CTkLabel(
            win,
            text="✏️ SUNTING TRANSAKSI",
            font=ctk.CTkFont(weight="bold", size=14),
        ).pack(pady=15)
        form = ctk.CTkFrame(win, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=20)

        combo_tipe = ctk.CTkOptionMenu(form, values=["INCOME", "OPEX"])
        combo_tipe.set(r[2])
        combo_tipe.pack(fill="x", pady=5)
        e_kat = ctk.CTkEntry(form)
        e_kat.insert(0, r[3])
        e_kat.pack(fill="x", pady=5)
        e_jml = ctk.CTkEntry(form)
        e_jml.insert(0, str(r[4]))
        e_jml.pack(fill="x", pady=5)
        e_ket = ctk.CTkEntry(form)
        e_ket.insert(0, r[5])
        e_ket.pack(fill="x", pady=5)

        def proses_update():
            try:
                t = combo_tipe.get()
                k = e_kat.get().strip() or "Umum"
                j = float(e_jml.get().strip())
                ket = e_ket.get().strip() or "-"
                waktu_entri = r[1] # Pertahankan waktu entri semula

                # Perbarui baris transaksi di dalam file CSV Keuangan
                if CSV_KEUANGAN_PATH.exists():
                    sisa_baris = []
                    with open(CSV_KEUANGAN_PATH, "r", encoding="utf-8") as f:
                        reader = csv.reader(f)
                        header = next(reader, None)
                        if header:
                            sisa_baris.append(header)
                        for row in reader:
                            if row:
                                if row[0] == trx_id_target:
                                    # Update baris yang cocok dengan ID
                                    sisa_baris.append([trx_id_target, waktu_entri, t, k, j, ket])
                                else:
                                    sisa_baris.append(row)

                    with open(CSV_KEUANGAN_PATH, "w", newline="", encoding="utf-8") as f:
                        writer = csv.writer(f)
                        writer.writerows(sisa_baris)

                messagebox.showinfo(
                    "Sukses", "Transaksi berhasil disunting!", parent=win
                )
                win.destroy()
                self.buka_manajer_keuangan()
            except ValueError:
                messagebox.showerror(
                    "Error", "Nominal Rp harus berupa angka!", parent=win
                )

        ctk.CTkButton(
            win,
            text="🔄 Simpan Perubahan",
            fg_color="#a1785c",
            command=proses_update,
        ).pack(pady=20, fill="x", padx=20)

    def _eksekusi_hapus_transaksi(self):
        if not self.trx_aktif_detail:
            return
        trx_id = self.trx_aktif_detail[0]
        if messagebox.askyesno(
            "Hapus Transaksi",
            f"Hapus transaksi '{self.trx_aktif_detail[3]}' sejumlah Rp"
            f" {float(self.trx_aktif_detail[4]):,.0f}?",
        ):
            if CSV_KEUANGAN_PATH.exists():
                sisa_baris = []
                with open(CSV_KEUANGAN_PATH, "r", encoding="utf-8") as f:
                    reader = csv.reader(f)
                    header = next(reader, None)
                    if header:
                        sisa_baris.append(header)
                    for row in reader:
                        if row and row[0] != trx_id:
                            sisa_baris.append(row)

                with open(CSV_KEUANGAN_PATH, "w", newline="", encoding="utf-8") as f:
                    writer = csv.writer(f)
                    writer.writerows(sisa_baris)

            self.trx_aktif_detail = None
            self.btn_trx_hapus.configure(state="disabled")
            self.btn_trx_edit.configure(state="disabled")
            messagebox.showinfo("Terhapus", "Data transaksi telah dihapus dari database.")
            self.buka_manajer_keuangan()

    # ==========================================
    # WORKSPACE 4: INVENTORI BARANG
    # ==========================================
    def buka_input_inventori(self):
        self.sembunyi_kan_semua_frame()
        self.konten_inventori_frame.grid(
            row=0, column=1, padx=15, pady=15, sticky="nsew"
        )
        for widget in self.konten_inventori_frame.winfo_children():
            widget.destroy()

        (
            self.entry_cari_inv,
            self.scroll_daftar_inv,
            btn_tambah,
            self.btn_inv_hapus,
            self.btn_inv_edit,
            btn_target,
            btn_chart,
            btn_ai,
            self.btn_inv_simpan,
            self.layar_inv_container,
        ) = self._buat_layout_workspace_standar(
            self.konten_inventori_frame, "Filter Inventori Barang"
        )

        self.entry_cari_inv.bind(
            "<KeyRelease>", self._filter_daftar_inv_realtime
        )
        btn_tambah.configure(command=self._dialog_tambah_inventori)
        self.btn_inv_hapus.configure(command=self._eksekusi_hapus_inventori)
        self.btn_inv_edit.configure(command=self._dialog_edit_inventori)
        btn_target.configure(
            command=lambda: messagebox.showinfo(
                "Info Target", "Simulasi Safety Stock & Reorder Point Harian"
            )
        )
        btn_chart.configure(
            command=lambda: messagebox.showinfo(
                "Info Chart",
                "Visualisasi Grafik Stok & Penjualan SKU Terlaris",
            )
        )
        btn_ai.configure(command=self._analisis_ai_inventori)
        self.btn_inv_simpan.configure(
            state="normal",
            command=lambda: self.eksekusi_simpan_sebagai_dialog(True),
        )

        self._muat_daftar_inventori()
        self._refresh_tampilan_detail_inventori()

    def _muat_daftar_inventori(self):
        for widget in self.scroll_daftar_inv.winfo_children():
            widget.destroy()
        self.tombol_inv_widgets = {}

        items = ambil_daftar_inventori_lengkap()
        for itm in items:
            text_btn = f"📦 {itm[1]} ({itm[0]})\nStok: {itm[6]} {itm[8]}"
            card = ctk.CTkButton(
                self.scroll_daftar_inv,
                text=text_btn,
                anchor="w",
                height=45,
                fg_color="gray25",
                command=lambda data=itm: self._on_inv_diklik(data),
            )
            card.pack(fill="x", pady=3, padx=2)
            self.tombol_inv_widgets[text_btn] = card

    def _filter_daftar_inv_realtime(self, event):
        txt = self.entry_cari_inv.get().strip().lower()
        for label_text, widget in self.tombol_inv_widgets.items():
            if txt in label_text.lower():
                widget.pack(fill="x", pady=3, padx=2)
            else:
                widget.pack_forget()

    def _refresh_tampilan_detail_inventori(self):
        for widget in self.layar_inv_container.winfo_children():
            widget.destroy()

        items = ambil_daftar_inventori_lengkap()
        txt = "📋 REKAPITULASI DOKUMEN INVENTORI STOK BARANG:\n\n"
        for itm in items:
            txt += (
                f"• SKU: {itm[0]} | Nama: {itm[1]} | Stok: {itm[6]} {itm[8]} |"
                f" HPP: Rp {float(itm[4]):,.0f} | Jual: Rp"
                f" {float(itm[5]):,.0f}\n"
            )

        if self.inv_aktif_detail:
            itm = self.inv_aktif_detail
            txt += (
                "\n🔍 DETAIL BARANG TERPILIH:\n"
                f"• Kode SKU     : {itm[0]}\n"
                f"• Nama Barang  : {itm[1]}\n"
                f"• Sifat/Kategori: {itm[2]} / {itm[3]}\n"
                f"• Harga Beli/HPP: Rp {float(itm[4]):,.0f}\n"
                f"• Harga Jual   : Rp {float(itm[5]):,.0f}\n"
                f"• Jumlah Stok  : {itm[6]} {itm[8]}\n"
            )

        self.laporan_aktif_teks = txt
        box = ctk.CTkTextbox(
            self.layar_inv_container,
            height=260,
            font=("Courier New", 11),
            fg_color="#050505",
            text_color="#38bdf8",
        )
        box.pack(fill="x", padx=10, pady=10)
        box.insert("1.0", txt)
        box.configure(state="disabled")

    def _on_inv_diklik(self, itm):
        self.inv_aktif_detail = itm
        self.btn_inv_hapus.configure(state="normal")
        self.btn_inv_edit.configure(state="normal")
        self._refresh_tampilan_detail_inventori()

    def _dialog_tambah_inventori(self):
        win = ctk.CTkToplevel(self)
        win.title("Input Inventori Barang")
        win.geometry("420x500")
        win.lift()
        win.attributes("-topmost", True)
        win.grab_set()

        ctk.CTkLabel(
            win,
            text="📦 INPUT BARANG BARU",
            font=ctk.CTkFont(weight="bold", size=14),
        ).pack(pady=15)
        form = ctk.CTkFrame(win, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=20)

        e_nm = ctk.CTkEntry(form, placeholder_text="Nama Barang")
        e_nm.pack(fill="x", pady=5)
        combo_sft = ctk.CTkOptionMenu(
            form,
            values=[
                "Barang Bergerak (Dijual)",
                "Barang Tidak Bergerak (Aset)",
            ],
        )
        combo_sft.pack(fill="x", pady=5)
        e_hpp = ctk.CTkEntry(form, placeholder_text="Harga Beli (HPP)")
        e_hpp.pack(fill="x", pady=5)
        e_jual = ctk.CTkEntry(form, placeholder_text="Harga Jual")
        e_jual.pack(fill="x", pady=5)
        e_qty = ctk.CTkEntry(form, placeholder_text="Jumlah Stok")
        e_qty.pack(fill="x", pady=5)

        def simpan():
            try:
                nm = e_nm.get().strip()
                sft = combo_sft.get()
                hpp = float(e_hpp.get().strip() or 0)
                jual = float(e_jual.get().strip() or 0)
                qty = int(e_qty.get().strip() or 0)
                if not nm:
                    messagebox.showwarning(
                        "Peringatan", "Nama barang wajib diisi!", parent=win
                    )
                    return
                tambah_barang_inventori(nm, sft, "Umum", hpp, jual, qty)
                messagebox.showinfo(
                    "Sukses", "Barang ditambahkan ke stok!", parent=win
                )
                win.destroy()
                self.buka_input_inventori()
            except ValueError:
                messagebox.showerror(
                    "Error", "Kuantitas & Harga harus angka!", parent=win
                )

        ctk.CTkButton(
            win, text="💾 Simpan ke Stok", fg_color="#8b5cf6", command=simpan
        ).pack(pady=20, fill="x", padx=20)

    def _dialog_edit_inventori(self):
        if not self.inv_aktif_detail:
            return
        itm = self.inv_aktif_detail
        sku_target = itm[0] # Ambil SKU unik barang yang dipilih

        win = ctk.CTkToplevel(self)
        win.title("Sunting Data Barang")
        win.geometry("420x500")
        win.lift()
        win.attributes("-topmost", True)
        win.grab_set()

        ctk.CTkLabel(
            win,
            text="✏️ SUNTING STOK BARANG",
            font=ctk.CTkFont(weight="bold", size=14),
        ).pack(pady=15)
        form = ctk.CTkFrame(win, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=20)

        e_nm = ctk.CTkEntry(form)
        e_nm.insert(0, itm[1])
        e_nm.pack(fill="x", pady=5)
        combo_sft = ctk.CTkOptionMenu(
            form,
            values=[
                "Barang Bergerak (Dijual)",
                "Barang Tidak Bergerak (Aset)",
            ],
        )
        combo_sft.set(itm[2] if len(itm) > 2 else "Barang Bergerak (Dijual)")
        combo_sft.pack(fill="x", pady=5)
        e_hpp = ctk.CTkEntry(form)
        e_hpp.insert(0, str(itm[4]))
        e_hpp.pack(fill="x", pady=5)
        e_jual = ctk.CTkEntry(form)
        e_jual.insert(0, str(itm[5]))
        e_jual.pack(fill="x", pady=5)
        e_qty = ctk.CTkEntry(form)
        e_qty.insert(0, str(itm[6]))
        e_qty.pack(fill="x", pady=5)

        def proses_update():
            try:
                nm = e_nm.get().strip()
                sft = combo_sft.get()
                hpp = float(e_hpp.get().strip() or 0)
                jual = float(e_jual.get().strip() or 0)
                qty = int(e_qty.get().strip() or 0)
                
                if not nm:
                    messagebox.showwarning(
                        "Peringatan", "Nama barang wajib diisi!", parent=win
                    )
                    return

                satuan_default = itm[8] if len(itm) > 8 else "Pcs"
                terjual_default = itm[9] if len(itm) > 9 else "0"

                # Perbarui baris di dalam file CSV Inventori berdasarkan SKU
                if CSV_INVENTORI_PATH.exists():
                    sisa_baris = []
                    with open(CSV_INVENTORI_PATH, "r", encoding="utf-8") as f:
                        reader = csv.reader(f)
                        header = next(reader, None)
                        if header:
                            sisa_baris.append(header)
                        for row in reader:
                            if row:
                                if row[0] == sku_target:
                                    # Update baris barang yang sesuai SKU
                                    sisa_baris.append([sku_target, nm, sft, "Umum", hpp, jual, qty, 0, satuan_default, terjual_default])
                                else:
                                    sisa_baris.append(row)

                    with open(CSV_INVENTORI_PATH, "w", newline="", encoding="utf-8") as f:
                        writer = csv.writer(f)
                        writer.writerows(sisa_baris)

                messagebox.showinfo(
                    "Sukses", "Data barang berhasil diperbarui!", parent=win
                )
                win.destroy()
                self.buka_input_inventori()
            except ValueError:
                messagebox.showerror(
                    "Error", "Kuantitas & Harga harus angka!", parent=win
                )

        ctk.CTkButton(
            win,
            text="🔄 Simpan Perubahan",
            fg_color="#a1785c",
            command=proses_update,
        ).pack(pady=20, fill="x", padx=20)

    def _eksekusi_hapus_inventori(self):
        if not self.inv_aktif_detail:
            return
        sku_target = self.inv_aktif_detail[0]
        if messagebox.askyesno(
            "Hapus Barang",
            f"Hapus barang '{self.inv_aktif_detail[1]}' (SKU:"
            f" {sku_target}) dari sistem stok?",
        ):
            if CSV_INVENTORI_PATH.exists():
                sisa_baris = []
                with open(CSV_INVENTORI_PATH, "r", encoding="utf-8") as f:
                    reader = csv.reader(f)
                    header = next(reader, None)
                    if header:
                        sisa_baris.append(header)
                    for row in reader:
                        if row and row[0] != sku_target:
                            sisa_baris.append(row)

                with open(CSV_INVENTORI_PATH, "w", newline="", encoding="utf-8") as f:
                    writer = csv.writer(f)
                    writer.writerows(sisa_baris)

            self.inv_aktif_detail = None
            self.btn_inv_hapus.configure(state="disabled")
            self.btn_inv_edit.configure(state="disabled")
            messagebox.showinfo(
                "Terhapus", "Data barang berhasil dihapus dari database stok."
            )
            self.buka_input_inventori()

    # ==========================================
    # LOGIKA & PERHITUNGAN DATA HISTORIS PASIEN
    # ==========================================
    def membangun_list_nama_awal(self):
        for widget in self.scroll_daftar_nama.winfo_children():
            widget.destroy()
        self.tombol_nama_widgets = {}
        
        daftar_nama = []
        if CSV_FILE_PATH.exists():
            with open(CSV_FILE_PATH, "r", encoding="utf-8") as f:
                reader = csv.reader(f)
                try:
                    next(reader)
                except StopIteration:
                    pass
                for row in reader:
                    if row and len(row) > 1:
                        # Bersihkan spasi berlebih dan samakan format hurufnya agar tidak duplikat
                        nm_csv = " ".join(row[1].strip().split()).upper()
                        if nm_csv and nm_csv not in daftar_nama:
                            daftar_nama.append(nm_csv)
        
        daftar_nama.sort()

        for nama in daftar_nama:
            btn = ctk.CTkButton(
                self.scroll_daftar_nama,
                text=f"👤 {nama}",
                anchor="w",
                height=35,
                fg_color="gray25",
                command=lambda n=nama: self.on_nama_karyawan_diklik(n),
            )
            btn.pack(fill="x", pady=3, padx=4)
            self.tombol_nama_widgets[nama] = btn

    def filter_daftar_nama_realtime(self, event):
        txt = self.entry_cari_nama.get().strip().lower()
        for nama, btn in self.tombol_nama_widgets.items():
            if txt in nama.lower():
                btn.pack(fill="x", pady=3, padx=4)
            else:
                btn.pack_forget()

    def on_nama_karyawan_diklik(self, nama_karyawan):
        # Simpan nama yang dipilih (pastikan formatnya seragam)
        self.nama_aktif_detail = " ".join(nama_karyawan.strip().split()).upper()
        
        for nama, btn in self.tombol_nama_widgets.items():
            # Bandingkan dengan menormalkan spasi dan kapitalnya
            btn.configure(
                fg_color="#2680c2" if " ".join(nama.strip().split()).upper() == self.nama_aktif_detail else "gray25"
            )

        if self.auth.is_admin():
            if hasattr(self, "btn_act_hapus"):
                self.btn_act_hapus.configure(state="normal")
            if hasattr(self, "btn_act_edit"):
                self.btn_act_edit.configure(state="normal")

        if hasattr(self, "btn_act_target"):
            self.btn_act_target.configure(state="normal")
        if hasattr(self, "btn_act_chart"):
            self.btn_act_chart.configure(state="normal")
        if hasattr(self, "btn_act_ai"):
            self.btn_act_ai.configure(state="normal")
        if hasattr(self, "btn_act_print"):
            self.btn_act_print.configure(state="normal")

        for widget in self.layar_hitam_container.winfo_children():
            widget.destroy()

        riwayat_entri = []
        if CSV_FILE_PATH.exists():
            with open(CSV_FILE_PATH, "r", encoding="utf-8") as f:
                reader = csv.reader(f)
                try:
                    next(reader)
                except StopIteration:
                    pass
                for row in reader:
                    if row and len(row) > 1:
                        # Normalisasi nama di baris CSV agar cocok dengan pencocokan
                        nama_di_csv = " ".join(row[1].strip().split()).upper()
                        if nama_di_csv == self.nama_aktif_detail:
                            while len(row) < 19:
                                row.append("-")
                            riwayat_entri.append(row)

        if not riwayat_entri:
            return
        riwayat_entri.sort(key=lambda x: x[0])
        data_terakhir = riwayat_entri[-1]
        self.data_terakhir_aktif = data_terakhir

        # ... (lanjutan kode render laporan & grafik tetap seperti sebelumnya)

        status_gizi = data_terakhir[10].strip() if len(data_terakhir) > 10 else "-"
        # Robust fallback jika baris memiliki posisi kolom gizi di index 5
        if status_gizi not in ["Kurus (Underweight)", "Normal (Ideal)", "Kelebihan Berat Badan (Overweight)", "Obesitas"] and len(data_terakhir) > 5:
            if any(k in data_terakhir[5] for k in ["Kurus", "Normal", "Kelebihan", "Obesitas"]):
                status_gizi = data_terakhir[5].strip()
        if "Obesitas" in status_gizi:
            warn_banner = ctk.CTkFrame(
                self.layar_hitam_container,
                fg_color="#d32f2f",
                corner_radius=8,
            )
            warn_banner.pack(fill="x", padx=10, pady=(10, 0))
            ctk.CTkLabel(
                warn_banner,
                text=(
                    "🚨 WARNING: INDEKS MASSA TUBUH OBESITAS! PERLU EVALUASI"
                    " MEDIS TERARAH"
                ),
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color="white",
            ).pack(pady=6)
        elif "Underweight" in status_gizi or "Kurus" in status_gizi:
            warn_banner = ctk.CTkFrame(
                self.layar_hitam_container,
                fg_color="#f9b115",
                corner_radius=8,
            )
            warn_banner.pack(fill="x", padx=10, pady=(10, 0))
            ctk.CTkLabel(
                warn_banner,
                text=(
                    "⚠️ PERINGATAN: KATEGORI KURUS (UNDERWEIGHT) - PERLU"
                    " PENAMBAHAN NUTRISI"
                ),
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color="black",
            ).pack(pady=6)

        warning_drastis_txt = ""
        if len(riwayat_entri) >= 2:
            try:
                bb_lama = float(riwayat_entri[-2][7])
                bb_baru = float(data_terakhir[7])
                selisih = bb_baru - bb_lama
                if abs(selisih) >= 3.0:
                    arah = (
                        "LONJAKAN NAIK" if selisih > 0 else "PENURUNAN DRASTIS"
                    )
                    warning_drastis_txt = (
                        f"\n⚠️ WARNING PERUBAHAN FISIK: Terdeteksi {arah}"
                        f" sebesar {abs(selisih):.1f} kg dibanding entri"
                        " sebelumnya!"
                    )

                    drastis_banner = ctk.CTkFrame(
                        self.layar_hitam_container,
                        fg_color="#b71c1c" if selisih > 0 else "#e65100",
                        corner_radius=8,
                    )
                    drastis_banner.pack(fill="x", padx=10, pady=(5, 0))
                    ctk.CTkLabel(
                        drastis_banner,
                        text=(
                            f"⚡ ALERT: Terdeteksi {arah} sebesar"
                            f" {abs(selisih):.1f} kg!"
                        ),
                        font=ctk.CTkFont(size=11, weight="bold"),
                        text_color="white",
                    ).pack(pady=5)
            except ValueError:
                pass

        goldar_tampil = (
            "Tidak Ada / Belum Tahu"
            if len(data_terakhir) > 12 and data_terakhir[12] in ["-", "Tidak Tahu"]
            else (data_terakhir[12] if len(data_terakhir) > 12 else "-")
        )
        jenis_kulit_tampil = (
            data_terakhir[15]
            if len(data_terakhir) > 15 and data_terakhir[15] not in ["", "-"]
            else "Belum Diisi"
        )
        keluhan_medis_tampil = (
            data_terakhir[16]
            if len(data_terakhir) > 16 and data_terakhir[16] not in ["", "-"]
            else "Tidak Ada Keluhan"
        )
        tgl_booking_tampil = (
            data_terakhir[17]
            if len(data_terakhir) > 17 and data_terakhir[17] not in ["", "-"]
            else "-"
        )
        jam_booking_tampil = (
            data_terakhir[18]
            if len(data_terakhir) > 18 and data_terakhir[18] not in ["", "-"]
            else "-"
        )

        laporan_analisis = (
            f"📋 CLINICAL DETAILED REPORT: {data_terakhir[1].upper()}\n"
            f"{'='*55}\n"
            f"• Nama Lengkap    : {data_terakhir[1]}\n"
            f"• Golongan Darah  : {goldar_tampil}\n"
            f"• Jabatan Pasien  : {data_terakhir[11]}\n"
            f"• Tanggal Lahir   : {data_terakhir[2]}  ({data_terakhir[3]} Tahun"
            f" / {data_terakhir[4]} Bulan)\n"
            f"• Matriks Ukuran  : Tinggi {data_terakhir[6]} cm  |  Berat"
            f" Terakhir {data_terakhir[7]} kg\n"
            f"• Rekomendasi Ideal: {data_terakhir[8]} kg\n"
            f"• Jenis Kulit     : {jenis_kulit_tampil}\n"
            f"• Keluhan Medis   : {keluhan_medis_tampil}\n"
            f"{'-'*55}\n"
            "🗓️ JADWAL BOOKING TREATMENT:\n"
            f"• Tanggal Treatment: {tgl_booking_tampil}\n"
            f"• Waktu / Jam      : {jam_booking_tampil} WIB\n"
            f"{'-'*55}\n"
            "🏥 METRIKS DIAGNOSA MEDIS:\n"
            f"• Kategori Medis  : {data_terakhir[5]}\n"
            f"• Indeks BMI Tubuh: {data_terakhir[9]}  ({status_gizi})\n"
            f"• Target Energi   : {data_terakhir[13]} kkal/hari.\n"
            f"• Catatan Dokter  : {data_terakhir[14]}{warning_drastis_txt}\n"
            f"{'-'*55}\n"
            "⏱ LINE DATA TIME LOG:\n"
            f"• Input Pertama   : {riwayat_entri[0][0]}\n"
            f"• Update Terakhir : {data_terakhir[0]}\n"
            f"{'='*55}\n"
        )
        self.laporan_aktif_teks = laporan_analisis

        txt_display = ctk.CTkTextbox(
            self.layar_hitam_container,
            height=270,
            font=("Courier New", 12),
            fg_color="#050505",
            text_color="#2ed85c",
        )
        txt_display.pack(fill="x", padx=10, pady=5)
        txt_display.insert("1.0", laporan_analisis)
        txt_display.configure(state="disabled")

        chart_frame = ctk.CTkFrame(self.layar_hitam_container, fg_color="black")
        chart_frame.pack(fill="x", padx=10, pady=10)

        tgl_plot = []
        for item in riwayat_entri:
            waktu_str = item[0].strip()
            if len(waktu_str) >= 16:
                tgl_plot.append(waktu_str[5:16])
            else:
                tgl_plot.append(waktu_str if waktu_str else "N/A")

        berat_plot = []
        for item in riwayat_entri:
            try:
                berat_plot.append(float(item[7]))
            except ValueError:
                berat_plot.append(0.0)

        try:
            bb_ideal_target = float(data_terakhir[8])
        except ValueError:
            bb_ideal_target = 0.0

        fig, ax = plt.subplots(figsize=(6, 2.6), facecolor="black")
        ax.set_facecolor("black")
        ax.plot(tgl_plot, berat_plot, marker="o", color="#00bcff", linewidth=2)
        for idx, val in enumerate(berat_plot):
            ax.annotate(
                f"{val}kg",
                (tgl_plot[idx], berat_plot[idx]),
                textcoords="offset points",
                xytext=(0, 5),
                color="white",
                fontsize=8,
                fontweight="bold",
            )
        ax.axhline(
            y=bb_ideal_target,
            color="#ff4d4d",
            linestyle="--",
            linewidth=1.5,
            label=f"Target ({bb_ideal_target}kg)",
        )
        ax.set_title(
            "DASHBOARD TREN BERAT BADAN PASIEN",
            color="white",
            fontsize=10,
            fontweight="bold",
        )
        ax.tick_params(colors="white", labelsize=8)
        ax.grid(True, linestyle=":", alpha=0.3, color="gray")
        plt.xticks(rotation=10)
        plt.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        plt.close(fig)

    def trigger_simulasi_target_dialog(self):
        if not self.data_terakhir_aktif:
            messagebox.showwarning(
                "Peringatan", "Silakan klik nama pasien terlebih dahulu!"
            )
            return

        SimulasiTargetDialog(
            parent=self,
            nama=self.data_terakhir_aktif[1],
            bb_aktual=self.data_terakhir_aktif[7],
            bb_ideal=self.data_terakhir_aktif[8],
            target_kalori_dasar=self.data_terakhir_aktif[13],
        )

    def trigger_analytics_dialog(self):
        if not self.data_terakhir_aktif:
            messagebox.showwarning(
                "Peringatan", "Silakan klik nama pasien terlebih dahulu!"
            )
            return

        AnalyticsDialog(parent=self, data_row=self.data_terakhir_aktif)

    def trigger_ai_advisor_dialog(self):
        if not self.data_terakhir_aktif:
            messagebox.showwarning(
                "Peringatan", "Silakan klik nama pasien terlebih dahulu!"
            )
            return

        AIAdvisorDialog(parent=self, data_row=self.data_terakhir_aktif)

    # ==========================================
    # WORKSPACE 2: DASHBOARD GRUP DINAMIS MULTI-VIEW
    # ==========================================
    def buka_menu_dashboard(self):
        self.sembunyi_kan_semua_frame()
        self.konten_dashboard_frame.grid(
            row=0, column=1, padx=15, pady=15, sticky="nsew"
        )
        for widget in self.konten_dashboard_frame.winfo_children():
            widget.destroy()

        self.konten_dashboard_frame.grid_columnconfigure(0, weight=0, minsize=260)
        self.konten_dashboard_frame.grid_columnconfigure(1, weight=1)
        self.konten_dashboard_frame.grid_rowconfigure(0, weight=1)

        self.panel_kiri_dashboard = ctk.CTkFrame(
            self.konten_dashboard_frame, width=260, corner_radius=12
        )
        self.panel_kiri_dashboard.grid(
            row=0, column=0, padx=(10, 5), pady=10, sticky="nsew"
        )
        self.panel_kiri_dashboard.pack_propagate(False)

        mode_frame = ctk.CTkFrame(
            self.panel_kiri_dashboard, fg_color="transparent"
        )
        mode_frame.pack(fill="x", padx=10, pady=10)

        self.combo_dashboard_mode = ctk.CTkOptionMenu(
            mode_frame,
            values=[
                "👥 Data Pasien & Aesthetic",
                "💰 Keuangan & OpEx Bulanan",
                "📦 Stok Barang & Penjualan",
            ],
            command=self._ganti_mode_sub_dashboard,
        )
        self.combo_dashboard_mode.pack(fill="x")

        self.entry_cari_dashboard = ctk.CTkEntry(
            self.panel_kiri_dashboard,
            placeholder_text="Ketik pencarian...",
            height=32,
        )
        self.entry_cari_dashboard.pack(fill="x", padx=10, pady=5)
        self.entry_cari_dashboard.bind(
            "<KeyRelease>", self._filter_panel_kiri_realtime
        )

        self.scroll_panel_kiri = ctk.CTkScrollableFrame(
            self.panel_kiri_dashboard
        )
        self.scroll_panel_kiri.pack(fill="both", expand=True, padx=8, pady=5)

        self.panel_metriks_kanan = ctk.CTkScrollableFrame(
            self.konten_dashboard_frame, fg_color="transparent"
        )
        self.panel_metriks_kanan.grid(
            row=0, column=1, padx=(5, 10), pady=10, sticky="nsew"
        )

        self._muat_panel_kiri_sesuai_mode()
        self.hitung_ulang_dashboard_grup_dinamis()
        self.terapkan_hak_akses_role()

    def _ganti_mode_sub_dashboard(self, mode_str):
        if "Keuangan" in mode_str:
            self.sub_dashboard_mode = "KEUANGAN"
        elif "Stok" in mode_str:
            self.sub_dashboard_mode = "STOK"
        else:
            self.sub_dashboard_mode = "PASIEN"
        self._muat_panel_kiri_sesuai_mode()
        self.hitung_ulang_dashboard_grup_dinamis()

    def _muat_panel_kiri_sesuai_mode(self):
        for widget in self.scroll_panel_kiri.winfo_children():
            widget.destroy()

        self.panel_kiri_widgets = []

        if self.sub_dashboard_mode == "PASIEN":
            self.entry_cari_dashboard.configure(
                placeholder_text="Cari centang nama pasien..."
            )
            daftar_nama = []
            if CSV_FILE_PATH.exists():
                with open(CSV_FILE_PATH, "r", encoding="utf-8") as f:
                    reader = csv.reader(f)
                    try:
                        next(reader)
                    except StopIteration:
                        pass
                    for row in reader:
                        if row and len(row) > 1:
                            # Normalisasi spasi dan kapital agar nama kembar otomatis jadi satu
                            nm_csv = " ".join(row[1].strip().split()).upper()
                            if nm_csv and nm_csv not in daftar_nama:
                                daftar_nama.append(nm_csv)
            daftar_nama.sort()

            self.group_checkbox_vars = {}
            self.group_checkbox_widgets = {}

            for nama in daftar_nama:
                var = ctk.StringVar(value="on")
                self.group_checkbox_vars[nama] = var
                cb = ctk.CTkCheckBox(
                    self.scroll_panel_kiri,
                    text=nama,
                    variable=var,
                    onvalue="on",
                    offvalue="off",
                    command=self.hitung_ulang_dashboard_grup_dinamis,
                )
                cb.pack(anchor="w", pady=4, padx=5)
                self.group_checkbox_widgets[nama] = cb
                self.panel_kiri_widgets.append((nama, cb))

        elif self.sub_dashboard_mode == "KEUANGAN":
            self.entry_cari_dashboard.configure(
                placeholder_text="Cari transaksi / keterangan..."
            )

            filter_bar = ctk.CTkFrame(self.scroll_panel_kiri, fg_color="transparent")
            filter_bar.pack(fill="x", pady=(0, 8))

            ctk.CTkLabel(filter_bar, text="📅 Filter Periode:", font=ctk.CTkFont(size=10, weight="bold")).pack(anchor="w", padx=2)

            thn_now = datetime.now().year
            tahun_opsi = [str(thn_now - i) for i in range(5)]
            combo_thn = ctk.CTkOptionMenu(
                filter_bar,
                values=tahun_opsi,
                height=26,
                font=ctk.CTkFont(size=10),
                command=self._update_filter_tahun_keuangan
            )
            combo_thn.set(self.filter_tahun_keuangan)
            combo_thn.pack(fill="x", pady=2)

            bulan_opsi = ["Semua Bulan", "01-Januari", "02-Februari", "03-Maret", "04-April", "05-Mei", "06-Juni", "07-Juli", "08-Agustus", "09-September", "10-Oktober", "11-November", "12-Desember"]
            combo_bln = ctk.CTkOptionMenu(
                filter_bar,
                values=bulan_opsi,
                height=26,
                font=ctk.CTkFont(size=10),
                command=self._update_filter_bulan_keuangan
            )
            combo_bln.set(self.filter_bulan_keuangan)
            combo_bln.pack(fill="x", pady=2)

            list_trx = ambil_riwayat_keuangan_lengkap()

            if not list_trx:
                ctk.CTkLabel(
                    self.scroll_panel_kiri,
                    text="Belum ada transaksi.",
                    text_color="gray",
                ).pack(pady=20)
            else:
                for r in list_trx:
                    waktu_trx = r[1]
                    if self.filter_tahun_keuangan not in waktu_trx:
                        continue
                    if self.filter_bulan_keuangan != "Semua Bulan":
                        bln_num = self.filter_bulan_keuangan.split("-")[0]
                        if f"-{bln_num}-" not in waktu_trx:
                            continue

                    label_trx = (
                        f"[{r[2]}] - {r[3]} ({r[5]})\n⏱ {r[1]} | Rp"
                        f" {float(r[4]):,.0f}"
                    )
                    card = ctk.CTkFrame(
                        self.scroll_panel_kiri, fg_color="#1e293b"
                    )
                    card.pack(fill="x", pady=3, padx=2)
                    ctk.CTkLabel(
                        card,
                        text=label_trx,
                        font=ctk.CTkFont(size=10),
                        justify="left",
                        text_color="#2eb85c" if r[2] == "INCOME" else "#e55353",
                    ).pack(anchor="w", padx=8, pady=5)
                    self.panel_kiri_widgets.append((label_trx, card))

        elif self.sub_dashboard_mode == "STOK":
            self.entry_cari_dashboard.configure(
                placeholder_text="Cari SKU / nama barang..."
            )
            items = ambil_daftar_inventori_lengkap()

            if not items:
                ctk.CTkLabel(
                    self.scroll_panel_kiri,
                    text="Belum ada barang di stok.",
                    text_color="gray",
                ).pack(pady=20)
            else:
                for itm in items:
                    stok_val = itm[6]
                    terjual_val = itm[9] if len(itm) > 9 else "0"
                    label_stok = (
                        f"📦 {itm[1]} ({itm[0]})\nStok Tersedia: {stok_val}"
                        f" {itm[8]} | Terjual: {terjual_val}"
                    )
                    card = ctk.CTkFrame(
                        self.scroll_panel_kiri, fg_color="#1f2937"
                    )
                    card.pack(fill="x", pady=3, padx=2)
                    ctk.CTkLabel(
                        card,
                        text=label_stok,
                        font=ctk.CTkFont(size=10, weight="bold"),
                        justify="left",
                        text_color="#38bdf8",
                    ).pack(anchor="w", padx=8, pady=5)
                    self.panel_kiri_widgets.append((label_stok, card))

    def _update_filter_tahun_keuangan(self, thn):
        self.filter_tahun_keuangan = thn
        self._muat_panel_kiri_sesuai_mode()
        self.hitung_ulang_dashboard_grup_dinamis()

    def _update_filter_bulan_keuangan(self, bln):
        self.filter_bulan_keuangan = bln
        self._muat_panel_kiri_sesuai_mode()
        self.hitung_ulang_dashboard_grup_dinamis()

    def _filter_panel_kiri_realtime(self, event):
        txt = self.entry_cari_dashboard.get().strip().lower()
        for label_text, widget in self.panel_kiri_widgets:
            if txt in label_text.lower():
                if self.sub_dashboard_mode == "PASIEN":
                    widget.pack(anchor="w", pady=4, padx=5)
                else:
                    widget.pack(fill="x", pady=3, padx=2)
            else:
                widget.pack_forget()

    # ==========================================
    # HANDLER AI ASSISTANT & CALLBACKS
    # ==========================================
    def buka_nlq_chat(self):
        NLQDialog(parent=self)

    def buka_voice_consultation(self):
        VoiceConsultationDialog(
            parent=self,
            data_pasien_aktif=self.data_terakhir_aktif,
            callback_hasil=self._isi_catatan_otomatis,
        )

    def buka_vision_ocr(self):
        VisionOCRDialog(
            parent=self,
            data_pasien_aktif=self.data_terakhir_aktif,
            callback_hasil=self._isi_catatan_otomatis,
        )

    def buka_rag_advisor(self):
        RAGAdvisorDialog(parent=self, data_row=self.data_terakhir_aktif)

    def buka_predictive_ml(self):
        PredictiveWindow(
            parent=self,
            csv_file_path=CSV_FILE_PATH,
            data_pasien_aktif=self.data_terakhir_aktif,
        )

    def _analisis_ai_keuangan(self):
        summary = load_ringkasan_keuangan_komprehensif()
        teks_konteks = f"Total Income: Rp {summary['income']:,.0f}, Total OpEx: Rp {summary['opex']:,.0f}, Net Profit: Rp {summary['net_profit']:,.0f}."
        if self.trx_aktif_detail:
            teks_konteks += f" Transaksi dipilih: {self.trx_aktif_detail[3]} sebesar Rp {float(self.trx_aktif_detail[4]):,.0f}."

        AIAdvisorDialog(
            parent=self, 
            data_row=["Keuangan", teks_konteks]
        )

    def _analisis_ai_inventori(self):
        if not self.inv_aktif_detail:
            messagebox.showwarning("Peringatan", "Silakan klik salah satu item barang di daftar kiri terlebih dahulu!")
            return
        
        itm = self.inv_aktif_detail
        teks_konteks = f"SKU: {itm[0]}, Nama Barang: {itm[1]}, Kategori: {itm[2]}, HPP: Rp {float(itm[4]):,.0f}, Jual: Rp {float(itm[5]):,.0f}, Stok: {itm[6]} {itm[8]}."

        AIAdvisorDialog(
            parent=self, 
            data_row=["Inventori", teks_konteks]
        )
        
    def _isi_catatan_otomatis(self, teks_hasil):
        if hasattr(self, "txt_catatan_dokter") and self.txt_catatan_dokter:
            self.txt_catatan_dokter.insert("end", f"\n{teks_hasil}")

    def filter_checkbox_dashboard_realtime(self, event):
        self._filter_panel_kiri_realtime(event)

    def hitung_ulang_dashboard_grup_dinamis(self):
        for widget in self.panel_metriks_kanan.winfo_children():
            widget.destroy()

        nama_terpilih = []
        for nama, var in self.group_checkbox_vars.items():
            if var.get() == "on":
                nama_terpilih.append(" ".join(nama.strip().split()).title())

        top_bar = ctk.CTkFrame(self.panel_metriks_kanan, fg_color="transparent")
        top_bar.pack(fill="x", pady=(5, 10))
        ctk.CTkLabel(
            top_bar,
            text=f"Executive BI Dashboard [{self.sub_dashboard_mode}]",
            font=ctk.CTkFont(size=18, weight="bold"),
        ).pack(side="left")

        btn_bar = ctk.CTkFrame(self.panel_metriks_kanan, fg_color="transparent")
        btn_bar.pack(fill="x", pady=(0, 10))

        self.btn_bulk_import = ctk.CTkButton(
            btn_bar,
            text="📂 Bulk Import CSV",
            fg_color="#3399ff",
            font=ctk.CTkFont(weight="bold"),
            command=self.eksekusi_bulk_import_dashboard,
        )
        self.btn_bulk_import.pack(side="left", padx=(0, 5), expand=True, fill="x")

        ctk.CTkButton(
            btn_bar,
            text="⚔️ Comparison Matrix",
            fg_color="#a1785c",
            hover_color="#866147",
            font=ctk.CTkFont(weight="bold"),
            command=self.trigger_comparison_matrix_dialog,
        ).pack(side="left", padx=5, expand=True, fill="x")

        ctk.CTkButton(
            btn_bar,
            text="💾 Simpan Sebagai",
            fg_color="#e55353",
            font=ctk.CTkFont(weight="bold"),
            command=lambda: self.eksekusi_simpan_sebagai_dialog(True),
        ).pack(side="left", padx=(5, 0), expand=True, fill="x")

        if not nama_terpilih and self.sub_dashboard_mode == "PASIEN":
            ctk.CTkLabel(
                self.panel_metriks_kanan,
                text=(
                    "⚠️ Silakan centang minimal satu nama di panel kiri\nuntuk"
                    " melihat komparasi data kelompok."
                ),
                font=ctk.CTkFont(size=14),
            ).pack(pady=100)
            return

        total_umur, total_bmi, total_orang = 0, 0, 0
        hitung_kategori = {
            "Kurus (Underweight)": 0,
            "Normal (Ideal)": 0,
            "Kelebihan Berat Badan (Overweight)": 0,
            "Obesitas": 0,
        }
        log_klinis_grup = ""
        self.current_filtered_rows = []

        if CSV_FILE_PATH.exists():
            data_map_terakhir = {}
            with open(CSV_FILE_PATH, "r", encoding="utf-8") as f:
                reader = csv.reader(f)
                try:
                    next(reader)
                except StopIteration:
                    pass
                for row in reader:
                    if row and len(row) > 1:
                        nama_di_row = " ".join(row[1].strip().split()).title()
                        if nama_di_row in nama_terpilih:
                            while len(row) < 19:
                                row.append("-")
                            data_map_terakhir[nama_di_row] = row

            for nm, row in data_map_terakhir.items():
                total_orang += 1
                self.current_filtered_rows.append(row)
                try:
                    total_umur += float(row[3]) if row[3] != "-" else 0
                except ValueError:
                    pass
                try:
                    total_bmi += float(row[9]) if row[9] != "-" else 0
                except ValueError:
                    pass

                st_gizi = row[10].strip() if len(row) > 10 else "-"
                # Robust fallback jika baris memiliki posisi kolom gizi di index 5
                if st_gizi not in hitung_kategori and len(row) > 5 and row[5].strip() in hitung_kategori:
                    st_gizi = row[5].strip()
                if st_gizi in hitung_kategori:
                    hitung_kategori[st_gizi] += 1
                catatan_dr = row[14] if len(row) > 14 else "-"
                log_klinis_grup += (
                    f"• Pasien: {row[1].upper()} | Usia: {row[3]} Thn | BMI:"
                    f" {row[9]} ({st_gizi}) | Catatan Dokter: {catatan_dr}\n"
                )

        rata_umur = (total_umur / total_orang) if total_orang > 0 else 0
        rata_bmi = (total_bmi / total_orang) if total_orang > 0 else 0
        butuh_perhatian = (
            hitung_kategori["Obesitas"] + hitung_kategori["Kurus (Underweight)"]
        )

        if self.sub_dashboard_mode == "PASIEN":
            kpi_frame = ctk.CTkFrame(
                self.panel_metriks_kanan, fg_color="transparent"
            )
            kpi_frame.pack(fill="x", pady=10)
            kpi_frame.grid_columnconfigure(
                (0, 1, 2, 3), weight=1, uniform="equal"
            )

            cards_data = [
                ("PASIEN TERFILTER", f"{total_orang} Orang", "#2680c2"),
                ("RATA-RATA USIA", f"{rata_umur:.1f} Tahun", "#2eb85c"),
                ("RATA-RATA BMI GRUP", f"{rata_bmi:.1f}", "#f9b115"),
                (
                    "BUTUH PERHATIAN",
                    f"{butuh_perhatian} Orang",
                    "#d32f2f" if butuh_perhatian > 0 else "#2eb85c",
                ),
            ]

            for i, (title, val, color) in enumerate(cards_data):
                card = ctk.CTkFrame(kpi_frame, fg_color=color, height=65)
                card.grid(row=0, column=i, padx=3, sticky="nsew")
                ctk.CTkLabel(
                    card,
                    text=title,
                    font=ctk.CTkFont(size=9, weight="bold"),
                    text_color="white" if i in [0, 1, 3] else "black",
                ).pack(pady=2)
                ctk.CTkLabel(
                    card,
                    text=val,
                    font=ctk.CTkFont(size=15, weight="bold"),
                    text_color="white" if i in [0, 1, 3] else "black",
                ).pack()

            chart_container = ctk.CTkFrame(self.panel_metriks_kanan)
            chart_container.pack(fill="x", pady=10)

            labels = [k for k, v in hitung_kategori.items() if v > 0]
            sizes = [v for k, v in hitung_kategori.items() if v > 0]

            is_dark = ctk.get_appearance_mode() == "Dark"
            bg_color = "#242424" if is_dark else "#ebebeb"
            text_color = "white" if is_dark else "black"

            fig, (ax1, ax2) = plt.subplots(
                1, 2, figsize=(8, 2.8), facecolor=bg_color
            )
            ax1.set_facecolor(bg_color)
            ax2.set_facecolor(bg_color)

            if sizes:
                ax1.pie(
                    sizes,
                    labels=labels,
                    autopct="%1.1f%%",
                    startangle=90,
                    colors=[
                        "#ffc107",
                        "#2eb85c",
                        "#f86c6b",
                        "#bc2c2c",
                    ][: len(sizes)],
                    textprops=dict(color=text_color, fontsize=8),
                    wedgeprops=dict(
                        width=0.4, edgecolor=bg_color, linewidth=2
                    ),
                )
            ax1.set_title(
                "PROPORSIONAL STATUS PASIEN",
                fontsize=9,
                fontweight="bold",
                color=text_color,
            )

            names_bar = [
                r[1].split()[0] for r in self.current_filtered_rows[:6]
            ]
            bmis_bar = [
                float(r[9]) if len(r) > 9 and r[9] != "-" else 0.0
                for r in self.current_filtered_rows[:6]
            ]
            ax2.bar(names_bar, bmis_bar, color="#00bcff", width=0.5)
            ax2.set_title(
                "INDEKS BMI INDIVIDUAL",
                fontsize=9,
                fontweight="bold",
                color=text_color,
            )
            ax2.tick_params(colors=text_color, labelsize=8)
            ax2.grid(True, linestyle=":", alpha=0.3, color="gray")

            plt.tight_layout()
            canvas = FigureCanvasTkAgg(fig, master=chart_container)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)
            plt.close(fig)

            klinis_frame = ctk.CTkFrame(
                self.panel_metriks_kanan, border_width=1, border_color="#2680c2"
            )
            klinis_frame.pack(fill="x", pady=10)
            ctk.CTkLabel(
                klinis_frame,
                text="📋 RINGKASAN DATA & CATATAN KLINIS PASIEN TERCENTANG:",
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color="#2680c2",
            ).pack(anchor="w", padx=15, pady=8)
            ctk.CTkLabel(
                klinis_frame,
                text=log_klinis_grup if log_klinis_grup else "Tidak ada catatan.",
                justify="left",
                font=ctk.CTkFont(size=11),
            ).pack(anchor="w", padx=15, pady=(0, 15))

            self.laporan_aktif_teks = (
                f"RINGKASAN TOTAL PASIEN FILTERED:\nPasien Terpilih:"
                f" {total_orang} Orang\nLOG KLINIS:\n{log_klinis_grup}"
            )

        elif self.sub_dashboard_mode == "KEUANGAN":
            summary = load_ringkasan_keuangan_komprehensif()

            kpi_frame = ctk.CTkFrame(
                self.panel_metriks_kanan, fg_color="transparent"
            )
            kpi_frame.pack(fill="x", pady=10)
            kpi_frame.grid_columnconfigure(
                (0, 1, 2, 3), weight=1, uniform="equal"
            )

            cards = [
                ("TOTAL REVENUE", f"Rp {summary['income']:,.0f}", "#2eb85c"),
                ("TOTAL OPEX", f"Rp {summary['opex']:,.0f}", "#e55353"),
                ("NET PROFIT", f"Rp {summary['net_profit']:,.0f}", "#3399ff"),
                ("PROFIT MARGIN", "82.5%", "#f9b115"),
            ]
            for i, (title, val, color) in enumerate(cards):
                card = ctk.CTkFrame(kpi_frame, fg_color=color, height=65)
                card.grid(row=0, column=i, padx=3, sticky="nsew")
                ctk.CTkLabel(
                    card,
                    text=title,
                    font=ctk.CTkFont(size=9, weight="bold"),
                    text_color="white",
                ).pack(pady=2)
                ctk.CTkLabel(
                    card,
                    text=val,
                    font=ctk.CTkFont(size=14, weight="bold"),
                    text_color="white",
                ).pack()

            chart_container = ctk.CTkFrame(self.panel_metriks_kanan)
            chart_container.pack(fill="x", pady=10)

            fig, (ax1, ax2) = plt.subplots(
                1, 2, figsize=(8, 2.8), facecolor="#242424"
            )
            ax1.set_facecolor("#242424")
            ax2.set_facecolor("#242424")

            ax1.bar(
                ["Revenue", "OpEx", "Net Profit"],
                [summary["income"], summary["opex"], summary["net_profit"]],
                color=["#2eb85c", "#e55353", "#3399ff"],
                width=0.5,
            )
            ax1.set_title(
                f"REVENUE VS EXPENSES ({self.filter_bulan_keuangan} {self.filter_tahun_keuangan})",
                color="white",
                fontsize=9,
                fontweight="bold",
            )
            ax1.tick_params(colors="white", labelsize=8)

            ax2.pie(
                [40, 25, 20, 15],
                labels=[
                    "Gaji Dokter",
                    "Bahan Medis",
                    "Sewa/Utilitas",
                    "Pemasaran",
                ],
                autopct="%1.0f%%",
                startangle=90,
                colors=["#3399ff", "#f9b115", "#e55353", "#2eb85c"],
                textprops=dict(color="white", fontsize=7),
            )
            ax2.set_title(
                "BREAKDOWN EXPENSES",
                color="white",
                fontsize=9,
                fontweight="bold",
            )

            plt.tight_layout()
            canvas = FigureCanvasTkAgg(fig, master=chart_container)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)
            plt.close(fig)

            self.laporan_aktif_teks = (
                f"LAPORAN KEUANGAN BULANAN ({self.filter_bulan_keuangan} {self.filter_tahun_keuangan}):\nRevenue: Rp"
                f" {summary['income']:,.0f}\nOpEx: Rp"
                f" {summary['opex']:,.0f}\nNet Profit: Rp"
                f" {summary['net_profit']:,.0f}"
            )

        elif self.sub_dashboard_mode == "STOK":
            items = ambil_daftar_inventori_lengkap()

            kpi_frame = ctk.CTkFrame(
                self.panel_metriks_kanan, fg_color="transparent"
            )
            kpi_frame.pack(fill="x", pady=10)
            kpi_frame.grid_columnconfigure(
                (0, 1, 2, 3), weight=1, uniform="equal"
            )

            cards = [
                ("TOTAL ITEM SKU", f"{len(items)} SKU", "#3399ff"),
                ("WARNING EXPIRY", "3 Item", "#e55353"),
                ("SKINCARE TERLARIS", "Serum Retinol", "#2eb85c"),
                ("DEAD STOCK VALUE", "Rp 1,200,000", "#f9b115"),
            ]
            for i, (title, val, color) in enumerate(cards):
                card = ctk.CTkFrame(kpi_frame, fg_color=color, height=65)
                card.grid(row=0, column=i, padx=3, sticky="nsew")
                ctk.CTkLabel(
                    card,
                    text=title,
                    font=ctk.CTkFont(size=9, weight="bold"),
                    text_color="white",
                ).pack(pady=2)
                ctk.CTkLabel(
                    card,
                    text=val,
                    font=ctk.CTkFont(size=14, weight="bold"),
                    text_color="white",
                ).pack()

            txt_stok = "🔥 REKAPITULASI STOK & ANALISIS TREN PENJUALAN:\n\n"
            if not items:
                txt_stok += "Belum ada item barang yang terdaftar di sistem."
            else:
                for item in items:
                    txt_stok += (
                        f"• SKU: {item[0]} | {item[1]} ({item[2]}) | Stok:"
                        f" {item[6]} | Terjual: {item[9] if len(item)>9 else '0'}\n"
                    )

            box = ctk.CTkTextbox(
                self.panel_metriks_kanan, height=200, font=("Courier New", 11)
            )
            box.pack(fill="both", expand=True, pady=10)
            box.insert("1.0", txt_stok)

            self.laporan_aktif_teks = (
                f"LAPORAN STOK INVENTORI:\nTotal SKU: {len(items)}\n{txt_stok}"
            )

    # ==========================================
    # DIALOG INTERAKTIF & EKSEKUSI OPERASI DATA
    # ==========================================
    def trigger_comparison_matrix_dialog(self):
        if not self.current_filtered_rows:
            messagebox.showwarning(
                "Peringatan",
                "Tidak ada data terfilter untuk dibandingkan!",
            )
            return
        ComparisonMatrixDialog(
            parent=self, data_rows=self.current_filtered_rows
        )

    def trigger_tambah_baru_dialog(self):
        if not self.auth.is_admin():
            return

        win = ctk.CTkToplevel(self)
        win.title("Pendaftaran Pasien & Booking Treatment - BI Enterprise")
        win.geometry("480x720")
        win.lift()
        win.attributes("-topmost", True)
        win.grab_set()

        ctk.CTkLabel(
            win,
            text="➕ DAFTAR PASIEN & BOOKING TREATMENT",
            font=ctk.CTkFont(weight="bold", size=14),
        ).pack(pady=15)

        form = ctk.CTkScrollableFrame(win, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=20, pady=5)

        ctk.CTkLabel(
            form, text="Nama Lengkap:", font=ctk.CTkFont(size=11, weight="bold")
        ).pack(anchor="w", pady=(5, 0))
        e_nama = ctk.CTkEntry(form, placeholder_text="Masukkan nama...")
        e_nama.pack(fill="x", pady=5)

        ctk.CTkLabel(
            form,
            text="Golongan Darah:",
            font=ctk.CTkFont(size=11, weight="bold"),
        ).pack(anchor="w", pady=(10, 0))
        e_gol = ctk.CTkOptionMenu(
            form, values=["Tidak Tahu", "A", "B", "AB", "O"]
        )
        e_gol.pack(fill="x", pady=5)

        ctk.CTkLabel(
            form,
            text="Jabatan / Pekerjaan:",
            font=ctk.CTkFont(size=11, weight="bold"),
        ).pack(anchor="w", pady=(10, 0))
        e_jab = ctk.CTkEntry(form, placeholder_text="Contoh: Staff / Swasta")
        e_jab.pack(fill="x", pady=5)

        ctk.CTkLabel(
            form,
            text="Tanggal Lahir (Format: YYYY-MM-DD):",
            font=ctk.CTkFont(size=11, weight="bold"),
        ).pack(anchor="w", pady=(10, 0))
        e_dob = ctk.CTkEntry(form, placeholder_text="Contoh: 1996-07-01")
        e_dob.pack(fill="x", pady=5)

        ctk.CTkLabel(
            form,
            text="Tinggi Badan (cm):",
            font=ctk.CTkFont(size=11, weight="bold"),
        ).pack(anchor="w", pady=(10, 0))
        e_tinggi = ctk.CTkEntry(form, placeholder_text="Cm")
        e_tinggi.pack(fill="x", pady=5)

        ctk.CTkLabel(
            form,
            text="Berat Badan (kg):",
            font=ctk.CTkFont(size=11, weight="bold"),
        ).pack(anchor="w", pady=(10, 0))
        e_berat = ctk.CTkEntry(form, placeholder_text="Kg")
        e_berat.pack(fill="x", pady=5)

        ctk.CTkLabel(
            form,
            text="Jenis Kulit:",
            font=ctk.CTkFont(size=11, weight="bold"),
        ).pack(anchor="w", pady=(10, 0))
        e_kulit = ctk.CTkOptionMenu(
            form, values=["Normal", "Berminyak", "Kering", "Kombinasi", "Sensitif"]
        )
        e_kulit.pack(fill="x", pady=5)

        ctk.CTkLabel(
            form,
            text="Keluhan Medis / Estetika:",
            font=ctk.CTkFont(size=11, weight="bold"),
        ).pack(anchor="w", pady=(10, 0))
        e_keluhan = ctk.CTkEntry(
            form, placeholder_text="Contoh: Jerawat / Sering Pusing"
        )
        e_keluhan.pack(fill="x", pady=5)

        ctk.CTkLabel(
            form,
            text="🗓️ Tanggal Booking Treatment (Format: YYYY-MM-DD):",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#00bcff",
        ).pack(anchor="w", pady=(10, 0))
        e_tgl_booking = ctk.CTkEntry(
            form, placeholder_text=f"Contoh: {datetime.now().strftime('%Y-%m-%d')}"
        )
        e_tgl_booking.pack(fill="x", pady=5)

        ctk.CTkLabel(
            form,
            text="⏰ Jam Booking Treatment (Format: HH:MM):",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#00bcff",
        ).pack(anchor="w", pady=(10, 0))
        e_jam_booking = ctk.CTkEntry(form, placeholder_text="Contoh: 14:00")
        e_jam_booking.pack(fill="x", pady=5)

        ctk.CTkLabel(
            form,
            text="Catatan Dokter / Keterangan Klinis:",
            font=ctk.CTkFont(size=11, weight="bold"),
        ).pack(anchor="w", pady=(10, 0))
        e_cat = ctk.CTkEntry(
            form, placeholder_text="Contoh: Normal / Riwayat Hipertensi"
        )
        e_cat.pack(fill="x", pady=5)

        def simpan_baru():
            try:
                nm = e_nama.get().strip()
                dob = e_dob.get().strip()
                gl = e_gol.get()
                jab = e_jab.get().strip() or "-"
                cat = e_cat.get().strip() or "-"
                kulit = e_kulit.get()
                keluhan = e_keluhan.get().strip() or "-"
                tgl_bk = e_tgl_booking.get().strip() or "-"
                jam_bk = e_jam_booking.get().strip() or "-"

                if not nm:
                    raise ValueError("Nama tidak boleh kosong!")
                if not dob:
                    raise ValueError(
                        "Tanggal lahir wajib diisi dengan format YYYY-MM-DD!"
                    )

                try:
                    datetime.strptime(dob, "%Y-%m-%d")
                except ValueError:
                    raise ValueError(
                        "Format tanggal lahir salah! Harus YYYY-MM-DD (Contoh:"
                        " 1996-07-01)"
                    )

                if not e_tinggi.get() or not e_berat.get():
                    raise ValueError(
                        "Tinggi Badan & Berat Badan wajib diisi angka!"
                    )

                tg = float(e_tinggi.get())
                br = float(e_berat.get())

                ada, nama_asli_db = cek_apakah_data_sudah_ada(nm, dob)
                if ada:
                    if messagebox.askyesno(
                        "Data Sudah Ada",
                        f"Data ini sudah ada bernama '{nama_asli_db.upper()}'."
                        " Apakah mau menyimpannya di data tersebut (Melebur ke"
                        " Histori)?",
                        parent=win,
                    ):
                        nm = nama_asli_db
                    else:
                        nm = f"{nm} (Baru)"

                tgl_lhr = datetime.strptime(dob, "%Y-%m-%d")
                h_ini = datetime.now()
                thn = (
                    h_ini.year
                    - tgl_lhr.year
                    - ((h_ini.month, h_ini.day) < (tgl_lhr.month, tgl_lhr.day))
                )
                bln = (h_ini.year - tgl_lhr.year) * 12 + (
                    h_ini.month - tgl_lhr.month
                )
                if h_ini.day < tgl_lhr.day:
                    bln -= 1

                goldar_db = "-" if gl == "Tidak Tahu" else gl
                p = Person(
                    nama=nm,
                    tanggal_lahir=dob,
                    umur_tahun=max(0, thn),
                    usia_bulan=max(0, bln),
                    tinggi_badan=tg,
                    berat_aktual=br,
                    jabatan=jab,
                    golongan_darah=goldar_db,
                )
                rep, bmi, st, idl, klr = hitung_berat_ideal(p)

                # AMBIL ATRIBUT UMUR DENGAN AMAN (MENDUKUNG BERBAGAI VERSI KELAS PERSON)
                val_umur_thn = getattr(p, "umur_tahun", getattr(p, "umur", max(0, thn)))
                val_umur_bln = getattr(p, "usia_bulan", getattr(p, "bulan", max(0, bln)))

                file_csv_tujuan = CSV_FILE_PATH
                file_csv_tujuan.parent.mkdir(parents=True, exist_ok=True)
                
                header_ada = file_csv_tujuan.exists() and file_csv_tujuan.stat().st_size > 0
                
                with open(file_csv_tujuan, "a", newline="", encoding="utf-8") as f_csv:
                    writer = csv.writer(f_csv)
                    if not header_ada:
                        writer.writerow([
                            "Waktu Entri", "Nama", "Tanggal Lahir", "Umur (Thn)", "Umur (Bln)",
                            "Kategori", "Tinggi (cm)", "Berat Aktual (kg)", "Berat Ideal (kg)",
                            "BMI", "Status Gizi", "Jabatan", "Golongan Darah", "Target Kalori",
                            "Catatan Dokter", "Jenis Kulit", "Keluhan Medis", "Tanggal Booking", "Jam Booking"
                        ])
                    
                    waktu_sekarang = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    kat_medis = p.kategori().value if hasattr(p, "kategori") else "Dewasa"
                    writer.writerow([
                        waktu_sekarang, p.nama, p.tanggal_lahir, val_umur_thn, val_umur_bln,
                        kat_medis, p.tinggi_badan, p.berat_aktual, idl, bmi,
                        st, p.jabatan, p.golongan_darah, str(round(klr, 1)),
                        cat, kulit, keluhan, tgl_bk, jam_bk
                    ])

                catat_log(
                    self.auth.current_user,
                    "TAMBAH DATA PASIEN",
                    f"Menambahkan data pasien baru & booking treatment: {nm}",
                )
                messagebox.showinfo(
                    "Sukses",
                    f"Data pasien '{nm}' & Jadwal Booking Treatment sukses terekam!",
                    parent=win,
                )
                win.destroy()
                self.membangun_list_nama_awal()
            except Exception as ex:
                messagebox.showerror("Error Input", str(ex), parent=win)

        ctk.CTkButton(
            win,
            text="💾 SIMPAN PASIEN & BOOKING TREATMENT",
            fg_color="#f9b115",
            hover_color="#d99a0e",
            text_color="black",
            font=ctk.CTkFont(weight="bold"),
            command=simpan_baru,
        ).pack(pady=15, fill="x", padx=20)

    def trigger_edit_riwayat_dialog(self):
        if not self.auth.is_admin():
            return
        if not self.nama_aktif_detail:
            messagebox.showwarning(
                "Peringatan", "Silakan pilih nama pasien terlebih dahulu!"
            )
            return

        list_tanggal = ambil_list_tanggal_entri_nama(self.nama_aktif_detail)
        if not list_tanggal:
            messagebox.showwarning(
                "Data Kosong",
                "Tidak ditemukan riwayat tanggal entri untuk nama ini.",
            )
            return

        win_edit = ctk.CTkToplevel(self)
        win_edit.title("Sunting Database Pasien & Booking - BI Enterprise")
        win_edit.geometry("480x720")
        win_edit.lift()
        win_edit.attributes("-topmost", True)
        win_edit.grab_set()

        ctk.CTkLabel(
            win_edit,
            text="✏️ SUNTING RECORD DATA PASIEN & BOOKING",
            font=ctk.CTkFont(weight="bold", size=14),
        ).pack(pady=15)

        form = ctk.CTkScrollableFrame(win_edit, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=20, pady=5)

        ctk.CTkLabel(
            form,
            text="Pilih Tanggal Entri Data yang Akan Diubah:",
            font=ctk.CTkFont(size=11, weight="bold"),
        ).pack(anchor="w", pady=(5, 0))
        drop_tgl = ctk.CTkOptionMenu(form, values=list_tanggal)
        drop_tgl.pack(pady=5, fill="x")

        ctk.CTkLabel(
            form,
            text="Ubah Nama Pasien:",
            font=ctk.CTkFont(size=11, weight="bold"),
        ).pack(anchor="w", pady=(10, 0))
        e_nm = ctk.CTkEntry(form, placeholder_text="Nama baru...")
        e_nm.insert(0, self.nama_aktif_detail)
        e_nm.pack(fill="x", pady=5)

        ctk.CTkLabel(
            form,
            text="Ubah Golongan Darah:",
            font=ctk.CTkFont(size=11, weight="bold"),
        ).pack(anchor="w", pady=(10, 0))
        e_gl = ctk.CTkOptionMenu(
            form, values=["Tidak Tahu", "A", "B", "AB", "O"]
        )
        e_gl.pack(fill="x", pady=5)

        ctk.CTkLabel(
            form,
            text="Ubah Jabatan/Pekerjaan:",
            font=ctk.CTkFont(size=11, weight="bold"),
        ).pack(anchor="w", pady=(10, 0))
        e_jb = ctk.CTkEntry(form, placeholder_text="Contoh: Staff Keuangan")
        e_jb.pack(fill="x", pady=5)

        ctk.CTkLabel(
            form,
            text="Ubah Tanggal Lahir (Format: YYYY-MM-DD):",
            font=ctk.CTkFont(size=11, weight="bold"),
        ).pack(anchor="w", pady=(10, 0))
        e_dob = ctk.CTkEntry(form, placeholder_text="Contoh: 1996-07-01")
        if self.data_terakhir_aktif and len(self.data_terakhir_aktif) > 2:
            e_dob.insert(0, self.data_terakhir_aktif[2])
        e_dob.pack(fill="x", pady=5)

        ctk.CTkLabel(
            form,
            text="Ubah Tinggi Badan baru (cm):",
            font=ctk.CTkFont(size=11, weight="bold"),
        ).pack(anchor="w", pady=(10, 0))
        e_tg = ctk.CTkEntry(form, placeholder_text="Contoh: 168")
        if self.data_terakhir_aktif and len(self.data_terakhir_aktif) > 6:
            e_tg.insert(0, self.data_terakhir_aktif[6])
        e_tg.pack(fill="x", pady=5)

        ctk.CTkLabel(
            form,
            text="Ubah Berat Badan baru (kg):",
            font=ctk.CTkFont(size=11, weight="bold"),
        ).pack(anchor="w", pady=(10, 0))
        e_br = ctk.CTkEntry(form, placeholder_text="Contoh: 70")
        if self.data_terakhir_aktif and len(self.data_terakhir_aktif) > 7:
            e_br.insert(0, self.data_terakhir_aktif[7])
        e_br.pack(fill="x", pady=5)

        ctk.CTkLabel(
            form,
            text="Ubah Jenis Kulit:",
            font=ctk.CTkFont(size=11, weight="bold"),
        ).pack(anchor="w", pady=(10, 0))
        e_kulit = ctk.CTkOptionMenu(
            form, values=["Normal", "Berminyak", "Kering", "Kombinasi", "Sensitif"]
        )
        if self.data_terakhir_aktif and len(self.data_terakhir_aktif) > 15 and self.data_terakhir_aktif[15] in ["Normal", "Berminyak", "Kering", "Kombinasi", "Sensitif"]:
            e_kulit.set(self.data_terakhir_aktif[15])
        e_kulit.pack(fill="x", pady=5)

        ctk.CTkLabel(
            form,
            text="Ubah Keluhan Medis / Estetika:",
            font=ctk.CTkFont(size=11, weight="bold"),
        ).pack(anchor="w", pady=(10, 0))
        e_keluhan = ctk.CTkEntry(
            form, placeholder_text="Contoh: Jerawat / Sering Pusing"
        )
        if self.data_terakhir_aktif and len(self.data_terakhir_aktif) > 16:
            e_keluhan.insert(0, self.data_terakhir_aktif[16])
        e_keluhan.pack(fill="x", pady=5)

        ctk.CTkLabel(
            form,
            text="🗓️ Ubah Tanggal Booking Treatment (Format: YYYY-MM-DD):",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#00bcff",
        ).pack(anchor="w", pady=(10, 0))
        e_tgl_bk = ctk.CTkEntry(form, placeholder_text="YYYY-MM-DD")
        if self.data_terakhir_aktif and len(self.data_terakhir_aktif) > 17:
            e_tgl_bk.insert(0, self.data_terakhir_aktif[17])
        e_tgl_bk.pack(fill="x", pady=5)

        ctk.CTkLabel(
            form,
            text="⏰ Ubah Jam Booking Treatment (Format: HH:MM):",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#00bcff",
        ).pack(anchor="w", pady=(10, 0))
        e_jam_bk = ctk.CTkEntry(form, placeholder_text="HH:MM")
        if self.data_terakhir_aktif and len(self.data_terakhir_aktif) > 18:
            e_jam_bk.insert(0, self.data_terakhir_aktif[18])
        e_jam_bk.pack(fill="x", pady=5)

        ctk.CTkLabel(
            form,
            text="Ubah Catatan Dokter / Medis Baru:",
            font=ctk.CTkFont(size=11, weight="bold"),
        ).pack(anchor="w", pady=(10, 0))
        e_ct = ctk.CTkEntry(
            form, placeholder_text="Contoh: Tekanan darah normal"
        )
        if self.data_terakhir_aktif and len(self.data_terakhir_aktif) > 14:
            e_ct.insert(0, self.data_terakhir_aktif[14])
        e_ct.pack(fill="x", pady=5)

        def proses_update():
            try:
                tgl_sel = drop_tgl.get()
                nama_n = e_nm.get().strip() or self.nama_aktif_detail
                gl_n = e_gl.get()
                dob_n = e_dob.get().strip()

                if not dob_n:
                    raise ValueError(
                        "Tanggal lahir wajib diisi dengan format YYYY-MM-DD!"
                    )
                try:
                    datetime.strptime(dob_n, "%Y-%m-%d")
                except ValueError:
                    raise ValueError(
                        "Format tanggal salah! Harus YYYY-MM-DD (Contoh:"
                        " 1996-07-01)"
                    )

                tg_v = float(e_tg.get()) if e_tg.get() else None
                br_v = float(e_br.get()) if e_br.get() else None
                jb_n = e_jb.get().strip() or "-"
                ct_n = e_ct.get().strip() or "-"
                kulit_n = e_kulit.get()
                keluhan_n = e_keluhan.get().strip() or "-"
                tgl_bk_n = e_tgl_bk.get().strip() or "-"
                jam_bk_n = e_jam_bk.get().strip() or "-"

                if tg_v is None or br_v is None:
                    raise ValueError(
                        "Tinggi Badan & Berat Badan baru wajib diisi angka!"
                    )

                # HITUNG ULANG UMUR DAN BULAN BERDASARKAN TANGGAL LAHIR BARU
                tgl_lhr = datetime.strptime(dob_n, "%Y-%m-%d")
                h_ini = datetime.now()
                thn = (
                    h_ini.year
                    - tgl_lhr.year
                    - ((h_ini.month, h_ini.day) < (tgl_lhr.month, tgl_lhr.day))
                )
                bln = (h_ini.year - tgl_lhr.year) * 12 + (
                    h_ini.month - tgl_lhr.month
                )
                if h_ini.day < tgl_lhr.day:
                    bln -= 1

                goldar_db = "-" if gl_n == "Tidak Tahu" else gl_n
                
                # BUAT OBJEK PERSON BARU UNTUK KALKULASI OTOMATIS (BMI, Gizi, dll)
                p = Person(
                    nama=nama_n,
                    tanggal_lahir=dob_n,
                    umur_tahun=max(0, thn),
                    usia_bulan=max(0, bln),
                    tinggi_badan=tg_v,
                    berat_aktual=br_v,
                    jabatan=jb_n,
                    golongan_darah=goldar_db,
                )
                rep, bmi, st, idl, klr = hitung_berat_ideal(p)

                # PANGGIL FUNGSI EDIT DATABASE CSV DENGAN METRIKS TERBARU
                edit_baris_database_csv(
                    tgl_sel,
                    self.nama_aktif_detail,
                    nama_n,
                    goldar_db,
                    dob_n,
                    tg_v,
                    br_v,
                    jb_n,
                    ct_n,
                    jenis_kulit=kulit_n,
                    keluhan_medis=keluhan_n,
                    tgl_booking=tgl_bk_n,
                    jam_booking=jam_bk_n,
                )
                
                catat_log(
                    self.auth.current_user,
                    "EDIT DATA PASIEN",
                    f"Mengubah riwayat & kalkulasi medis {self.nama_aktif_detail} tanggal {tgl_sel}",
                )
                messagebox.showinfo(
                    "Sukses",
                    "Data riwayat pasien, BMI, dan status gizi sukses diperbarui!",
                    parent=win_edit,
                )
                win_edit.destroy()

                self.membangun_list_nama_awal()
                self.on_nama_karyawan_diklik(nama_n)
            except Exception as ex:
                messagebox.showerror("Error Edit", str(ex), parent=win_edit)

        ctk.CTkButton(
            win_edit,
            text="🔄 UPDATE DATA & KALKULASI OTOMATIS",
            fg_color="#a1785c",
            hover_color="#866147",
            text_color="white",
            font=ctk.CTkFont(weight="bold"),
            command=proses_update,
        ).pack(pady=15, fill="x", padx=20)

    def eksekusi_hapus_total_nama(self):
        if not self.auth.is_admin():
            return
        if not self.nama_aktif_detail:
            return
        if messagebox.askyesno(
            "Hapus Permanen Total",
            "Apakah Anda yakin ingin menghapus SELURUH rekam medis historis"
            f" milik '{self.nama_aktif_detail.upper()}'?",
        ):
            hapus_seluruh_data_nama_dari_csv(self.nama_aktif_detail)
            catat_log(
                self.auth.current_user,
                "HAPUS DATA PASIEN",
                f"Menghapus seluruh histori pasien: {self.nama_aktif_detail}",
            )
            messagebox.showinfo(
                "Terhapus",
                f"Database pasien atas nama '{self.nama_aktif_detail}' bersih"
                " tereliminasi.",
            )
            self.nama_aktif_detail = None
            self.buka_menu_grafik()

    def eksekusi_bulk_import_dashboard(self):
        if not self.auth.is_admin():
            return
        file_terpilih = filedialog.askopenfilename(
            title="Pilih File CSV", filetypes=[("CSV Files", "*.csv")]
        )
        if not file_terpilih:
            return
        try:
            data_list, statistik = proses_bulk_import_csv(file_terpilih)
            if statistik:
                catat_log(
                    self.auth.current_user,
                    "BULK IMPORT PASIEN",
                    f"Mengimpor {statistik['total_orang']} data dari"
                    f" {Path(file_terpilih).name}",
                )
                messagebox.showinfo(
                    "Bulk Berhasil",
                    f"Sukses mengimpor {statistik['total_orang']} data baru ke"
                    " database!",
                )
            else:
                messagebox.showinfo(
                    "Selesai", "Proses selesai, tidak ada data baru."
                )
            self.membangun_list_nama_awal()
            self.hitung_ulang_dashboard_grup_dinamis()
        except Exception as e:
            messagebox.showerror("Error Bulk", str(e))

    def eksekusi_simpan_sebagai_dialog(self, IsKelompok: bool):
        if not self.laporan_aktif_teks:
            messagebox.showwarning(
                "Data Empty", "Tidak ada narasi teks medis/laporan untuk disimpan."
            )
            return

        tipe_file_opsi = [
            ("Laporan Berkas Resmi (*.pdf)", "*.pdf"),
            ("Microsoft Excel Sheet (*.xlsx)", "*.xlsx"),
            ("Comma Separated Values (*.csv)", "*.csv"),
            ("Word Document Text (*.doc)", "*.doc"),
            ("Plain Text Notepad (*.txt)", "*.txt"),
        ]

        path_simpan = filedialog.asksaveasfilename(
            title="💾 Simpan Laporan Berkas Klinis / Keuangan / Stok",
            defaultextension=".pdf",
            filetypes=tipe_file_opsi,
        )

        if not path_simpan:
            return

        try:
            rows_data_aktif = (
                self.current_filtered_rows if IsKelompok else None
            )
            eksport_dokumen_multi_format(
                path_simpan,
                self.laporan_aktif_teks,
                IsKelompok,
                rows_data_aktif,
            )
            catat_log(
                self.auth.current_user,
                "EKSPORT LAPORAN",
                f"Mengekspor berkas ke {Path(path_simpan).name}",
            )
            messagebox.showinfo(
                "Eksport Berhasil",
                f"Berkas sukses disimpan sebagai file:"
                f" {Path(path_simpan).name}\n\n100% Aman dibuka di"
                " Word/Excel/Browser!",
            )
        except Exception as e:
            messagebox.showerror(
                "Gagal Menyimpan", f"Gagal mengekspor berkas file: {e}"
            )

    def buka_admin_user_manager(self):
        if not self.auth.is_admin():
            messagebox.showerror("Akses Ditolak", "Fitur ini khusus untuk Administrator!")
            return
            
        self.sembunyi_kan_semua_frame()
        self.konten_user_manager_frame.grid(
            row=0, column=1, padx=15, pady=15, sticky="nsew"
        )
        for widget in self.konten_user_manager_frame.winfo_children():
            widget.destroy()

        # Layout 2 Kolom Standar
        (
            self.entry_cari_user,
            self.scroll_daftar_user,
            btn_tambah,
            self.btn_user_hapus,
            self.btn_user_reset,
            btn_dialog,
            btn_chart,
            btn_ai,
            btn_refresh,
            layar_container,
        ) = self._buat_layout_workspace_standar(
            self.konten_user_manager_frame, "Kelola Akun Pengguna"
        )

        # Konfigurasi tombol aksi atas
        btn_tambah.configure(text="➕ Buat User", command=self._dialog_tambah_user_sistem)
        self.btn_user_hapus.configure(text="🗑️ Hapus User", state="disabled", command=self._eksekusi_hapus_user_pilih)
        self.btn_user_reset.configure(text="🔑 Reset Pass", state="disabled", command=self._dialog_reset_password_pilih)
        btn_dialog.configure(text="🖥️ Dialog Panel", command=lambda: UserManagerDialog(parent=self, auth_manager=self.auth))
        btn_chart.configure(text="📊 Statistik", state="disabled")
        btn_ai.configure(text="🤖 AI Info", command=self.buka_nlq_chat)
        btn_refresh.configure(text="🔄 Refresh", command=self.buka_admin_user_manager)

        self.user_aktif_pilih = None
        self.tombol_user_widgets = {}

        # Refresh data user dari file json
        if hasattr(self.auth, "_load_users"):
            self.auth.users = self.auth._load_users()

        users_items = []
        if isinstance(self.auth.users, dict):
            for uname, uinfo in self.auth.users.items():
                role = uinfo.get("role", "user") if isinstance(uinfo, dict) else "user"
                users_items.append((uname, role))
        elif isinstance(self.auth.users, list):
            for u in self.auth.users:
                if isinstance(u, dict):
                    users_items.append((u.get("username", "user"), u.get("role", "user")))
                else:
                    users_items.append((str(u), "user"))

        for widget in self.scroll_daftar_user.winfo_children():
            widget.destroy()

        txt_info = "👥 REKAPITULASI AKUN PENGGUNA TERDAFTAR DI SISTEM:\n"
        txt_info += f"{'='*60}\n"
        txt_info += f"Total Akun Terdaftar: {len(users_items)} Pengguna\n"
        txt_info += f"Pengguna Aktif Saat Ini: {self.auth.current_user.upper()} [ADMINISTRATOR]\n"
        txt_info += f"{'='*60}\n\n"

        for i, (uname, urole) in enumerate(users_items, 1):
            badge = "ADMINISTRATOR" if urole.lower() == "admin" else "USER BIASA"
            btn_user = ctk.CTkButton(
                self.scroll_daftar_user,
                text=f"👤 {uname.upper()}\n[{badge}]",
                anchor="w",
                height=45,
                fg_color="gray25",
                command=lambda usr=uname, rl=urole: self._set_user_pilih(usr, rl)
            )
            btn_user.pack(fill="x", pady=3, padx=2)
            self.tombol_user_widgets[uname] = btn_user

            txt_info += (
                f"[{i}] Username      : {uname}\n"
                f"    Role          : {badge}\n"
                f"    Status Akses  : Terverifikasi (SHA-256 Secured)\n\n"
            )

        self.box_user_detail = ctk.CTkTextbox(
            layar_container,
            height=300,
            font=("Courier New", 12),
            fg_color="#050505",
            text_color="#38bdf8",
        )
        self.box_user_detail.pack(fill="both", expand=True, padx=10, pady=10)
        self.box_user_detail.insert("1.0", txt_info)
        self.box_user_detail.configure(state="disabled")
        self.laporan_aktif_teks = txt_info

        self.entry_cari_user.bind("<KeyRelease>", self._filter_user_realtime)

    def _filter_user_realtime(self, event):
        txt = self.entry_cari_user.get().strip().lower()
        for uname, btn in self.tombol_user_widgets.items():
            if txt in uname.lower():
                btn.pack(fill="x", pady=3, padx=2)
            else:
                btn.pack_forget()

    def _set_user_pilih(self, username, role):
        self.user_aktif_pilih = username
        for uname, btn in self.tombol_user_widgets.items():
            btn.configure(fg_color="#2680c2" if uname == username else "gray25")

        self.btn_user_hapus.configure(state="normal")
        self.btn_user_reset.configure(state="normal")

        # Update tampilan box kanan dengan detail user yang dipilih
        badge = "ADMINISTRATOR" if role.lower() == "admin" else "USER BIASA"
        teks = (
            f"👤 INFORMASI DETAIL PENGGUNA TERPILIH:\n"
            f"{'='*60}\n"
            f"• Username       : {username.upper()}\n"
            f"• Tingkat Akses  : {badge}\n"
            f"• Keamanan       : Enkripsi Sandi SHA-256 Aktif\n"
            f"• Status Akun    : Aktif Dalam Sistem\n"
            f"{'='*60}\n\n"
            f"Pilihan Tindakan yang Tersedia:\n"
            f"1. ➕ Buat User: Tambah akun admin atau user biasa baru\n"
            f"2. 🔑 Reset Pass: Ganti kata sandi akun '{username}'\n"
            f"3. 🗑️ Hapus User: Hapus akun '{username}' dari sistem database"
        )
        self.box_user_detail.configure(state="normal")
        self.box_user_detail.delete("1.0", "end")
        self.box_user_detail.insert("1.0", teks)
        self.box_user_detail.configure(state="disabled")

    def _eksekusi_hapus_user_pilih(self):
        if not self.user_aktif_pilih:
            messagebox.showwarning("Peringatan", "Silakan klik salah satu akun pengguna terlebih dahulu!")
            return
        if self.user_aktif_pilih == self.auth.current_user:
            messagebox.showerror("Ditolak", "Anda tidak dapat menghapus akun yang sedang aktif digunakan login saat ini!")
            return
        konfirmasi = messagebox.askyesno(
            "Konfirmasi Hapus",
            f"Apakah Anda yakin ingin menghapus akun pengguna '{self.user_aktif_pilih}' dari sistem?"
        )
        if not konfirmasi:
            return
        sukses, pesan = self.auth.hapus_user(self.user_aktif_pilih)
        if sukses:
            catat_log(self.auth.current_user, "HAPUS USER", f"Menghapus user: {self.user_aktif_pilih}")
            messagebox.showinfo("Sukses", pesan)
            self.buka_admin_user_manager()
        else:
            messagebox.showerror("Gagal", pesan)

    def _dialog_reset_password_pilih(self):
        if not self.user_aktif_pilih:
            messagebox.showwarning("Peringatan", "Silakan klik salah satu akun pengguna terlebih dahulu!")
            return
        win = ctk.CTkToplevel(self)
        win.title("Reset Password User")
        win.geometry("380x240")
        win.lift()
        win.attributes("-topmost", True)
        win.grab_set()

        ctk.CTkLabel(win, text=f"🔑 RESET PASSWORD: {self.user_aktif_pilih.upper()}", font=ctk.CTkFont(weight="bold", size=13)).pack(pady=15)
        e_p = ctk.CTkEntry(win, placeholder_text="Password Baru", show="*")
        e_p.pack(fill="x", padx=25, pady=8)

        def proses_reset():
            p = e_p.get().strip()
            if not p:
                messagebox.showwarning("Peringatan", "Password baru tidak boleh kosong!", parent=win)
                return
            sukses, pesan = self.auth.reset_password(self.user_aktif_pilih, p)
            if sukses:
                catat_log(self.auth.current_user, "RESET PASSWORD", f"Reset password user: {self.user_aktif_pilih}")
                messagebox.showinfo("Sukses", pesan, parent=win)
                win.destroy()
                self.buka_admin_user_manager()
            else:
                messagebox.showerror("Gagal", pesan, parent=win)

        ctk.CTkButton(win, text="Simpan Password Baru", fg_color="#2eb85c", command=proses_reset).pack(pady=15, fill="x", padx=25)

    def _dialog_tambah_user_sistem(self):
        win = ctk.CTkToplevel(self)
        win.title("Tambah User Baru")
        win.geometry("380x320")
        win.lift()
        win.attributes("-topmost", True)
        win.grab_set()

        ctk.CTkLabel(win, text="➕ BUAT AKUN BARU", font=ctk.CTkFont(weight="bold", size=13)).pack(pady=15)
        e_u = ctk.CTkEntry(win, placeholder_text="Username")
        e_u.pack(fill="x", padx=25, pady=5)
        e_p = ctk.CTkEntry(win, placeholder_text="Password", show="*")
        e_p.pack(fill="x", padx=25, pady=5)
        
        role_var = ctk.CTkOptionMenu(win, values=["user", "admin"])
        role_var.pack(fill="x", padx=25, pady=5)

        def save_usr():
            u = e_u.get().strip()
            p = e_p.get().strip()
            r = role_var.get()
            if u and p:
                sukses, pesan = self.auth.tambah_user(u, p, r)
                if sukses:
                    catat_log(self.auth.current_user, "TAMBAH USER", f"Menambahkan user baru: {u} [{r}]")
                    messagebox.showinfo("Sukses", pesan, parent=win)
                    win.destroy()
                    self.buka_admin_user_manager()
                else:
                    messagebox.showerror("Gagal", pesan, parent=win)
            else:
                messagebox.showwarning("Peringatan", "Username dan password wajib diisi!", parent=win)

        ctk.CTkButton(win, text="Simpan Akun", fg_color="#2eb85c", command=save_usr).pack(pady=20, fill="x", padx=25)

    def buka_audit_log_viewer(self):
        if not self.auth.is_admin():
            messagebox.showerror("Akses Ditolak", "Fitur ini khusus untuk Administrator!")
            return
            
        self.sembunyi_kan_semua_frame()
        self.konten_audit_frame.grid(
            row=0, column=1, padx=15, pady=15, sticky="nsew"
        )
        for widget in self.konten_audit_frame.winfo_children():
            widget.destroy()

        # Layout 2 Kolom Standar
        (
            self.entry_cari_audit,
            self.scroll_daftar_audit,
            btn_refresh,
            btn_hapus,
            btn_dialog,
            btn_target,
            btn_chart,
            btn_ai,
            btn_ekspor,
            layar_container,
        ) = self._buat_layout_workspace_standar(
            self.konten_audit_frame, "Audit Log Sistem"
        )

        # Tombol Atas Audit Log
        btn_refresh.configure(text="📜 Refresh", command=self.buka_audit_log_viewer)
        btn_hapus.configure(text="🗑️ Hapus Log", state="disabled")
        btn_dialog.configure(text="🖥️ Dialog Popup", command=lambda: AuditLogDialog(parent=self))
        btn_target.configure(text="📊 Total", state="disabled")
        btn_chart.configure(text="📈 Grafik", state="disabled")
        btn_ai.configure(text="🤖 Analisis AI", command=self.buka_nlq_chat)
        btn_ekspor.configure(text="💾 Ekspor Log", command=self._ekspor_audit_log_teks)

        for widget in self.scroll_daftar_audit.winfo_children():
            widget.destroy()

        self.semua_log_entries = baca_seluruh_log()
        self.tombol_audit_widgets = []

        log_teks = "📜 REKAPITULASI LOG AKTIVITAS & AUDIT KEAMANAN SISTEM:\n"
        log_teks += f"{'='*75}\n"
        log_teks += f"Total Aktivitas Tercatat: {len(self.semua_log_entries)} Entri\n"
        log_teks += f"Status File Log: AKTIF & TERINTEGRASI ({LOG_FILE_PATH.name})\n"
        log_teks += f"{'='*75}\n\n"

        if not self.semua_log_entries:
            log_teks += "Belum ada aktivitas tercatat di file log sistem.\n"
            ctk.CTkLabel(self.scroll_daftar_audit, text="Log masih kosong.", text_color="gray").pack(pady=20)
        else:
            # Urutkan log terbaru di paling atas
            log_terbalik = list(reversed(self.semua_log_entries))
            for raw_line in log_terbalik:
                log_teks += f"• {raw_line}\n"
                
                parts = [p.strip() for p in raw_line.split("|")]
                waktu_log = parts[0] if len(parts) > 0 else "Waktu"
                user_log = parts[1] if len(parts) > 1 else ""
                aksi_log = parts[2] if len(parts) > 2 else "Aktivitas"

                color_card = "#1e293b"
                if "LOGIN" in aksi_log: color_card = "#1e3a5f"
                elif "LOGOUT" in aksi_log: color_card = "#2d2a3e"
                elif "HAPUS" in aksi_log: color_card = "#4a1d24"
                elif "TAMBAH" in aksi_log: color_card = "#1b3a2b"

                card = ctk.CTkFrame(self.scroll_daftar_audit, fg_color=color_card)
                card.pack(fill="x", pady=2, padx=2)
                ctk.CTkLabel(
                    card,
                    text=f"{waktu_log}\n{aksi_log} | {user_log}",
                    font=ctk.CTkFont(size=10, weight="bold"),
                    justify="left",
                    anchor="w"
                ).pack(anchor="w", padx=8, pady=4)
                self.tombol_audit_widgets.append((raw_line, card))

        box = ctk.CTkTextbox(
            layar_container,
            height=300,
            font=("Courier New", 11),
            fg_color="#050505",
            text_color="#2eb85c",
        )
        box.pack(fill="both", expand=True, padx=10, pady=10)
        box.insert("1.0", log_teks)
        box.configure(state="disabled")
        self.laporan_aktif_teks = log_teks

        self.entry_cari_audit.bind("<KeyRelease>", self._filter_audit_realtime)

    def _filter_audit_realtime(self, event):
        txt = self.entry_cari_audit.get().strip().lower()
        for raw_line, card in self.tombol_audit_widgets:
            if txt in raw_line.lower():
                card.pack(fill="x", pady=2, padx=2)
            else:
                card.pack_forget()

    def _ekspor_audit_log_teks(self):
        if not self.laporan_aktif_teks:
            messagebox.showwarning("Peringatan", "Tidak ada data log untuk diekspor!")
            return
        path_simpan = filedialog.asksaveasfilename(
            title="Simpan Berkas Log Sistem",
            defaultextension=".txt",
            filetypes=[("Text File (*.txt)", "*.txt"), ("Log File (*.log)", "*.log"), ("All Files (*.*)", "*.*")],
            initialfile=f"system_audit_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        )
        if not path_simpan:
            return
        try:
            with open(path_simpan, "w", encoding="utf-8") as f:
                f.write(self.laporan_aktif_teks)
            messagebox.showinfo("Sukses", f"Audit log berhasil diekspor ke:\n{Path(path_simpan).name}")
        except Exception as e:
            messagebox.showerror("Error", f"Gagal mengekspor file log: {e}")

    def terapkan_hak_akses_role(self):
        if not self.auth.is_admin():
            # Sembunyikan tombol tambah, hapus, edit, dan bulk import dari tampilan non-admin
            if hasattr(self, "btn_act_tambah") and self.btn_act_tambah:
                try:
                    self.btn_act_tambah.grid_remove()
                except Exception:
                    self.btn_act_tambah.pack_forget()
                    
            if hasattr(self, "btn_act_hapus") and self.btn_act_hapus:
                try:
                    self.btn_act_hapus.grid_remove()
                except Exception:
                    self.btn_act_hapus.pack_forget()
                    
            if hasattr(self, "btn_act_edit") and self.btn_act_edit:
                try:
                    self.btn_act_edit.grid_remove()
                except Exception:
                    self.btn_act_edit.pack_forget()
                    
            if hasattr(self, "btn_bulk_import") and self.btn_bulk_import:
                try:
                    self.btn_bulk_import.grid_remove()
                except Exception:
                    self.btn_bulk_import.pack_forget()

    def eksekusi_logout(self):
        if messagebox.askyesno(
            "Logout", "Apakah Anda yakin ingin keluar dari sistem?"
        ):
            catat_log(
                self.auth.current_user,
                "LOGOUT",
                "User telah keluar dari aplikasi",
            )
            self.auth.logout()
            self.withdraw()
            self.buka_dialog_login()


if __name__ == "__main__":
    app = AppBBIdeal()
    app.mainloop()