
from dataclasses import dataclass
from typing import Optional


@dataclass
class Student:
    user_id: int
    full_name: str
    department: Optional[str] = None
    academic_year: Optional[int] = None
    student_id: Optional[int] = None

    def to_dict(self):
        return {
            "StudentID": self.student_id,
            "UserID": self.user_id,
            "FullName": self.full_name,
            "Department": self.department,
            "AcademicYear": self.academic_year
        }
