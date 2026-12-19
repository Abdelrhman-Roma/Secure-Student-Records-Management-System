import tkinter as tk
from tkinter import ttk, messagebox
from PythonApp.database import get_guest_connection

class GuestForm:
    def __init__(self, root, on_logout=None):
        self.root = root
        self.on_logout = on_logout

        self.root.title("SRMS - Guest Portal")
        self.root.geometry("700x450")

        self.setup_ui()
        self.load_courses()

    def setup_ui(self):
        header = tk.Frame(self.root, pady=10)
        header.pack(fill=tk.X, padx=20)

        tk.Label(header, text="Public Course Catalog (Guest View)", font=("Arial", 14, "bold")).pack(side=tk.LEFT)

        if self.on_logout:
            tk.Button(header, text="Back to Login", command=self.on_logout).pack(side=tk.RIGHT)

        table_frame = tk.Frame(self.root, padx=20, pady=10)
        table_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("course_id", "course_name", "instructor")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        self.tree.heading("course_id", text="Course ID")
        self.tree.heading("course_name", text="Course Name")
        self.tree.heading("instructor", text="Instructor")

        self.tree.column("course_id", width=100, anchor=tk.CENTER)
        self.tree.column("course_name", width=250)
        self.tree.column("instructor", width=200)

        self.tree.pack(fill=tk.BOTH, expand=True)

        btn_frame = tk.Frame(self.root, pady=10)
        btn_frame.pack()
        tk.Button(btn_frame, text="Refresh Courses", command=self.load_courses).pack()

    def load_courses(self):
        conn = None

        try:
            for item in self.tree.get_children():
                self.tree.delete(item)

            conn = get_guest_connection()
            cursor = conn.cursor()

            cursor.execute(
                "SELECT * FROM dbo.vw_PublicCourses"
            )

            for row in cursor.fetchall():
                self.tree.insert(
                    "", tk.END, values=tuple(row)
                )

        except Exception as e:
            messagebox.showerror(
                "Database Error",
                f"Failed to load courses: {e}"
            )

        finally:
            if conn is not None:
                conn.close()
