
try:
    from .database import test_connection, execute_query
    from .models.user import User
    from .models.student import Student
    from .models.instructor import Instructor
    from .models.course import Course
except ImportError:
    from database import test_connection, execute_query
    from models.user import User
    from models.student import Student
    from models.instructor import Instructor
    from models.course import Course


def verify_models():
    user = User("test", "hash", "test@example.com", "Student")
    student = Student(1, "Test Student")
    instructor = Instructor(1, "Test Instructor")
    course = Course("Test Course", 1)

    assert user.to_dict()["Username"] == "test"
    assert student.to_dict()["FullName"] == "Test Student"
    assert instructor.to_dict()["FullName"] == "Test Instructor"
    assert course.to_dict()["CourseName"] == "Test Course"

    print("Models verification passed.")


def verify_database():
    if not test_connection():
        raise SystemExit("Database connection failed.")

    rows = execute_query(
        "SELECT TOP 1 StudentID, FullName FROM Students",
        fetch=True
    )

    print("Database read test passed.")
    print(rows[0] if rows else "No students found.")


if __name__ == "__main__":
    verify_models()
    verify_database()
