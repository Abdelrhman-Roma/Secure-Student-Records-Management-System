class Grade:
    def __init__(self, student_id, course_id, grade, grade_id=None, student_name=None, course_name=None):
        self.grade_id = grade_id
        self.student_id = int(student_id)
        self.course_id = int(course_id)
        self.grade = float(grade)
        self.student_name = student_name
        self.course_name = course_name
        self.validate()

    def validate(self):
        if self.student_id <= 0:
            raise ValueError("Invalid Student ID")
        if self.course_id <= 0:
            raise ValueError("Invalid Course ID")
        if self.grade < 0 or self.grade > 100:
            raise ValueError("Grade must be between 0 and 100")

    @classmethod
    def from_row(cls, row):
        return cls(
            grade_id=row.GradeID,
            student_id=row.StudentID,
            course_id=row.CourseID,
            grade=row.Grade,
            student_name=getattr(row, "FullName", None),
            course_name=getattr(row, "CourseName", None)
        )

    def to_dict(self):
        return {
            "GradeID": self.grade_id,
            "StudentID": self.student_id,
            "CourseID": self.course_id,
            "Grade": self.grade,
            "StudentName": self.student_name,
            "CourseName": self.course_name
        }

    @staticmethod
    def get_all_grades(cursor):
        query = """
            SELECT g.GradeID, g.StudentID, g.CourseID, g.Grade,
                   s.FullName, c.CourseName
            FROM Grades g
            JOIN Students s ON g.StudentID = s.StudentID
            JOIN Courses c ON g.CourseID = c.CourseID
        """
        cursor.execute(query)
        rows = cursor.fetchall()
        return [Grade.from_row(row) for row in rows]

    @staticmethod
    def get_student_grades(cursor, student_id):
        query = """
            SELECT g.GradeID, g.StudentID, g.CourseID, g.Grade,
                   s.FullName, c.CourseName
            FROM Grades g
            JOIN Students s ON g.StudentID = s.StudentID
            JOIN Courses c ON g.CourseID = c.CourseID
            WHERE g.StudentID = ?
        """
        cursor.execute(query, (student_id,))
        rows = cursor.fetchall()
        return [Grade.from_row(row) for row in rows]

    @staticmethod
    def save_grade(cursor, grade_obj):
        grade_obj.validate()
        cursor.execute(
            "SELECT GradeID FROM Grades WHERE StudentID = ? AND CourseID = ?",
            (grade_obj.student_id, grade_obj.course_id)
        )
        existing = cursor.fetchone()

        if existing:
            cursor.execute(
                "UPDATE Grades SET Grade = ? WHERE StudentID = ? AND CourseID = ?",
                (grade_obj.grade, grade_obj.student_id, grade_obj.course_id)
            )
        else:
            cursor.execute(
                "INSERT INTO Grades (StudentID, CourseID, Grade) VALUES (?, ?, ?)",
                (grade_obj.student_id, grade_obj.course_id, grade_obj.grade)
            )
