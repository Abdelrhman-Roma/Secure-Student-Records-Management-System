import tkinter as tk
from tkinter import ttk, messagebox
from decimal import Decimal, InvalidOperation

from PythonApp.database import get_instructor_connection
from PythonApp.services import require_role, require_clearance


class InstructorForm:
    def __init__(self, root, session, on_logout=None):
        self.root = root
        self.session = session
        self.on_logout = on_logout

        require_role(self.session, "Instructor")
        require_role(self.session, "Instructor")
        require_clearance(self.session, "Secret")
        if self.session.username != "instructor1":
            messagebox.showerror(
                "Access Denied",
                "Instructor database account is not configured."
            )
            if self.on_logout:
                self.on_logout()
            return

        self.root.title("SRMS - Instructor Portal")
        self.root.geometry("900x600")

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
            text="Inference Control Policy: Course averages are only shown if graded students >= 3.",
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
        try:
            student_id = int(self.ent_student_id.get())
            course_id = int(self.ent_course_id.get())
            grade = Decimal(self.ent_grade.get())

            if student_id <= 0 or course_id <= 0:
                raise ValueError()

            if not grade.is_finite() or not 0 <= grade <= 100:
                raise ValueError()

        except (ValueError, InvalidOperation):
            messagebox.showerror(
                "Validation Error",
                "Enter valid IDs and a grade between 0 and 100."
            )
            return

        conn = None

        try:
            require_role(self.session, "Instructor")

            conn = get_instructor_connection()
            cursor = conn.cursor()

            cursor.execute(
                "EXEC dbo.SaveMyInstructorGrade ?, ?, ?",
                student_id, course_id, grade
            )

            conn.commit()

            messagebox.showinfo(
                "Success",
                "Grade saved and encrypted successfully."
            )

            self.load_data()

        except Exception as e:
            if conn is not None:
                conn.rollback()

            messagebox.showerror("Database Error", str(e))

        finally:
            if conn is not None:
                conn.close()

    def load_data(self):
        conn = None

        try:
            require_role(self.session, "Instructor")

            for tree in (
                self.grades_tree,
                self.att_tree,
                self.stats_tree
            ):
                for item in tree.get_children():
                    tree.delete(item)

            conn = get_instructor_connection()
            cursor = conn.cursor()

            cursor.execute("EXEC dbo.GetMyInstructorGrades")

            for row in cursor.fetchall():
                self.grades_tree.insert(
                    "", tk.END, values=tuple(row)
                )

            cursor.execute("EXEC dbo.GetMyInstructorAttendance")

            for row in cursor.fetchall():
                self.att_tree.insert(
                    "", tk.END, values=tuple(row)
                )

            cursor.execute("EXEC dbo.GetMyInstructorStats")

            for course, count, average in cursor.fetchall():
                avg_display = (
                    "BLOCKED (Query Set Size < 3)"
                    if average is None
                    else f"{average:.2f}"
                )

                self.stats_tree.insert(
                    "", tk.END,
                    values=(course, count, avg_display)
                )

        except Exception as e:
            messagebox.showerror("Database Error", str(e))

        finally:
            if conn is not None:
                conn.close()
