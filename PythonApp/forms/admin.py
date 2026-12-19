import customtkinter as ctk
from tkinter import ttk, messagebox

from ..services import (
    get_all_users,
    require_role,
    assign_user_role
)
from .role_requests import RoleRequestsForm


class AdminForm(ctk.CTkFrame):

    def __init__(self, root, session, on_logout):
        require_role(session, "Admin")

        super().__init__(root, fg_color="#0B1220")

        self.root = root
        self.session = session
        self.on_logout = on_logout

        self.root.title("SRMS | Admin Dashboard")
        self.root.geometry("1200x720")
        self.root.minsize(1000, 600)

        self.pack(fill="both", expand=True)

        self.build_ui()
        self.show_overview()

    def build_ui(self):

        self.sidebar = ctk.CTkFrame(
            self,
            width=230,
            corner_radius=0,
            fg_color="#14243C"
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        ctk.CTkLabel(
            self.sidebar,
            text="SRMS",
            font=("Segoe UI", 36, "bold"),
            text_color="#60A5FA"
        ).pack(pady=(30, 0))

        ctk.CTkLabel(
            self.sidebar,
            text="ADMIN WORKSPACE",
            text_color="#94A3B8"
        ).pack(pady=(0, 35))

        self.nav_button("Overview", self.show_overview)
        self.nav_button("User Management", self.show_users)
        self.nav_button("Role Requests", self.show_requests)

        ctk.CTkButton(
            self.sidebar,
            text="Logout",
            height=42,
            fg_color="#991B1B",
            hover_color="#7F1D1D",
            command=self.on_logout
        ).pack(side="bottom", fill="x", padx=20, pady=20)

        ctk.CTkLabel(
            self.sidebar,
            text=f"{self.session.username}\nAdministrator",
            font=("Segoe UI", 14),
            text_color="#CBD5E1"
        ).pack(side="bottom", pady=10)

        self.content = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        self.content.pack(
            side="right",
            fill="both",
            expand=True,
            padx=25,
            pady=25
        )

    def nav_button(self, text, command):

        ctk.CTkButton(
            self.sidebar,
            text=text,
            height=45,
            anchor="w",
            fg_color="transparent",
            hover_color="#2563EB",
            font=("Segoe UI", 15),
            command=command
        ).pack(fill="x", padx=15, pady=5)

    def clear_content(self):

        for widget in self.content.winfo_children():
            widget.destroy()

    def page_header(self, title, subtitle):

        ctk.CTkLabel(
            self.content,
            text=title,
            font=("Segoe UI", 30, "bold"),
            text_color="#F8FAFC"
        ).pack(anchor="w")

        ctk.CTkLabel(
            self.content,
            text=subtitle,
            font=("Segoe UI", 14),
            text_color="#94A3B8"
        ).pack(anchor="w", pady=(0, 25))

    def load_users(self):

        try:
            return get_all_users(self.session)

        except Exception:
            messagebox.showerror(
                "Access Error",
                "Unable to retrieve user records."
            )
            return None

    def show_overview(self):

        self.clear_content()

        self.page_header(
            "Admin Dashboard",
            "Manage users and system access."
        )

        users = self.load_users()

        if users is None:
            return

        stats = [
            ("Total Users", len(users)),
            ("Students", sum(u[3] == "Student" for u in users)),
            ("Staff", sum(u[3] in ("Instructor", "TA") for u in users)),
            ("Admins", sum(u[3] == "Admin" for u in users))
        ]

        cards = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )
        cards.pack(fill="x", pady=(0, 25))

        for i, (label, value) in enumerate(stats):

            cards.grid_columnconfigure(i, weight=1)

            card = ctk.CTkFrame(
                cards,
                fg_color="#1E293B",
                corner_radius=12
            )
            card.grid(
                row=0,
                column=i,
                sticky="nsew",
                padx=5
            )

            ctk.CTkLabel(
                card,
                text=label,
                text_color="#94A3B8",
                font=("Segoe UI", 14)
            ).pack(pady=(15, 0))

            ctk.CTkLabel(
                card,
                text=str(value),
                font=("Segoe UI", 36, "bold"),
                text_color="#60A5FA"
            ).pack(pady=(5, 15))

        self.build_user_table(users)

    def show_users(self):

        self.clear_content()

        self.page_header(
            "User Management",
            "View registered accounts and assign roles."
        )

        actions = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )
        actions.pack(fill="x", pady=(0, 15))

        ctk.CTkButton(
            actions,
            text="Refresh Users",
            command=self.show_users
        ).pack(side="right", padx=5)

        ctk.CTkButton(
            actions,
            text="Assign Role",
            fg_color="#15803D",
            hover_color="#166534",
            command=self.open_assign_role
        ).pack(side="right", padx=5)

        users = self.load_users()

        if users is not None:
            self.build_user_table(users)

    def build_user_table(self, users):

        container = ctk.CTkFrame(
            self.content,
            fg_color="#14243C",
            corner_radius=12
        )
        container.pack(fill="both", expand=True)

        ctk.CTkLabel(
            container,
            text="Registered Users",
            font=("Segoe UI", 19, "bold")
        ).pack(anchor="w", padx=20, pady=15)

        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "SRMS.Treeview",
            background="#1E293B",
            foreground="#F8FAFC",
            fieldbackground="#1E293B",
            rowheight=36,
            font=("Segoe UI", 11)
        )

        style.configure(
            "SRMS.Treeview.Heading",
            background="#334155",
            foreground="white",
            font=("Segoe UI", 11, "bold")
        )

        style.map(
            "SRMS.Treeview",
            background=[("selected", "#2563EB")]
        )

        table_frame = ctk.CTkFrame(
            container,
            fg_color="transparent"
        )
        table_frame.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=(0, 15)
        )

        columns = ("id", "username", "email", "role")

        self.user_table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse",
            style="SRMS.Treeview"
        )

        for column, title, width in [
            ("id", "ID", 50),
            ("username", "Username", 140),
            ("email", "Email", 240),
            ("role", "Role", 110)
        ]:
            self.user_table.heading(column, text=title)
            self.user_table.column(column, width=width)

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.user_table.yview
        )

        self.user_table.configure(
            yscrollcommand=scrollbar.set
        )

        scrollbar.pack(side="right", fill="y")

        self.user_table.pack(
            side="left",
            fill="both",
            expand=True
        )

        for user in users:
            self.user_table.insert(
                "", "end", values=tuple(user)
            )

    def open_assign_role(self):

        if (
            not hasattr(self, "user_table")
            or not self.user_table.winfo_exists()
        ):
            messagebox.showwarning(
                "No Users",
                "Refresh the user list first."
            )
            return

        selected = self.user_table.selection()

        if not selected:
            messagebox.showwarning(
                "Select User",
                "Please select a user first."
            )
            return

        values = self.user_table.item(
            selected[0], "values"
        )

        user_id = int(values[0])
        username = values[1]
        current_role = values[3]

        if (
            user_id == self.session.user_id
            or current_role == "Admin"
        ):
            messagebox.showwarning(
                "Access Denied",
                "Administrator roles cannot be modified."
            )
            return

        window = ctk.CTkToplevel(self.root)
        window.title("Assign User Role")
        window.geometry("450x350")
        window.resizable(False, False)
        window.transient(self.root)
        window.grab_set()

        ctk.CTkLabel(
            window,
            text="Assign User Role",
            font=("Segoe UI", 24, "bold")
        ).pack(pady=(25, 20))

        ctk.CTkLabel(
            window,
            text=f"Username: {username}"
        ).pack(pady=5)

        ctk.CTkLabel(
            window,
            text=f"Current Role: {current_role}"
        ).pack(pady=5)

        ctk.CTkLabel(
            window,
            text="Select New Role:"
        ).pack(pady=(20, 5))

        role_box = ctk.CTkComboBox(
            window,
            values=["Student", "TA", "Instructor"],
            state="readonly",
            width=220
        )
        role_box.set(current_role)
        role_box.pack(pady=5)

        def save_role():

            new_role = role_box.get()

            if new_role == current_role:
                messagebox.showwarning(
                    "No Changes",
                    "Select a different role.",
                    parent=window
                )
                return

            confirmed = messagebox.askyesno(
                "Confirm Role Assignment",
                f"Change {username} from "
                f"{current_role} to {new_role}?",
                parent=window
            )

            if not confirmed:
                return

            try:
                assign_user_role(
                    self.session,
                    user_id,
                    new_role
                )

                messagebox.showinfo(
                    "Success",
                    "User role updated successfully.",
                    parent=window
                )

                window.destroy()
                self.show_users()

            except Exception as error:
                messagebox.showerror(
                    "Role Assignment Failed",
                    str(error),
                    parent=window
                )

        ctk.CTkButton(
            window,
            text="Save Role",
            fg_color="#15803D",
            hover_color="#166534",
            command=save_role
        ).pack(pady=25)

    def show_requests(self):

        self.clear_content()

        self.page_header(
            "Role Requests",
            "Review and manage role upgrade requests."
        )

        RoleRequestsForm(
            self.content,
            self.session
        )
