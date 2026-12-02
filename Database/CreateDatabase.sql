USE master;
GO

IF NOT EXISTS (
    SELECT 1
    FROM sys.databases
    WHERE name = 'SRMS_DB'
)
BEGIN
    CREATE DATABASE SRMS_DB;
    PRINT 'SRMS_DB database created successfully.';
END
ELSE
BEGIN
    PRINT 'SRMS_DB database already exists.';
END;
GO