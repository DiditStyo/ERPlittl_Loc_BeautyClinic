import customtkinter as ctk
from tkinter import messagebox

class UserManagerDialog(ctk.CTkToplevel):
    def __init__(self, parent, auth_manager):
        super().__init__(parent)
        self.auth = auth_manager

        self.title("⚙️ Admin Panel - Manajemen Pengguna System")
        self.geometry("520x620")
        self.resizable(False, False)

        self.lift()
        self.attributes("-topmost", True)
        self.grab_set()

        self._build_ui()

    def _build_ui(self):
        ctk.CTkLabel(self, text="🔑 CONTROL PANEL MANAJEMEN AKUN", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(15, 5))

        # --- PANEL NIK / LIST AKUN ---
        list_frame = ctk.CTkFrame(self)
        list_frame.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(list_frame, text="Daftar Pengguna Terdaftar:", font=ctk.CTkFont(size=11, weight="bold")).pack(anchor="w", padx=10, pady=(5, 0))

        self.scroll_users = ctk.CTkScrollableFrame(list_frame, height=140)
        self.scroll_users.pack(fill="x", padx=10, pady=5)

        self.muat_daftar_user()

        # --- TABVIEW KONTROL AKSI ---
        self.tabview = ctk.CTkTabview(self)
        self.tabview.pack(fill="both", expand=True, padx=20, pady=(0, 15))

        self.tab_tambah = self.tabview.add("➕ Tambah Akun")
        self.tab_edit = self.tabview.add("✏️ Edit Role / Reset")
        self.tab_hapus = self.tabview.add("🗑️ Hapus Akun")

        self._build_tab_tambah()
        self._build_tab_edit()
        self._build_tab_hapus()

    def muat_daftar_user(self):
        for widget in self.scroll_users.winfo_children():
            widget.destroy()

        for uname, info in self.auth.users.items():
            role = info.get("role", "user").upper()
            color = "#2eb85c" if role == "ADMIN" else "#f9b115"
            
            row = ctk.CTkFrame(self.scroll_users, fg_color="transparent")
            row.pack(fill="x", pady=2)
            ctk.CTkLabel(row, text=f"👤 {uname}", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=5)
            ctk.CTkLabel(row, text=f"[{role}]", text_color=color, font=ctk.CTkFont(size=11, weight="bold")).pack(side="right", padx=5)

    def _build_tab_tambah(self):
        ctk.CTkLabel(self.tab_tambah, text="Username Baru:").pack(anchor="w", pady=(5,0))
        e_uname = ctk.CTkEntry(self.tab_tambah, placeholder_text="Contoh: dokter_budi")
        e_uname.pack(fill="x", pady=5)

        ctk.CTkLabel(self.tab_tambah, text="Password Baru:").pack(anchor="w", pady=(5,0))
        e_pass = ctk.CTkEntry(self.tab_tambah, show="*")
        e_pass.pack(fill="x", pady=5)

        ctk.CTkLabel(self.tab_tambah, text="Akses Role:").pack(anchor="w", pady=(5,0))
        e_role = ctk.CTkOptionMenu(self.tab_tambah, values=["user", "admin"])
        e_role.pack(fill="x", pady=5)

        def eksekusi_tambah():
            u, p, r = e_uname.get().strip(), e_pass.get().strip(), e_role.get()
            if not u or not p:
                messagebox.showerror("Error", "Username & Password wajib diisi!", parent=self)
                return
            sukses, msg = self.auth.tambah_user(u, p, r)
            if sukses:
                messagebox.showinfo("Sukses", msg, parent=self)
                e_uname.delete(0, 'end')
                e_pass.delete(0, 'end')
                self.muat_daftar_user()
            else:
                messagebox.showerror("Gagal", msg, parent=self)

        ctk.CTkButton(self.tab_tambah, text="💾 BUAT AKUN BARU", fg_color="#2eb85c", hover_color="#228b44", font=ctk.CTkFont(weight="bold"), command=eksekusi_tambah).pack(pady=15, fill="x")

    def _build_tab_edit(self):
        ctk.CTkLabel(self.tab_edit, text="Pilih Username target:").pack(anchor="w", pady=(5,0))
        usernames = list(self.auth.users.keys())
        drop_user = ctk.CTkOptionMenu(self.tab_edit, values=usernames if usernames else ["-"])
        drop_user.pack(fill="x", pady=5)

        ctk.CTkLabel(self.tab_edit, text="Ubah Akses Role Baru:").pack(anchor="w", pady=(5,0))
        e_role = ctk.CTkOptionMenu(self.tab_edit, values=["user", "admin"])
        e_role.pack(fill="x", pady=5)

        ctk.CTkLabel(self.tab_edit, text="Reset Password Baru (Opsional):").pack(anchor="w", pady=(5,0))
        e_pass = ctk.CTkEntry(self.tab_edit, placeholder_text="Kosongkan jika tidak ubah password", show="*")
        e_pass.pack(fill="x", pady=5)

        def eksekusi_update():
            target = drop_user.get()
            new_role = e_role.get()
            new_pass = e_pass.get().strip()

            if target not in self.auth.users:
                messagebox.showerror("Error", "Pilih username valid!", parent=self)
                return

            self.auth.edit_user_role(target, new_role)
            if new_pass:
                self.auth.reset_password(target, new_pass)

            messagebox.showinfo("Sukses", f"Data akun '{target}' berhasil diperbarui!", parent=self)
            e_pass.delete(0, 'end')
            self.muat_daftar_user()

        ctk.CTkButton(self.tab_edit, text="🔄 SIMPAN PERUBAHAN", fg_color="#f9b115", hover_color="#d99a0e", text_color="black", font=ctk.CTkFont(weight="bold"), command=eksekusi_update).pack(pady=15, fill="x")

    def _build_tab_hapus(self):
        ctk.CTkLabel(self.tab_hapus, text="Pilih Akun yang Akan Dihapus:").pack(anchor="w", pady=(5,0))
        usernames = list(self.auth.users.keys())
        drop_user = ctk.CTkOptionMenu(self.tab_hapus, values=usernames if usernames else ["-"])
        drop_user.pack(fill="x", pady=5)

        def eksekusi_hapus():
            target = drop_user.get()
            if messagebox.askyesno("Konfirmasi Hapus", f"Apakah Anda yakin ingin menghapus akun '{target}'?", parent=self):
                sukses, msg = self.auth.hapus_user(target)
                if sukses:
                    messagebox.showinfo("Sukses", msg, parent=self)
                    usernames_new = list(self.auth.users.keys())
                    drop_user.configure(values=usernames_new if usernames_new else ["-"])
                    self.muat_daftar_user()
                else:
                    messagebox.showerror("Gagal", msg, parent=self)

        ctk.CTkButton(self.tab_hapus, text="🗑️ HAPUS AKUN PERMANEN", fg_color="#d32f2f", hover_color="#b71c1c", font=ctk.CTkFont(weight="bold"), command=eksekusi_hapus).pack(pady=15, fill="x")