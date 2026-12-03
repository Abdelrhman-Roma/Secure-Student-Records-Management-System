
# Database Connection Setup Guide

## 1. Requirements

- Python 3.12 or later
- Microsoft SQL Server
- SQL Server ODBC Driver 17
- pyodbc
- python-dotenv

Install the required Python packages:

```bash
pip install pyodbc python-dotenv
```

## 2. Database Setup

1. Open SQL Server Management Studio.
2. Connect to your SQL Server instance.
3. Create a database named `SRMS_DB`.
4. Execute `Database/CreateTables.sql` to create the tables.
5. Execute `Database/SampleData.sql` to insert sample data.

## 3. Database Configuration

Create a `.env` file inside the `PythonApp` folder.

For Windows Authentication, use:

```env
DB_DRIVER=ODBC Driver 17 for SQL Server
DB_SERVER=.\SQLEXPRESS
DB_NAME=SRMS_DB
DB_TRUSTED_CONNECTION=yes
DB_USERNAME=
DB_PASSWORD=
```

For SQL Server Authentication, use:

```env
DB_DRIVER=ODBC Driver 17 for SQL Server
DB_SERVER=.\SQLEXPRESS
DB_NAME=SRMS_DB
DB_TRUSTED_CONNECTION=no
DB_USERNAME=your_username
DB_PASSWORD=your_password
```

Replace the server name and credentials with your own settings.

Never upload the `.env` file or database passwords to GitHub.

## 4. Test Database Connection

From the project root folder, run:

```bash
python -m PythonApp.verify
```

The verification script checks:

- Model object creation and serialization.
- Database connection.
- Reading student data from the Students table.

A successful test displays:

```text
Models verification passed.
Connected successfully: SRMS_DB
Database read test passed.
```

## 5. Troubleshooting

- Make sure the SQL Server service is running.
- Check the server name in the `.env` file.
- Make sure ODBC Driver 17 is installed.
- Make sure the `SRMS_DB` database exists.
- Check that the required Python packages are installed.
