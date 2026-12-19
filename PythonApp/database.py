import os
import pyodbc
try:
    from .config import DB_CONFIG
except ImportError:
    from config import DB_CONFIG


def get_connection():
    connection_string = (
        f"DRIVER={{{DB_CONFIG['driver']}}};"
        f"SERVER={DB_CONFIG['server']};"
        f"DATABASE={DB_CONFIG['database']};"
        "TrustServerCertificate=yes;"
    )

    if DB_CONFIG["trusted_connection"]:
        connection_string += "Trusted_Connection=yes;"
    else:
        connection_string += (
            f"UID={DB_CONFIG['username']};"
            f"PWD={DB_CONFIG['password']};"
        )

    return pyodbc.connect(connection_string)


def execute_query(query, params=None, fetch=False):
    connection = get_connection()

    try:
        cursor = connection.cursor()
        cursor.execute(query, params if params is not None else ())

        if fetch:
            return cursor.fetchall()

        connection.commit()
        return True

    except pyodbc.Error:
        connection.rollback()
        raise

    finally:
        connection.close()


def test_connection():
    connection = None

    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute("SELECT DB_NAME()")

        database_name = cursor.fetchone()[0]
        print(f"Connected successfully: {database_name}")
        return True

    except pyodbc.Error as error:
        print(f"Connection failed: {error}")
        return False

    finally:
        if connection is not None:
            connection.close()
def get_admin_connection(password):
    connection_string = (
        f"DRIVER={{{DB_CONFIG['driver']}}};"
        f"SERVER={DB_CONFIG['server']};"
        f"DATABASE={DB_CONFIG['database']};"
        "UID=SRMS_Admin_Login;"
        "PWD={" + password.replace("}", "}}") + "};"
        "TrustServerCertificate=yes;"
    )

    return pyodbc.connect(connection_string)


def execute_admin_query(password, query, params=None, fetch=False):
    connection = get_admin_connection(password)

    try:
        cursor = connection.cursor()
        cursor.execute(query, params if params is not None else ())

        if fetch:
            return cursor.fetchall()

        connection.commit()
        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

def get_ta_connection():
    import os

    password = os.getenv("DB_TA_PASSWORD")

    if not password:
        raise ValueError("TA credentials are not configured.")

    connection_string = (
        f"DRIVER={{{DB_CONFIG['driver']}}};"
        f"SERVER={DB_CONFIG['server']};"
        f"DATABASE={DB_CONFIG['database']};"
        "UID=SRMS_TA_Login;"
        "PWD={" + password.replace("}", "}}") + "};"
        "TrustServerCertificate=yes;"
    )

    return pyodbc.connect(connection_string)


def get_student_connection():
    import os

    password = os.getenv("DB_STUDENT_PASSWORD")

    if not password:
        raise ValueError("Student credentials are not configured.")

    connection_string = (
        f"DRIVER={{{DB_CONFIG['driver']}}};"
        f"SERVER={DB_CONFIG['server']};"
        f"DATABASE={DB_CONFIG['database']};"
        "UID=SRMS_Student_Login;"
        "PWD={" + password.replace("}", "}}") + "};"
        "TrustServerCertificate=yes;"
    )

    return pyodbc.connect(connection_string)


def get_student2_connection():
    import os

    password = os.getenv("DB_STUDENT2_PASSWORD")

    if not password:
        raise ValueError("Student2 credentials are not configured.")

    connection_string = (
        f"DRIVER={{{DB_CONFIG['driver']}}};"
        f"SERVER={DB_CONFIG['server']};"
        f"DATABASE={DB_CONFIG['database']};"
        "UID=SRMS_Student2_Login;"
        "PWD={" + password.replace("}", "}}") + "};"
        "TrustServerCertificate=yes;"
    )

    return pyodbc.connect(connection_string)


def get_instructor_connection():
    import os

    password = os.getenv("DB_INSTRUCTOR_PASSWORD")

    if not password:
        raise ValueError("Instructor credentials are not configured.")
    connection_string = (
        f"DRIVER={{{DB_CONFIG['driver']}}};"
        f"SERVER={DB_CONFIG['server']};"
        f"DATABASE={DB_CONFIG['database']};"
        "UID=SRMS_Instructor_Login;"
        "PWD={" + password.replace("}", "}}") + "};"
        "TrustServerCertificate=yes;"
    )

    return pyodbc.connect(connection_string)


def get_guest_connection():
    password = os.getenv("DB_GUEST_PASSWORD")

    if not password:
        raise ValueError("Guest credentials are not configured.")

    connection_string = (
        f"DRIVER={{{DB_CONFIG['driver']}}};"
        f"SERVER={DB_CONFIG['server']};"
        f"DATABASE={DB_CONFIG['database']};"
        "UID=SRMS_Guest_Login;"
        "PWD={" + password.replace("}", "}}") + "};"
        "TrustServerCertificate=yes;"
    )

    return pyodbc.connect(connection_string)
