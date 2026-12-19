
import customtkinter as ctk
from tkinter import messagebox

from .forms.login import LoginForm
from .forms.admin import AdminForm
from .forms.ta import TAForm
from PythonApp.forms.student import StudentForm
from PythonApp.forms.instructor import InstructorForm
from PythonApp.forms.guest import GuestForm

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class SRMSApp:

    def __init__(self):
        self.root = ctk.CTk()
        self.session = None
        self.show_login()

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def show_login(self):
        self.session = None
        self.clear_window()

        LoginForm(
            self.root,
            on_login=self.handle_login,
            on_guest=self.show_guest
        )
    def show_guest(self):
        self.session = None
        self.clear_window()

        GuestForm(
            self.root,
            on_logout=self.show_login
        )
    def handle_login(self, session):
        self.session = session

        messagebox.showinfo(
        "Authentication Successful",
        f"Welcome, {session.username}!\n"
        f"Your role: {session.role}\n"
        f"Security Clearance: {session.clearance}"
)
        if session.role == "Admin":
            self.clear_window()
            AdminForm(
                self.root,
                session=self.session,
                on_logout=self.show_login
            )

        elif session.role == "TA":
            self.clear_window()
            TAForm(
                self.root,
                session=self.session,
                on_logout=self.show_login
            )

        elif session.role == "Student":
            self.clear_window()
            StudentForm(
                self.root,
                session=self.session,
                on_logout=self.show_login
            )

        elif session.role == "Instructor":
            self.clear_window()
            InstructorForm(
                self.root,
                session=self.session,
                on_logout=self.show_login
            )

        else:
            self.show_dashboard()
    def show_dashboard(self):
        self.clear_window()

        self.root.title("SRMS | Dashboard")

        ctk.CTkLabel(
            self.root,
            text=f"Welcome, {self.session.username}",
            font=("Segoe UI", 32, "bold")
        ).pack(pady=(100, 20))

        ctk.CTkLabel(
            self.root,
            text=f"Authenticated role: {self.session.role}",
            font=("Segoe UI", 20),
            text_color="#60A5FA"
        ).pack(pady=10)

        ctk.CTkButton(
            self.root,
            text="Logout",
            width=180,
            height=45,
            command=self.show_login
        ).pack(pady=30)

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = SRMSApp()
    app.run()
