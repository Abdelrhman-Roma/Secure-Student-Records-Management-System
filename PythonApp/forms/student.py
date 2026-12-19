
import tkinter as tk
from tkinter import ttk, messagebox
from PythonApp.database import get_student2_connection
from PythonApp.services import require_role, require_clearance


class StudentForm:
    def __init__(self, root, session, on_logout=None):
        require_role(session, "Student")
        require_clearance(session, "Confidential")

        self.root = root
        self.session = session
        self.user_id = session.user_id
        self.user_role = session.role
        self.on_logout = on_logout
        self.student_id = None

        if session.username != "student2":
            messagebox.showerror(
                "Access Denied",
                "No individual database account configured."
            )
            if self.on_logout:
                self.on_logout()
            return

        self.root.title("SRMS - Student Portal")
        self.root.geometry("900x600")

        self.setup_ui()
        self.load_all_data()

    def setup_ui(self):
        header = tk.Frame(self.root, pady=10)
        header.pack(fill=tk.X, padx=20)

        tk.Label(
            header,
            text="Student Dashboard",
            font=("Arial", 14, "bold")
        ).pack(side=tk.LEFT)

        if self.on_logout:
            tk.Button(
                header,
                text="Logout",
                command=self.on_logout
            ).pack(side=tk.RIGHT)

        tk.Button(
            header,
            text="Request Role Upgrade",
            command=self.request_role_upgrade
        ).pack(side=tk.RIGHT, padx=10)

        tk.Button(
            header,
            text="My Role Requests",
            command=self.show_role_requests
        ).pack(side=tk.RIGHT, padx=10)

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(
            fill=tk.BOTH, expand=True, padx=20, pady=10
        )

        self.profile_tab = tk.Frame(
            self.notebook, padx=20, pady=20
        )
        self.courses_tab = tk.Frame(
            self.notebook, padx=10, pady=10
        )
        self.attendance_tab = tk.Frame(
            self.notebook, padx=10, pady=10
        )
        self.grades_tab = tk.Frame(
            self.notebook, padx=10, pady=10
        )

        self.notebook.add(
            self.profile_tab, text="My Profile"
        )
        self.notebook.add(
            self.courses_tab, text="Courses"
        )
        self.notebook.add(
            self.attendance_tab, text="My Attendance"
        )
        self.notebook.add(
            self.grades_tab, text="My Grades (Secret)"
        )

        self.setup_profile_tab()
        self.setup_courses_tab()
        self.setup_attendance_tab()
        self.setup_grades_tab()

    def setup_profile_tab(self):
        self.lbl_name = tk.Label(
            self.profile_tab,
            text="Full Name: -",
            font=("Arial", 11)
        )
        self.lbl_name.pack(anchor=tk.W, pady=5)

        self.lbl_dept = tk.Label(
            self.profile_tab,
            text="Department: -",
            font=("Arial", 11)
        )
        self.lbl_dept.pack(anchor=tk.W, pady=5)

        self.lbl_year = tk.Label(
            self.profile_tab,
            text="Academic Year: -",
            font=("Arial", 11)
        )
        self.lbl_year.pack(anchor=tk.W, pady=5)

    def setup_courses_tab(self):
        cols = ("course_id", "course_name", "instructor")

        self.courses_tree = ttk.Treeview(
            self.courses_tab,
            columns=cols,
            show="headings"
        )

        self.courses_tree.heading(
            "course_id", text="Course ID"
        )
        self.courses_tree.heading(
            "course_name", text="Course Name"
        )
        self.courses_tree.heading(
            "instructor", text="Instructor"
        )

        self.courses_tree.pack(fill=tk.BOTH, expand=True)

    def setup_attendance_tab(self):
        cols = ("course", "date", "status")

        self.att_tree = ttk.Treeview(
            self.attendance_tab,
            columns=cols,
            show="headings"
        )

        self.att_tree.heading("course", text="Course")
        self.att_tree.heading("date", text="Date")
        self.att_tree.heading("status", text="Status")

        self.att_tree.pack(fill=tk.BOTH, expand=True)

    def setup_grades_tab(self):
        cols = ("course", "grade")

        self.grades_tree = ttk.Treeview(
            self.grades_tab,
            columns=cols,
            show="headings"
        )

        self.grades_tree.heading("course", text="Course")
        self.grades_tree.heading("grade", text="Grade")

        self.grades_tree.pack(fill=tk.BOTH, expand=True)

        # Flow Control
        self.grades_tree.bind(
            "<Control-c>", self.block_flow_action
        )
        self.grades_tree.bind(
            "<Control-C>", self.block_flow_action
        )
        self.grades_tree.bind(
            "<Button-3>", self.block_flow_action
        )

        tk.Button(
            self.grades_tab,
            text="Export Grades",
            command=self.block_flow_action
        ).pack(pady=8)

    def block_flow_action(self, event=None):
        messagebox.showwarning(
            "Flow Control Blocked",
            "Copying or exporting Secret grade data "
            "is strictly prohibited."
        )
        return "break"

    def load_all_data(self):
        connection = None

        try:
            require_role(self.session, "Student")

            connection = get_student2_connection()
            cursor = connection.cursor()

            # Personal profile
            cursor.execute("EXEC dbo.GetMyStudentProfile")
            student = cursor.fetchone()

            if student:
                self.student_id = student.StudentID

                self.lbl_name.config(
                    text=f"Full Name: {student.FullName}"
                )
                self.lbl_dept.config(
                    text=f"Department: {student.Department}"
                )
                self.lbl_year.config(
                    text=f"Academic Year: {student.AcademicYear}"
                )

            # Public courses
            cursor.execute(
                "SELECT * FROM dbo.vw_PublicCourses"
            )

            for row in cursor.fetchall():
                self.courses_tree.insert(
                    "", tk.END, values=tuple(row)
                )

            # Personal attendance
            cursor.execute(
                "EXEC dbo.GetMyStudentAttendance"
            )

            for row in cursor.fetchall():
                self.att_tree.insert(
                    "", tk.END, values=tuple(row)
                )

            # Personal encrypted grades
            cursor.execute(
                "EXEC dbo.GetMyStudentGrades"
            )

            for row in cursor.fetchall():
                self.grades_tree.insert(
                    "", tk.END, values=tuple(row)
                )

        except Exception as e:
            messagebox.showerror(
                "Database Error", str(e)
            )

        finally:
            if connection is not None:
                connection.close()

    def request_role_upgrade(self):
        require_role(self.session, "Student")

        window = tk.Toplevel(self.root)
        window.title("Request Role Upgrade")
        window.geometry("500x450")
        window.transient(self.root)
        window.grab_set()

        tk.Label(
            window,
            text="Request Role Upgrade",
            font=("Arial", 14, "bold")
        ).pack(pady=15)

        tk.Label(
            window,
            text="Requested Role:"
        ).pack()

        selected_role = tk.StringVar(
            master=window, value="TA"
        )

        ttk.Combobox(
            window,
            textvariable=selected_role,
            values=["TA", "Instructor"],
            state="readonly"
        ).pack(pady=8)

        tk.Label(
            window,
            text="Reason / Justification (Required):"
        ).pack()

        reason_entry = tk.Text(
            window, height=5, width=50, wrap="word"
        )
        reason_entry.pack(pady=8)

        tk.Label(
            window,
            text="Additional Comments (Optional):"
        ).pack()

        comments_entry = tk.Text(
            window, height=4, width=50, wrap="word"
        )
        comments_entry.pack(pady=8)

        def submit():
            connection = None

            reason = reason_entry.get(
                "1.0", "end"
            ).strip()

            comments = comments_entry.get(
                "1.0", "end"
            ).strip()

            if not reason:
                messagebox.showwarning(
                    "Missing Reason",
                    "Please enter a reason for your request.",
                    parent=window
                )
                return

            if len(reason) > 500 or len(comments) > 500:
                messagebox.showwarning(
                    "Invalid Input",
                    "Each field must be 500 characters or fewer.",
                    parent=window
                )
                return

            try:
                require_role(self.session, "Student")

                connection = get_student2_connection()

                connection.cursor().execute(
                    "EXEC dbo.SubmitMyRoleRequest ?, ?, ?",
                    selected_role.get(),
                    reason,
                    comments or None
                )

                connection.commit()

                messagebox.showinfo(
                    "Success",
                    "Role request submitted. "
                    "Waiting for Admin approval.",
                    parent=window
                )

                window.destroy()

            except Exception as e:
                if connection is not None:
                    connection.rollback()

                messagebox.showerror(
                    "Request Failed",
                    str(e),
                    parent=window
                )

            finally:
                if connection is not None:
                    connection.close()

        tk.Button(
            window,
            text="Submit Request",
            command=submit
        ).pack(pady=15)

    def show_role_requests(self):
        connection = None

        try:
            require_role(self.session, "Student")

            connection = get_student2_connection()
            cursor = connection.cursor()

            cursor.execute(
                "EXEC dbo.GetMyRoleRequests"
            )

            requests = cursor.fetchall()

        except Exception as e:
            messagebox.showerror(
                "Database Error", str(e)
            )
            return

        finally:
            if connection is not None:
                connection.close()

        window = tk.Toplevel(self.root)
        window.title("My Role Requests")
        window.geometry("1050x450")
        window.transient(self.root)
        window.grab_set()

        tk.Label(
            window,
            text="My Role Request History",
            font=("Arial", 16, "bold")
        ).pack(pady=15)

        columns = (
            "id",
            "role",
            "reason",
            "comments",
            "status",
            "date",
            "review"
        )

        table_frame = tk.Frame(window)
        table_frame.pack(
            fill=tk.BOTH,
            expand=True,
            padx=10,
            pady=10
        )

        tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        headings = [
            ("id", "ID", 40),
            ("role", "Requested Role", 110),
            ("reason", "Reason", 230),
            ("comments", "Comments", 200),
            ("status", "Status", 90),
            ("date", "Request Date", 160),
            ("review", "Review Date", 160)
        ]

        for col, title, width in headings:
            tree.heading(col, text=title)
            tree.column(
                col,
                width=width,
                minwidth=width,
                anchor="center",
                stretch=False
            )

        tree.tag_configure(
            "Approved", foreground="green"
        )
        tree.tag_configure(
            "Rejected", foreground="red"
        )
        tree.tag_configure(
            "Pending", foreground="#B8860B"
        )

        for row in requests:
            values = [
                row[0],
                row[1],
                row[2] or "-",
                row[3] or "-",
                row[4],
                str(row[5])[:19],
                str(row[6])[:19] if row[6] else "-"
            ]

            tree.insert(
                "",
                tk.END,
                values=values,
                tags=(row[4],)
            )

        vertical_scroll = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=tree.yview
        )

        horizontal_scroll = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=tree.xview
        )

        tree.configure(
            yscrollcommand=vertical_scroll.set,
            xscrollcommand=horizontal_scroll.set
        )

        vertical_scroll.pack(
            side=tk.RIGHT, fill=tk.Y
        )

        horizontal_scroll.pack(
            side=tk.BOTTOM, fill=tk.X
        )

        tree.pack(fill=tk.BOTH, expand=True)

        def show_details(event=None):
            selected = tree.selection()

            if not selected:
                messagebox.showwarning(
                    "Select Request",
                    "Please select a request first.",
                    parent=window
                )
                return

            values = tree.item(selected[0], "values")

            messagebox.showinfo(
                "Request Details",
                f"Request ID: {values[0]}\n"
                f"Requested Role: {values[1]}\n"
                f"Status: {values[4]}\n\n"
                f"Reason:\n{values[2]}\n\n"
                f"Comments:\n{values[3]}\n\n"
                f"Request Date: {values[5]}\n"
                f"Review Date: {values[6]}",
                parent=window
            )

        tree.bind("<Double-1>", show_details)

        buttons = tk.Frame(window)
        buttons.pack(pady=10)

        tk.Button(
            buttons,
            text="View Details",
            command=show_details
        ).pack(side=tk.LEFT, padx=10)

        tk.Button(
            buttons,
            text="Close",
            command=window.destroy
        ).pack(side=tk.LEFT, padx=10)
