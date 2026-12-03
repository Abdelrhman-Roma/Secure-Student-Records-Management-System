import tkinter as tk
from tkinter import ttk, messagebox


class GuestForm:
    def __init__(self, root, cursor=None, on_logout=None):
        self.root = root
        self.cursor = cursor
        self.on_logout = on_logout

        self.root.title("SRMS - Guest Portal")
        self.root.geometry("600x400")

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
        for item in self.tree.get_children():
            self.tree.delete(item)

        if self.cursor is None:
            sample_data = [
                (1, "Database Systems", "Dr. Mohamed Hassan"),
                (2, "Data Structures", "Dr. Mohamed Hassan"),
            ]
            for row in sample_data:
                self.tree.insert("", tk.END, values=row)
            return

        try:
            query = """
                SELECT c.CourseID, c.CourseName, i.FullName
                FROM Courses c
                JOIN Instructors i ON c.InstructorID = i.InstructorID
            """
            self.cursor.execute(query)
            for row in self.cursor.fetchall():
                self.tree.insert("", tk.END, values=(row.CourseID, row.CourseName, row.FullName))
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load courses: {e}")


if __name__ == "__main__":
    root = tk.Tk()
    app = GuestForm(root)
    root.mainloop()
