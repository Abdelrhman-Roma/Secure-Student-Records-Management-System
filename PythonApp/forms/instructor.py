import tkinter as tk
from tkinter import ttk, messagebox


class InstructorForm:
    def __init__(self, root, cursor=None, conn=None, user_role="Instructor", on_logout=None):
        self.root = root
        self.cursor = cursor
        self.conn = conn
        self.user_role = user_role
        self.on_logout = on_logout

        if self.user_role != "Instructor":
            messagebox.showerror("Access Denied", "Unauthorized role for Instructor Portal.")
            return

        self.root.title("SRMS - Instructor Portal")
        self.root.geometry("780x540")

        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        header = tk.Frame(self.root, pady=10)
        header.pack(fill=tk.X, padx=20)

        tk.Label(header, text="Instructor Dashboard", font=("Arial", 14, "bold")).pack(side=tk.LEFT)
        if self.on_logout:
            tk.Button(header, text="Logout", command=self.on_logout).pack(side=tk.RIGHT)

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        self.grades_tab = tk.Frame(self.notebook, padx=10, pady=10)
        self.att_tab = tk.Frame(self.notebook, padx=10, pady=10)
        self.stats_tab = tk.Frame(self.notebook, padx=10, pady=10)

        self.notebook.add(self.grades_tab, text="Manage Grades (Secret)")
        self.notebook.add(self.att_tab, text="View Attendance")
        self.notebook.add(self.stats_tab, text="Course Stats (Inference Control)")

        self.setup_grades_tab()
        self.setup_attendance_tab()
        self.setup_stats_tab()

    def setup_grades_tab(self):
        form_frame = tk.LabelFrame(self.grades_tab, text="Assign / Update Student Grade", padx=10, pady=10)
        form_frame.pack(fill=tk.X, pady=5)

        tk.Label(form_frame, text="Student ID:").grid(row=0, column=0, padx=5, pady=5)
        self.ent_student_id = tk.Entry(form_frame, width=12)
        self.ent_student_id.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(form_frame, text="Course ID:").grid(row=0, column=2, padx=5, pady=5)
        self.ent_course_id = tk.Entry(form_frame, width=12)
        self.ent_course_id.grid(row=0, column=3, padx=5, pady=5)

        tk.Label(form_frame, text="Grade (0 - 100):").grid(row=0, column=4, padx=5, pady=5)
        self.ent_grade = tk.Entry(form_frame, width=12)
        self.ent_grade.grid(row=0, column=5, padx=5, pady=5)

        tk.Button(form_frame, text="Save Grade", command=self.save_grade).grid(row=0, column=6, padx=10, pady=5)

        cols = ("grade_id", "student", "course", "grade")
        self.grades_tree = ttk.Treeview(self.grades_tab, columns=cols, show="headings")
        self.grades_tree.heading("grade_id", text="Grade ID")
        self.grades_tree.heading("student", text="Student Name")
        self.grades_tree.heading("course", text="Course Name")
        self.grades_tree.heading("grade", text="Grade")
        self.grades_tree.column("grade_id", width=80, anchor=tk.CENTER)
        self.grades_tree.pack(fill=tk.BOTH, expand=True, pady=5)

        # Flow Control: Block copying and exporting Secret grades
        self.grades_tree.bind("<Control-c>", self.block_flow_action)
        self.grades_tree.bind("<Control-C>", self.block_flow_action)
        self.grades_tree.bind("<Button-3>", self.block_flow_action)

        btn_frame = tk.Frame(self.grades_tab)
        btn_frame.pack(pady=5)
        tk.Button(btn_frame, text="Export Grades to File", command=self.block_flow_action).pack()

    def setup_attendance_tab(self):
        cols = ("att_id", "student", "course", "date", "status")
        self.att_tree = ttk.Treeview(self.att_tab, columns=cols, show="headings")
        self.att_tree.heading("att_id", text="ID")
        self.att_tree.heading("student", text="Student")
        self.att_tree.heading("course", text="Course")
        self.att_tree.heading("date", text="Date")
        self.att_tree.heading("status", text="Status")
        self.att_tree.column("att_id", width=60, anchor=tk.CENTER)
        self.att_tree.pack(fill=tk.BOTH, expand=True)

    def setup_stats_tab(self):
        tk.Label(
            self.stats_tab,
            text="Inference Control Policy: Course averages are only shown if enrolled students >= 3.",
            font=("Arial", 10, "italic")
        ).pack(pady=5)

        cols = ("course", "count", "avg_grade")
        self.stats_tree = ttk.Treeview(self.stats_tab, columns=cols, show="headings")
        self.stats_tree.heading("course", text="Course Name")
        self.stats_tree.heading("count", text="Student Count")
        self.stats_tree.heading("avg_grade", text="Average Grade")
        self.stats_tree.pack(fill=tk.BOTH, expand=True, pady=5)

    def block_flow_action(self, event=None):
        messagebox.showwarning("Flow Control Blocked", "Copying or exporting Secret data is blocked by security policy.")
        return "break"

    def save_grade(self):
        if self.user_role != "Instructor":
            messagebox.showerror("Access Denied", "Unauthorized operation.")
            return

        student_id = self.ent_student_id.get().strip()
        course_id = self.ent_course_id.get().strip()
        grade_str = self.ent_grade.get().strip()

        if not student_id.isdigit() or not course_id.isdigit():
            messagebox.showerror("Validation Error", "Student ID and Course ID must be valid numbers.")
            return

        try:
            grade_val = float(grade_str)
            if grade_val < 0 or grade_val > 100:
                raise ValueError()
        except ValueError:
            messagebox.showerror("Validation Error", "Grade must be a number between 0 and 100.")
            return

        if self.cursor is None:
            self.grades_tree.insert("", tk.END, values=("New", f"Student #{student_id}", f"Course #{course_id}", round(grade_val, 2)))
            messagebox.showinfo("Success", "Grade saved (Sample Mode).")
            return

        try:
            self.cursor.execute(
                "SELECT GradeID FROM Grades WHERE StudentID = ? AND CourseID = ?",
                (int(student_id), int(course_id))
            )
            existing = self.cursor.fetchone()

            if existing:
                self.cursor.execute(
                    "UPDATE Grades SET Grade = ? WHERE StudentID = ? AND CourseID = ?",
                    (round(grade_val, 2), int(student_id), int(course_id))
                )
            else:
                self.cursor.execute(
                    "INSERT INTO Grades (StudentID, CourseID, Grade) VALUES (?, ?, ?)",
                    (int(student_id), int(course_id), round(grade_val, 2))
                )
            if self.conn:
                self.conn.commit()
            messagebox.showinfo("Success", "Grade saved successfully.")
            self.load_data()
        except Exception as e:
            messagebox.showerror("Database Error", str(e))

    def load_data(self):
        for tree in (self.grades_tree, self.att_tree, self.stats_tree):
            for item in tree.get_children():
                tree.delete(item)

        if self.cursor is None:
            self.grades_tree.insert("", tk.END, values=(1, "Ahmed Mohamed", "Database Systems", 85.50))
            self.grades_tree.insert("", tk.END, values=(2, "Ahmed Mohamed", "Data Structures", 90.00))
            self.grades_tree.insert("", tk.END, values=(3, "Sara Ali", "Database Systems", 78.00))

            self.att_tree.insert("", tk.END, values=(1, "Ahmed Mohamed", "Database Systems", "2026-12-01", "Present"))
            self.att_tree.insert("", tk.END, values=(2, "Sara Ali", "Database Systems", "2026-12-01", "Late"))

            self.stats_tree.insert("", tk.END, values=("Database Systems", 2, "BLOCKED (Query Set Size < 3)"))
            self.stats_tree.insert("", tk.END, values=("Data Structures", 1, "BLOCKED (Query Set Size < 3)"))
            return

        try:
            self.cursor.execute("""
                SELECT g.GradeID, s.FullName, c.CourseName, g.Grade
                FROM Grades g
                JOIN Students s ON g.StudentID = s.StudentID
                JOIN Courses c ON g.CourseID = c.CourseID
            """)
            for row in self.cursor.fetchall():
                self.grades_tree.insert("", tk.END, values=(row.GradeID, row.FullName, row.CourseName, float(row.Grade)))

            self.cursor.execute("""
                SELECT a.AttendanceID, s.FullName, c.CourseName, a.AttendanceDate, a.Status
                FROM Attendance a
                JOIN Students s ON a.StudentID = s.StudentID
                JOIN Courses c ON a.CourseID = c.CourseID
            """)
            for row in self.cursor.fetchall():
                self.att_tree.insert("", tk.END, values=(row.AttendanceID, row.FullName, row.CourseName, str(row.AttendanceDate), row.Status))

            self.cursor.execute("""
                SELECT c.CourseName, COUNT(g.StudentID) AS StudentCount, AVG(g.Grade) AS AvgGrade
                FROM Courses c
                LEFT JOIN Grades g ON c.CourseID = g.CourseID
                GROUP BY c.CourseName
            """)
            for row in self.cursor.fetchall():
                if row.StudentCount >= 3:
                    avg_display = round(float(row.AvgGrade), 2)
                else:
                    avg_display = "BLOCKED (Query Set Size < 3)"
                self.stats_tree.insert("", tk.END, values=(row.CourseName, row.StudentCount, avg_display))
        except Exception as e:
            messagebox.showerror("Database Error", str(e))


if __name__ == "__main__":
    root = tk.Tk()
    app = InstructorForm(root)
    root.mainloop()
