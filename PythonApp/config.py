
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

DB_CONFIG = {
    "driver": os.getenv("DB_DRIVER", "ODBC Driver 17 for SQL Server"),
    "server": os.getenv("DB_SERVER", r".\SQLEXPRESS"),
    "database": os.getenv("DB_NAME", "SRMS_DB"),
    "trusted_connection": os.getenv("DB_TRUSTED_CONNECTION", "yes").lower() == "yes",
    "username": os.getenv("DB_USERNAME", ""),
    "password": os.getenv("DB_PASSWORD", "")
}
