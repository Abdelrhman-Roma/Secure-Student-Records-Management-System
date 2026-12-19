
-- ============================================
-- Project: Secure Student Records Management System
-- File: Security.sql
-- Description: Creates database security roles
-- ============================================

USE SRMS_DB;
GO

-- 1. Admin Role
IF DATABASE_PRINCIPAL_ID('SRMS_Admin') IS NULL
BEGIN
    CREATE ROLE SRMS_Admin;
    PRINT 'SRMS_Admin role created.';
END
ELSE
BEGIN
    PRINT 'SRMS_Admin role already exists.';
END
GO

-- 2. Instructor Role
IF DATABASE_PRINCIPAL_ID('SRMS_Instructor') IS NULL
BEGIN
    CREATE ROLE SRMS_Instructor;
    PRINT 'SRMS_Instructor role created.';
END
ELSE
BEGIN
    PRINT 'SRMS_Instructor role already exists.';
END
GO

-- 3. Teaching Assistant Role
IF DATABASE_PRINCIPAL_ID('SRMS_TA') IS NULL
BEGIN
    CREATE ROLE SRMS_TA;
    PRINT 'SRMS_TA role created.';
END
ELSE
BEGIN
    PRINT 'SRMS_TA role already exists.';
END
GO

-- 4. Student Role
IF DATABASE_PRINCIPAL_ID('SRMS_Student') IS NULL
BEGIN
    CREATE ROLE SRMS_Student;
    PRINT 'SRMS_Student role created.';
END
ELSE
BEGIN
    PRINT 'SRMS_Student role already exists.';
END
GO



USE SRMS_DB;
GO

-- 5. Create SQL Server Logins

IF NOT EXISTS (
    SELECT 1 FROM sys.server_principals
    WHERE name = 'SRMS_Admin_Login'
)
BEGIN
    CREATE LOGIN SRMS_Admin_Login
    WITH PASSWORD = 'REPLACE_WITH_STRONG_PASSWORD';
END
GO

IF NOT EXISTS (
    SELECT 1 FROM sys.server_principals
    WHERE name = 'SRMS_Instructor_Login'
)
BEGIN
    CREATE LOGIN SRMS_Instructor_Login
    WITH PASSWORD = 'REPLACE_WITH_STRONG_PASSWORD';
END
GO

IF NOT EXISTS (
    SELECT 1 FROM sys.server_principals
    WHERE name = 'SRMS_TA_Login'
)
BEGIN
    CREATE LOGIN SRMS_TA_Login
    WITH PASSWORD = 'REPLACE_WITH_STRONG_PASSWORD';
END
GO

IF NOT EXISTS (
    SELECT 1 FROM sys.server_principals
    WHERE name = 'SRMS_Student_Login'
)
BEGIN
    CREATE LOGIN SRMS_Student_Login
    WITH PASSWORD = 'REPLACE_WITH_STRONG_PASSWORD';
END
GO

-- 6. Create Database Users

IF DATABASE_PRINCIPAL_ID('SRMS_Admin_User') IS NULL
BEGIN
    CREATE USER SRMS_Admin_User
    FOR LOGIN SRMS_Admin_Login;
END
GO

IF DATABASE_PRINCIPAL_ID('SRMS_Instructor_User') IS NULL
BEGIN
    CREATE USER SRMS_Instructor_User
    FOR LOGIN SRMS_Instructor_Login;
END
GO

IF DATABASE_PRINCIPAL_ID('SRMS_TA_User') IS NULL
BEGIN
    CREATE USER SRMS_TA_User
    FOR LOGIN SRMS_TA_Login;
END
GO

IF DATABASE_PRINCIPAL_ID('SRMS_Student_User') IS NULL
BEGIN
    CREATE USER SRMS_Student_User
    FOR LOGIN SRMS_Student_Login;
END
GO

-- 7. Assign Users to Roles

ALTER ROLE SRMS_Admin
ADD MEMBER SRMS_Admin_User;

ALTER ROLE SRMS_Instructor
ADD MEMBER SRMS_Instructor_User;

ALTER ROLE SRMS_TA
ADD MEMBER SRMS_TA_User;

ALTER ROLE SRMS_Student
ADD MEMBER SRMS_Student_User;
GO
