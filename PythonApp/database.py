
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
