
from dataclasses import dataclass
from typing import Optional


@dataclass
class Course:
    course_name: str
    instructor_id: int
    course_id: Optional[int] = None

    def to_dict(self):
        return {
            "CourseID": self.course_id,
            "CourseName": self.course_name,
            "InstructorID": self.instructor_id
        }
