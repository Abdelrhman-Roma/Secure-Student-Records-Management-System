
import customtkinter as ctk
from tkinter import messagebox

from ..services import authenticate, AuthenticationError


class LoginForm(ctk.CTkFrame):

    def __init__(self, root, on_login, on_guest=None):
        super().__init__(root, fg_color="#0B1220")

        self.root = root
        self.on_login = on_login
        self.on_guest = on_guest

        self.root.title("SRMS | Secure Login")
        self.root.geometry("1000x600")
        self.root.minsize(850, 520)

        self.pack(fill="both", expand=True)

        self.build_ui()

    def build_ui(self):

        # Left branding panel
        left = ctk.CTkFrame(
            self,
            width=430,
            corner_radius=0,
            fg_color="#14243C"
        )
        left.pack(side="left", fill="both")
        left.pack_propagate(False)

        branding = ctk.CTkFrame(
            left,
            fg_color="transparent"
        )
        branding.place(
            relx=0.5,
            rely=0.45,
            anchor="center"
        )

        ctk.CTkLabel(
            branding,
            text="SRMS",
            font=("Segoe UI", 54, "bold"),
            text_color="#60A5FA"
        ).pack(pady=15)

        ctk.CTkLabel(
            branding,
            text="Secure Student Records\nManagement System",
            font=("Segoe UI", 22, "bold"),
            text_color="#F8FAFC"
        ).pack(pady=10)

        ctk.CTkLabel(
            branding,
            text="Privacy. Integrity. Security.",
            font=("Segoe UI", 15),
            text_color="#94A3B8"
        ).pack(pady=15)

        ctk.CTkLabel(
            left,
            text="DATABASE SECURITY PROJECT",
            font=("Segoe UI", 12),
            text_color="#64748B"
        ).pack(side="bottom", pady=25)

        # Right login panel
        right = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        right.pack(
            side="right",
            fill="both",
            expand=True
        )

        form = ctk.CTkFrame(
            right,
            fg_color="transparent"
        )
        form.place(
            relx=0.5,
            rely=0.5,
            anchor="center"
        )

        ctk.CTkLabel(
            form,
            text="Welcome back",
            font=("Segoe UI", 34, "bold"),
            text_color="#F8FAFC"
        ).pack(anchor="w")

        ctk.CTkLabel(
            form,
            text="Sign in to your secure workspace.",
            font=("Segoe UI", 15),
            text_color="#94A3B8"
        ).pack(anchor="w", pady=(5, 30))

        ctk.CTkLabel(
            form,
            text="Username",
            font=("Segoe UI", 14),
            text_color="#CBD5E1"
        ).pack(anchor="w")

        self.username_entry = ctk.CTkEntry(
            form,
            width=340,
            height=46,
            placeholder_text="Enter your username",
            fg_color="#1E293B",
            border_color="#334155"
        )
        self.username_entry.pack(pady=(5, 18))

        ctk.CTkLabel(
            form,
            text="Password",
            font=("Segoe UI", 14),
            text_color="#CBD5E1"
        ).pack(anchor="w")

        self.password_entry = ctk.CTkEntry(
            form,
            width=340,
            height=46,
            placeholder_text="Enter your password",
            show="*",
            fg_color="#1E293B",
            border_color="#334155"
        )
        self.password_entry.pack(pady=(5, 12))

        self.show_password = ctk.CTkCheckBox(
            form,
            text="Show password",
            command=self.toggle_password
        )
        self.show_password.pack(anchor="w")

        self.login_button = ctk.CTkButton(
            form,
            text="Secure Sign In",
            width=340,
            height=48,
            font=("Segoe UI", 16, "bold"),
            fg_color="#2563EB",
            hover_color="#1D4ED8",
            command=self.login
        )
        self.login_button.pack(pady=(25, 10))
        if self.on_guest is not None:
            ctk.CTkButton(
                form,
                text="Continue as Guest",
                width=340,
                height=42,
                font=("Segoe UI", 14),
                fg_color="transparent",
                border_width=1,
                border_color="#475569",
                hover_color="#1E293B",
                command=self.on_guest
            ).pack(pady=(0, 10))

        self.status_label = ctk.CTkLabel(
            form,
            text="Authorized access only",
            text_color="#94A3B8"
        )
        self.status_label.pack()

        self.username_entry.bind(
            "<Return>", lambda event: self.login()
        )

        self.password_entry.bind(
            "<Return>", lambda event: self.login()
        )

        self.username_entry.focus_set()

    def toggle_password(self):

        if self.show_password.get():
            self.password_entry.configure(show="")
        else:
            self.password_entry.configure(show="*")

    def login(self):

        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        self.login_button.configure(state="disabled")

        self.status_label.configure(
            text="Authenticating...",
            text_color="#94A3B8"
        )

        try:
            session = authenticate(username, password)

        except AuthenticationError as error:
            self.status_label.configure(
                text=str(error),
                text_color="#F87171"
            )
            self.password_entry.delete(0, "end")
            self.password_entry.focus_set()

        except Exception:
            messagebox.showerror(
                "Connection Error",
                "Unable to complete login. Please try again."
            )

        else:
            self.password_entry.delete(0, "end")
            self.on_login(session)

        finally:
            if self.winfo_exists():
                self.login_button.configure(state="normal")
