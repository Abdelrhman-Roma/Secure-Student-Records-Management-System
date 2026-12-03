import tkinter as tk
from tkinter import ttk, messagebox


class StudentForm:
    def __init__(self, root, cursor=None, user_id=2, user_role="Student", on_logout=None):
        self.root = root
        self.cursor = cursor
        self.user_id = user_id
        self.user_role = user_role
        self.on_logout = on_logout
        self.student_id = None

        if self.user_role != "Student":
            messagebox.showerror("Access Denied", "Unauthorized role for Student Portal.")
            return

        self.root.title("SRMS - Student Portal")
        self.root.geometry("700x480")

        self.setup_ui()
        self.load_all_data()

    def setup_ui(self):
        header = tk.Frame(self.root, pady=10)
        header.pack(fill=tk.X, padx=20)

        tk.Label(header, text="Student Dashboard", font=("Arial", 14, "bold")).pack(side=tk.LEFT)
        if self.on_logout:
            tk.Button(header, text="Logout", command=self.on_logout).pack(side=tk.RIGHT)

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        self.profile_tab = tk.Frame(self.notebook, padx=20, pady=20)
        self.courses_tab = tk.Frame(self.notebook, padx=10, pady=10)
        self.attendance_tab = tk.Frame(self.notebook, padx=10, pady=10)
        self.grades_tab = tk.Frame(self.notebook, padx=10, pady=10)

        self.notebook.add(self.profile_tab, text="My Profile")
        self.notebook.add(self.courses_tab, text="Courses")
        self.notebook.add(self.attendance_tab, text="My Attendance")
        self.notebook.add(self.grades_tab, text="My Grades (Secret)")

        self.setup_profile_tab()
        self.setup_courses_tab()
        self.setup_attendance_tab()
        self.setup_grades_tab()

    def setup_profile_tab(self):
        self.lbl_name = tk.Label(self.profile_tab, text="Full Name: -", font=("Arial", 11))
        self.lbl_name.pack(anchor=tk.W, pady=5)

        self.lbl_dept = tk.Label(self.profile_tab, text="Department: -", font=("Arial", 11))
        self.lbl_dept.pack(anchor=tk.W, pady=5)

        self.lbl_year = tk.Label(self.profile_tab, text="Academic Year: -", font=("Arial", 11))
        self.lbl_year.pack(anchor=tk.W, pady=5)

    def setup_courses_tab(self):
        cols = ("course_id", "course_name", "instructor")
        self.courses_tree = ttk.Treeview(self.courses_tab, columns=cols, show="headings")
        self.courses_tree.heading("course_id", text="Course ID")
        self.courses_tree.heading("course_name", text="Course Name")
        self.courses_tree.heading("instructor", text="Instructor")
        self.courses_tree.pack(fill=tk.BOTH, expand=True)

    def setup_attendance_tab(self):
        cols = ("course", "date", "status")
        self.att_tree = ttk.Treeview(self.attendance_tab, columns=cols, show="headings")
        self.att_tree.heading("course", text="Course")
        self.att_tree.heading("date", text="Date")
        self.att_tree.heading("status", text="Status")
        self.att_tree.pack(fill=tk.BOTH, expand=True)

    def setup_grades_tab(self):
        cols = ("course", "grade")
        self.grades_tree = ttk.Treeview(self.grades_tab, columns=cols, show="headings")
        self.grades_tree.heading("course", text="Course")
        self.grades_tree.heading("grade", text="Grade")
        self.grades_tree.pack(fill=tk.BOTH, expand=True)

        # Flow Control: Block copying and exporting classified grades
        self.grades_tree.bind("<Control-c>", self.block_flow_action)
        self.grades_tree.bind("<Control-C>", self.block_flow_action)
        self.grades_tree.bind("<Button-3>", self.block_flow_action)

        btn_export = tk.Button(self.grades_tab, text="Export Grades", command=self.block_flow_action)
        btn_export.pack(pady=8)

    def block_flow_action(self, event=None):
        messagebox.showwarning("Flow Control Blocked", "Copying or exporting Secret grade data is strictly prohibited.")
        return "break"

    def load_all_data(self):
        if self.user_role != "Student":
            return

        if self.cursor is None:
            self.lbl_name.config(text="Full Name: Ahmed Mohamed")
            self.lbl_dept.config(text="Department: Computer Science")
            self.lbl_year.config(text="Academic Year: 2")

            self.courses_tree.insert("", tk.END, values=(1, "Database Systems", "Dr. Mohamed Hassan"))
            self.courses_tree.insert("", tk.END, values=(2, "Data Structures", "Dr. Mohamed Hassan"))

            self.att_tree.insert("", tk.END, values=("Database Systems", "2026-12-01", "Present"))
            self.att_tree.insert("", tk.END, values=("Data Structures", "2026-12-01", "Absent"))

            self.grades_tree.insert("", tk.END, values=("Database Systems", 85.50))
            self.grades_tree.insert("", tk.END, values=("Data Structures", 90.00))
            return

        try:
            self.cursor.execute("SELECT StudentID, FullName, Department, AcademicYear FROM Students WHERE UserID = ?", (self.user_id,))
            student = self.cursor.fetchone()
            if student:
                self.student_id = student.StudentID
                self.lbl_name.config(text=f"Full Name: {student.FullName}")
                self.lbl_dept.config(text=f"Department: {student.Department}")
                self.lbl_year.config(text=f"Academic Year: {student.AcademicYear}")

            self.cursor.execute("""
                SELECT c.CourseID, c.CourseName, i.FullName
                FROM Courses c
                JOIN Instructors i ON c.InstructorID = i.InstructorID
            """)
            for row in self.cursor.fetchall():
                self.courses_tree.insert("", tk.END, values=(row.CourseID, row.CourseName, row.FullName))

            if self.student_id:
                self.cursor.execute("""
                    SELECT c.CourseName, a.AttendanceDate, a.Status
                    FROM Attendance a
                    JOIN Courses c ON a.CourseID = c.CourseID
                    WHERE a.StudentID = ?
                """, (self.student_id,))
                for row in self.cursor.fetchall():
                    self.att_tree.insert("", tk.END, values=(row.CourseName, str(row.AttendanceDate), row.Status))

                self.cursor.execute("""
                    SELECT c.CourseName, g.Grade
                    FROM Grades g
                    JOIN Courses c ON g.CourseID = c.CourseID
                    WHERE g.StudentID = ?
                """, (self.student_id,))
                for row in self.cursor.fetchall():
                    self.grades_tree.insert("", tk.END, values=(row.CourseName, float(row.Grade)))
        except Exception as e:
            messagebox.showerror("Database Error", str(e))


if __name__ == "__main__":
    root = tk.Tk()
    app = StudentForm(root)
    root.mainloop()
