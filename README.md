# Secure-Student-Records-Management-System## Application Setup and Integration

### Requirements
- Python 3
- Microsoft SQL Server 2025
- SQL Server Management Studio (SSMS)
- ODBC Driver 17 for SQL Server
- SQL Server Mixed Mode Authentication

### Installation

1. Restore the supplied `SRMS_DB.bak` backup using SSMS.
2. Configure the SQL Server logins using `Database/RestoreLogins.sql`.
3. Restore encryption key access using `Database/RestoreEncryption.sql`.
4. Copy `PythonApp/.env.example` to `PythonApp/.env`.
5. Configure the server name and private database credentials.
6. Run `Setup.bat` to install the Python dependencies.
7. Run `Run_SRMS.bat` to launch the application.

Replace the password placeholders in private copies of the recovery scripts before executing them.

### Application Features

- Secure login using bcrypt password hashing.
- Role-based dashboards for Admin, Instructor, TA, Student and Guest.
- Security clearance validation.
- User management and role assignment.
- Role upgrade requests with approval and rejection.
- Restricted grade and attendance access.
- AES-256 grade encryption demonstration.
- Statistical inference protection using a minimum query-set size.
- Public course catalog for guests.

### Security Notes

This system is an educational security prototype. Individual database access is configured for designated demonstration accounts. Clearance checks and interface-level flow restrictions do not constitute complete mandatory access control. The database currently retains plaintext grades alongside encrypted values.

Database backups, environment credentials and encryption passwords must be transferred privately and must not be uploaded to GitHub.

The database schema is available in `Database/FullDatabaseSchema.sql`. The backup is the preferred method for transferring the configured database.