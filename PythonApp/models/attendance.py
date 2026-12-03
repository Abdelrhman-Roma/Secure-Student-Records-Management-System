from datetime import datetime


class Attendance:
    def __init__(self, student_id, course_id, attendance_date, status, attendance_id=None, student_name=None, course_name=None):
        self.attendance_id = attendance_id
        self.student_id = int(student_id)
        self.course_id = int(course_id)
        self.attendance_date = str(attendance_date)
        self.status = status
        self.student_name = student_name
        self.course_name = course_name
        self.validate()

    def validate(self):
        if self.student_id <= 0:
            raise ValueError("Invalid Student ID")
        if self.course_id <= 0:
            raise ValueError("Invalid Course ID")
        if self.status not in ("Present", "Absent", "Late"):
            raise ValueError("Status must be Present, Absent, or Late")
        try:
            datetime.strptime(self.attendance_date, "%Y-%m-%d")
        except ValueError:
            raise ValueError("Date must be in YYYY-MM-DD format")

    @classmethod
    def from_row(cls, row):
        return cls(
            attendance_id=row.AttendanceID,
            student_id=row.StudentID,
            course_id=row.CourseID,
            attendance_date=row.AttendanceDate,
            status=row.Status,
            student_name=getattr(row, "FullName", None),
            course_name=getattr(row, "CourseName", None)
        )

    def to_dict(self):
        return {
            "AttendanceID": self.attendance_id,
            "StudentID": self.student_id,
            "CourseID": self.course_id,
            "AttendanceDate": self.attendance_date,
            "Status": self.status,
            "StudentName": self.student_name,
            "CourseName": self.course_name
        }

    @staticmethod
    def get_all_attendance(cursor):
        query = """
            SELECT a.AttendanceID, a.StudentID, a.CourseID, a.AttendanceDate, a.Status,
                   s.FullName, c.CourseName
            FROM Attendance a
            JOIN Students s ON a.StudentID = s.StudentID
            JOIN Courses c ON a.CourseID = c.CourseID
        """
        cursor.execute(query)
        rows = cursor.fetchall()
        return [Attendance.from_row(row) for row in rows]

    @staticmethod
    def get_student_attendance(cursor, student_id):
        query = """
            SELECT a.AttendanceID, a.StudentID, a.CourseID, a.AttendanceDate, a.Status,
                   s.FullName, c.CourseName
            FROM Attendance a
            JOIN Students s ON a.StudentID = s.StudentID
            JOIN Courses c ON a.CourseID = c.CourseID
            WHERE a.StudentID = ?
        """
        cursor.execute(query, (student_id,))
        rows = cursor.fetchall()
        return [Attendance.from_row(row) for row in rows]

    @staticmethod
    def save_attendance(cursor, attendance_obj):
        attendance_obj.validate()
        cursor.execute(
            "SELECT AttendanceID FROM Attendance WHERE StudentID = ? AND CourseID = ? AND AttendanceDate = ?",
            (attendance_obj.student_id, attendance_obj.course_id, attendance_obj.attendance_date)
        )
        existing = cursor.fetchone()

        if existing:
            cursor.execute(
                "UPDATE Attendance SET Status = ? WHERE StudentID = ? AND CourseID = ? AND AttendanceDate = ?",
                (attendance_obj.status, attendance_obj.student_id, attendance_obj.course_id, attendance_obj.attendance_date)
            )
        else:
            cursor.execute(
                "INSERT INTO Attendance (StudentID, CourseID, AttendanceDate, Status) VALUES (?, ?, ?, ?)",
                (attendance_obj.student_id, attendance_obj.course_id, attendance_obj.attendance_date, attendance_obj.status)
            )
