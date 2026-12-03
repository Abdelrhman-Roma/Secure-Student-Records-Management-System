
from dataclasses import dataclass
from typing import Optional


@dataclass
class Instructor:
    user_id: int
    full_name: str
    department: Optional[str] = None
    instructor_id: Optional[int] = None

    def to_dict(self):
        return {
            "InstructorID": self.instructor_id,
            "UserID": self.user_id,
            "FullName": self.full_name,
            "Department": self.department
        }
