
-- ============================================
-- Project: Secure Student Records Management System
-- File: CreateTables.sql
-- Description: Creates the main project tables
-- ============================================

USE SRMS_DB;
GO

-- 1. Users Table
CREATE TABLE Users (
    UserID INT IDENTITY(1,1) PRIMARY KEY,
    Username NVARCHAR(50) NOT NULL UNIQUE,
    PasswordHash NVARCHAR(255) NOT NULL,
    Email NVARCHAR(100) NOT NULL UNIQUE,
    UserRole NVARCHAR(20) NOT NULL,

    CONSTRAINT CK_Users_UserRole
        CHECK (UserRole IN ('Admin', 'Student', 'Instructor', 'TA'))
);
GO

-- 2. Students Table
CREATE TABLE Students (
    StudentID INT IDENTITY(1,1) PRIMARY KEY,
    UserID INT NOT NULL UNIQUE,
    FullName NVARCHAR(100) NOT NULL,
    Department NVARCHAR(100),
    AcademicYear INT,

    CONSTRAINT FK_Students_Users
        FOREIGN KEY (UserID)
        REFERENCES Users(UserID)
);
GO

-- 3. Instructors Table
CREATE TABLE Instructors (
    InstructorID INT IDENTITY(1,1) PRIMARY KEY,
    UserID INT NOT NULL UNIQUE,
    FullName NVARCHAR(100) NOT NULL,
    Department NVARCHAR(100),

    CONSTRAINT FK_Instructors_Users
        FOREIGN KEY (UserID)
        REFERENCES Users(UserID)
);
GO

-- 4. Courses Table
CREATE TABLE Courses (
    CourseID INT IDENTITY(1,1) PRIMARY KEY,
    CourseName NVARCHAR(100) NOT NULL,
    InstructorID INT NOT NULL,

    CONSTRAINT FK_Courses_Instructors
        FOREIGN KEY (InstructorID)
        REFERENCES Instructors(InstructorID)
);
GO

-- 5. Grades Table
CREATE TABLE Grades (
    GradeID INT IDENTITY(1,1) PRIMARY KEY,
    StudentID INT NOT NULL,
    CourseID INT NOT NULL,
    Grade DECIMAL(5,2) NOT NULL,

    CONSTRAINT FK_Grades_Students
        FOREIGN KEY (StudentID)
        REFERENCES Students(StudentID),

    CONSTRAINT FK_Grades_Courses
        FOREIGN KEY (CourseID)
        REFERENCES Courses(CourseID),

    CONSTRAINT CK_Grades_Grade
        CHECK (Grade >= 0 AND Grade <= 100),

    CONSTRAINT UQ_Grades_StudentCourse
        UNIQUE (StudentID, CourseID)
);
GO

-- 6. Attendance Table
CREATE TABLE Attendance (
    AttendanceID INT IDENTITY(1,1) PRIMARY KEY,
    StudentID INT NOT NULL,
    CourseID INT NOT NULL,
    AttendanceDate DATE NOT NULL,
    Status NVARCHAR(10) NOT NULL,

    CONSTRAINT FK_Attendance_Students
        FOREIGN KEY (StudentID)
        REFERENCES Students(StudentID),

    CONSTRAINT FK_Attendance_Courses
        FOREIGN KEY (CourseID)
        REFERENCES Courses(CourseID),

    CONSTRAINT CK_Attendance_Status
        CHECK (Status IN ('Present', 'Absent', 'Late')),

    CONSTRAINT UQ_Attendance_StudentCourseDate
        UNIQUE (StudentID, CourseID, AttendanceDate)
);
GO