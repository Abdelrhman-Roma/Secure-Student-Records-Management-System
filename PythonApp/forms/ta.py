
import customtkinter as ctk
from tkinter import ttk, messagebox

from ..database import get_ta_connection, get_student2_connection
from ..services import require_role


class TAForm(ctk.CTkFrame):

    def __init__(self, root, session, on_logout):
        require_role(session, "TA")

        super().__init__(root, fg_color="#0B1220")

        self.root = root
        self.session = session
        self.on_logout = on_logout

        self.root.title("SRMS | TA Dashboard")
        self.root.geometry("1200x720")

        self.pack(fill="both", expand=True)

        self.build_ui()
        self.show_attendance()

    def build_ui(self):

        sidebar = ctk.CTkFrame(
            self, width=230,
            corner_radius=0,
            fg_color="#14243C"
        )
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        ctk.CTkLabel(
            sidebar,
            text="SRMS",
            font=("Segoe UI", 36, "bold"),
            text_color="#60A5FA"
        ).pack(pady=(30, 0))

        ctk.CTkLabel(
            sidebar,
            text="TA WORKSPACE",
            text_color="#94A3B8"
        ).pack(pady=(0, 35))

        for title, command in [
            ("Attendance", self.show_attendance),
            ("Courses", self.show_courses),
            ("Grades (Restricted)", self.block_grades)
        ]:
            ctk.CTkButton(
                sidebar,
                text=title,
                command=command,
                height=45,
                anchor="w",
                fg_color="transparent",
                hover_color="#2563EB"
            ).pack(fill="x", padx=15, pady=5)

        ctk.CTkButton(
            sidebar,
            text="Logout",
            fg_color="#991B1B",
            command=self.on_logout,
            height=42
        ).pack(
            side="bottom",
            fill="x",
            padx=20,
            pady=20
        )

        ctk.CTkLabel(
            sidebar,
            text=f"{self.session.username}\nTeaching Assistant"
        ).pack(side="bottom", pady=10)

        self.content = ctk.CTkFrame(
            self, fg_color="transparent"
        )
        self.content.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=25
        )
    def get_connection(self):
        require_role(self.session, "TA")

        if self.session.username == "ta1":
            return get_ta_connection()

        if self.session.username == "student2":
            return get_student2_connection()

        raise PermissionError(
            "No individual TA database access configured."
        )
    def load_data(self, query):

        require_role(self.session, "TA")

        connection = self.get_connection()

        try:
            return connection.cursor().execute(
                query
            ).fetchall()

        finally:
            connection.close()

    def show_table(self, title, columns, query,
                   editable=False):

        for widget in self.content.winfo_children():
            widget.destroy()

        ctk.CTkLabel(
            self.content,
            text=title,
            font=("Segoe UI", 30, "bold")
        ).pack(anchor="w", pady=(0, 20))

        toolbar = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )
        toolbar.pack(fill="x", pady=10)

        ctk.CTkButton(
            toolbar,
            text="Refresh",
            command=lambda: self.show_table(
                title, columns, query, editable
            )
        ).pack(side="right", padx=5)

        if editable:
            ctk.CTkButton(
                toolbar,
                text="Update Attendance",
                fg_color="#15803D",
                hover_color="#166534",
                command=self.update_attendance
            ).pack(side="right", padx=5)

            ctk.CTkLabel(
                toolbar,
                text="Assigned courses only",
                text_color="#94A3B8"
            ).pack(side="left")

        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "TA.Treeview",
            background="#1E293B",
            foreground="#F8FAFC",
            fieldbackground="#1E293B",
            rowheight=36
        )

        style.configure(
            "TA.Treeview.Heading",
            background="#334155",
            foreground="white"
        )

        self.table = ttk.Treeview(
            self.content,
            columns=columns,
            show="headings",
            selectmode="browse",
            style="TA.Treeview"
        )

        for column in columns:
            self.table.heading(column, text=column)
            self.table.column(column, width=140)

        self.table.pack(fill="both", expand=True)

        if editable:
            self.table.bind(
                "<Double-1>",
                lambda event: self.update_attendance()
            )

        try:
            for row in self.load_data(query):
                self.table.insert(
                    "", "end", values=tuple(row)
                )

        except Exception as error:
            print(error)

            messagebox.showerror(
                "Database Error",
                "Unable to retrieve records."
            )

    def show_attendance(self):

        if self.session.username not in ("ta1", "student2"):
            for widget in self.content.winfo_children():
                widget.destroy()

            ctk.CTkLabel(
                self.content,
                text="Student Attendance",
                font=("Segoe UI", 30, "bold")
            ).pack(anchor="w", pady=20)

            ctk.CTkLabel(
                self.content,
                text="No individual TA database access configured.",
                text_color="#FBBF24"
            ).pack(pady=20)

            return

        self.show_table(
            "Student Attendance",
            ("ID", "Student", "Course", "Date", "Status"),
            "EXEC dbo.GetMyTAAttendance",
            editable=True
        )

    def show_courses(self):
        self.show_table(
            "Course Catalog",
            ("ID", "Course", "Instructor"),
            "SELECT * FROM dbo.vw_PublicCourses"
        )

    def update_attendance(self):

        require_role(self.session, "TA")

        if self.session.username not in ("ta1", "student2"):
            messagebox.showwarning(
                "Access Denied",
                "No individual TA database access configured."
            )
            return

        selected = self.table.selection()

        if not selected:
            messagebox.showwarning(
                "Select Record",
                "Please select an attendance record first."
            )
            return

        values = self.table.item(
            selected[0], "values"
        )

        attendance_id = int(values[0])

        window = ctk.CTkToplevel(self)
        window.title("Update Attendance")
        window.geometry("450x350")
        window.transient(self.root)
        window.grab_set()

        ctk.CTkLabel(
            window,
            text="Update Attendance",
            font=("Segoe UI", 22, "bold")
        ).pack(pady=20)

        ctk.CTkLabel(
            window,
            text=(
                f"Student: {values[1]}\n"
                f"Course: {values[2]}\n"
                f"Date: {values[3]}"
            ),
            justify="left"
        ).pack(pady=10)

        ctk.CTkLabel(
            window,
            text="Attendance Status"
        ).pack(pady=5)

        status_box = ctk.CTkComboBox(
            window,
            values=["Present", "Absent", "Late"],
            state="readonly",
            width=220
        )
        status_box.pack(pady=10)
        status_box.set(values[4])

        def save():
            connection = None

            try:
                require_role(self.session, "TA")

                connection = self.get_connection()

                connection.cursor().execute(
                    "EXEC dbo.UpdateMyTAAttendance ?, ?",
                    attendance_id,
                    status_box.get()
                )

                connection.commit()

                messagebox.showinfo(
                    "Success",
                    "Attendance updated successfully.",
                    parent=window
                )

                window.destroy()
                self.show_attendance()

            except Exception as error:
                if connection is not None:
                    connection.rollback()

                print(error)

                messagebox.showerror(
                    "Update Failed",
                    "Unable to update attendance.",
                    parent=window
                )

            finally:
                if connection is not None:
                    connection.close()

        ctk.CTkButton(
            window,
            text="Save Attendance",
            fg_color="#15803D",
            command=save
        ).pack(pady=20)

    def block_grades(self):
        messagebox.showwarning(
            "Access Denied",
            "Teaching Assistants cannot access Secret grades."
        )
