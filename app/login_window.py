import customtkinter as ctk

class LoginDialog(ctk.CTkToplevel):
    def __init__(self, parent, auth_manager, on_login_success):
        super().__init__(parent)
        self.auth_manager = auth_manager
        self.on_login_success = on_login_success

        self.title("Smart BI - Login System")
        self.geometry("380x420")
        self.resizable(False, False)

        self.attributes("-topmost", True)
        self.grab_set()

        self._build_ui()

    def _build_ui(self):
        ctk.CTkLabel(self, text="🔐 SMART BI ENTERPRISE", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=(30, 5))
        ctk.CTkLabel(self, text="Silakan login untuk mengakses sistem", font=ctk.CTkFont(size=11), text_color="gray").pack(pady=(0, 20))

        self.user_entry = ctk.CTkEntry(self, placeholder_text="Username (admin / user)", width=280, height=40)
        self.user_entry.pack(pady=8)

        self.pass_entry = ctk.CTkEntry(self, placeholder_text="Password", show="*", width=280, height=40)
        self.pass_entry.pack(pady=8)

        self.status_label = ctk.CTkLabel(self, text="", font=ctk.CTkFont(size=12), text_color="red")
        self.status_label.pack(pady=5)

        btn_login = ctk.CTkButton(self, text="Masuk ke Sistem", fg_color="#2680c2", width=280, height=40, font=ctk.CTkFont(size=13, weight="bold"), command=self._handle_login)
        btn_login.pack(pady=15)

    def _handle_login(self):
        username = self.user_entry.get().strip()
        password = self.pass_entry.get().strip()

        if not username or not password:
            self.status_label.configure(text="Username dan Password wajib diisi!", text_color="red")
            return

        success, message = self.auth_manager.login(username, password)
        if success:
            self.status_label.configure(text=message, text_color="green")
            self.after(500, self._on_success)
        else:
            self.status_label.configure(text=message, text_color="red")

    def _on_success(self):
        self.grab_release()
        self.destroy()
        self.on_login_success()