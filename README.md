# Secure Student Records Management System (SRMS)

A database-security course project for managing student records,
courses, grades, and attendance using Microsoft SQL Server and a Python
desktop interface.

> **Project status:** This README documents the files currently present
> in the submitted project ZIP. It distinguishes implemented components
> from incomplete or not-yet-integrated features. A file or database
> script being present does not, by itself, mean that the feature has
> been fully tested or secured.

------------------------------------------------------------------------

## Table of Contents

1.  [Project Overview](#1-project-overview)
2.  [Project Objectives](#2-project-objectives)
3.  [Technology Stack](#3-technology-stack)
4.  [Repository Structure](#4-repository-structure)
5.  [Database Design](#5-database-design)
6.  [Security Features](#6-security-features)
7.  [Python Application](#7-python-application)
8.  [Role Upgrade Request Workflow](#8-role-upgrade-request-workflow)
9.  [Installation and Setup](#9-installation-and-setup)
10. [Running the Current Verification
    Script](#10-running-the-current-verification-script)
11. [Sample Data](#11-sample-data)
12. [Manual Testing Guide](#12-manual-testing-guide)
13. [Current Implementation Status and Known
    Limitations](#13-current-implementation-status-and-known-limitations)
14. [Security Notes](#14-security-notes)
15. [Future Work](#15-future-work)
16. [Contributors](#16-contributors)

------------------------------------------------------------------------

## 1. Project Overview

The **Secure Student Records Management System (SRMS)** is designed to
store and manage academic records while demonstrating database-security
concepts.

The database stores:

-   User accounts and assigned roles.
-   Student and instructor profile information.
-   Courses and their instructors.
-   Student grades.
-   Student attendance records.
-   Role-upgrade requests and their review status.

The project combines SQL Server database scripts with a Python
application built using Tkinter. Python connects to SQL Server through
`pyodbc`, while configuration values are loaded from a local `.env` file
using `python-dotenv`.

The project is intended to demonstrate security topics such as access
control, inference control, flow-control restrictions, multilevel
security concepts, encryption, and controlled role changes. The
implementation status of each topic is described honestly in the
sections below.

## 2. Project Objectives

The main objectives are to:

1.  Design a relational database for student academic records.
2.  Separate users according to their application roles.
3.  Create database roles for Admin, Instructor, Teaching Assistant, and
    Student.
4.  Store student, course, grade, and attendance information.
5.  demonstrate restrictions around sensitive academic information.
6.  Encrypt grade data using SQL Server's AES-256 symmetric-key
    functionality.
7.  Provide role-oriented desktop screens for the available application
    workflows.
8.  Implement a database workflow for submitting and reviewing
    role-upgrade requests.
9.  Provide sample data and a database-connection verification script
    for development and testing.

## 3. Technology Stack

  -----------------------------------------------------------------------
  Technology                          Purpose
  ----------------------------------- -----------------------------------
  Microsoft SQL Server                Relational database and
                                      database-side security objects

  T-SQL                               Database creation, tables, roles,
                                      permissions, stored procedures, and
                                      encryption

  Python 3.12 or later                Application and data-access code

  Tkinter                             Python desktop GUI

  `pyodbc`                            Python-to-SQL-Server connectivity

  `python-dotenv`                     Loading local database
                                      configuration from `.env`

  SQL Server ODBC Driver 17           ODBC connectivity to SQL Server
  -----------------------------------------------------------------------

## 4. Repository Structure

``` text
Secure-Student-Records-Management-System/
│
├── Database/
│   ├── CreateDatabase.sql
│   ├── CreateTables.sql
│   ├── SampleData.sql
│   ├── Security.sql
│   ├── Encryption.sql
│   └── RoleRequests.sql
│
├── PythonApp/
│   ├── forms/
│   │   ├── guest.py
│   │   ├── student.py
│   │   ├── instructor.py
│   │   ├── ta.py
│   │   ├── admin.py
│   │   ├── login.py
│   │   └── role_requests.py
│   │
│   ├── models/
│   │   ├── attendance.py
│   │   ├── course.py
│   │   ├── grade.py
│   │   ├── instructor.py
│   │   ├── role_request.py
│   │   ├── student.py
│   │   └── user.py
│   │
│   ├── config.py
│   ├── database.py
│   ├── main.py
│   ├── services.py
│   ├── verify.py
│   └── SETUP.md
│
├── .gitignore
├── requirements.txt
└── README.md
```

### Database folder

  -----------------------------------------------------------------------
  File                                Responsibility
  ----------------------------------- -----------------------------------
  `CreateDatabase.sql`                Creates the `SRMS_DB` database if
                                      it does not already exist.

  `CreateTables.sql`                  Creates the main relational tables
                                      and constraints.

  `SampleData.sql`                    Inserts example users, students,
                                      instructors, courses, grades, and
                                      attendance records.

  `Security.sql`                      Creates database roles, SQL Server
                                      logins, database users, and role
                                      memberships.

  `Encryption.sql`                    Creates the database master key,
                                      certificate, AES-256 symmetric key,
                                      and encrypted grade column; then
                                      encrypts existing grade values.

  `RoleRequests.sql`                  Creates the role-request table,
                                      submission and review stored
                                      procedures, permissions, and a
                                      filtered unique index for pending
                                      requests.
  -----------------------------------------------------------------------

### PythonApp folder

-   `config.py`: Reads database connection settings from environment
    variables.
-   `database.py`: Builds the SQL Server connection and provides query
    and connection-test helpers.
-   `verify.py`: Checks model serialization and tests database
    connectivity and a simple student-table read.
-   `SETUP.md`: Contains a separate database-connection setup guide.
-   `forms/`: Contains Tkinter screens that are currently implemented,
    plus placeholder files for unfinished screens.
-   `models/`: Contains Python data models and database-related
    operations for selected entities.

## 5. Database Design

The database is named **`SRMS_DB`**.

### 5.1 Users

Stores application account information.

  Column           Description
  ---------------- ---------------------------------------------------------
  `UserID`         Primary key; automatically generated
  `Username`       Unique username
  `PasswordHash`   Password-hash field
  `Email`          Unique email address
  `UserRole`       Account role: `Admin`, `Student`, `Instructor`, or `TA`

A CHECK constraint restricts `UserRole` to the four listed values.

### 5.2 Students

Stores student profile information.

  Column           Description
  ---------------- ----------------------------------------
  `StudentID`      Primary key
  `UserID`         Unique foreign key referencing `Users`
  `FullName`       Student's full name
  `Department`     Academic department
  `AcademicYear`   Student's academic year

### 5.3 Instructors

Stores instructor profile information.

  Column           Description
  ---------------- ----------------------------------------
  `InstructorID`   Primary key
  `UserID`         Unique foreign key referencing `Users`
  `FullName`       Instructor's full name
  `Department`     Instructor's department

### 5.4 Courses

Stores course information and the instructor assigned to each course.

  Column           Description
  ---------------- ---------------------------------------
  `CourseID`       Primary key
  `CourseName`     Course name
  `InstructorID`   Foreign key referencing `Instructors`

### 5.5 Grades

Stores student grades for courses.

  -----------------------------------------------------------------------
  Column                              Description
  ----------------------------------- -----------------------------------
  `GradeID`                           Primary key

  `StudentID`                         Foreign key referencing `Students`

  `CourseID`                          Foreign key referencing `Courses`

  `Grade`                             Grade from 0 to 100

  `EncryptedGrade`                    Added by `Encryption.sql`; stores
                                      encrypted grade bytes
  -----------------------------------------------------------------------

A CHECK constraint limits grades to the range 0--100. A UNIQUE
constraint prevents more than one grade record for the same
student-course pair.

**Important:** The current schema retains the original `Grade` column
alongside `EncryptedGrade`. The Python grade model and current grade
queries read the original `Grade` column. Therefore, the current
application is not yet consistently using encrypted grades as its only
source of grade data.

### 5.6 Attendance

Stores attendance records.

  Column             Description
  ------------------ ------------------------------------
  `AttendanceID`     Primary key
  `StudentID`        Foreign key referencing `Students`
  `CourseID`         Foreign key referencing `Courses`
  `AttendanceDate`   Date of attendance
  `Status`           `Present`, `Absent`, or `Late`

A CHECK constraint restricts attendance status to the three listed
values. A UNIQUE constraint prevents duplicate attendance records for
the same student, course, and date.

### 5.7 RoleRequests

Stores requests to change a user's role.

  Column            Description
  ----------------- --------------------------------------
  `RequestID`       Primary key
  `UserID`          User submitting the request
  `RequestedRole`   Requested role
  `Status`          `Pending`, `Approved`, or `Rejected`
  `RequestDate`     Date and time of submission
  `ReviewedBy`      Admin user who reviewed the request
  `ReviewDate`      Date and time of review

A filtered unique index named `UX_RoleRequests_Pending` is intended to
allow at most one pending request per user.

## 6. Security Features

This section describes the security-related objects found in the
submitted SQL and Python files. These features should be tested in SQL
Server before being treated as complete security controls.

### 6.1 Access Control

`Database/Security.sql` creates four database roles:

-   `SRMS_Admin`
-   `SRMS_Instructor`
-   `SRMS_TA`
-   `SRMS_Student`

It also creates corresponding SQL Server logins and database users, then
adds each database user to its matching role.

**Current limitation:** The script establishes role identities and
memberships, but it does not define a complete table-by-table permission
matrix for all four roles. Role creation alone does not fully implement
least-privilege access control. Review and add the required `GRANT` and
`DENY` permissions before production or final demonstration.

### 6.2 Inference Control

The Instructor screen in `PythonApp/forms/instructor.py` includes a
Course Stats tab. The displayed course average is only shown when the
number of grade records counted for the course is at least three.
Otherwise, the interface displays:

``` text
BLOCKED (Query Set Size < 3)
```

This is an application-level demonstration of a minimum query-set-size
rule.

**Current limitation:** The SQL query calculates the count and average
before Python decides whether to display the average. The control is
implemented in the GUI layer and is not a complete database-side
inference-control mechanism. Other query paths or access to individual
grades may still reveal information.

### 6.3 Flow Control

The Student and Instructor screens include buttons intended to block
copying or exporting sensitive grade data. Their handlers display
warning messages indicating that the action is blocked by policy.

**Current limitation:** These are GUI-level restrictions. They do not
prevent a user with direct database access or another query tool from
retrieving the data. A complete flow-control solution requires controls
at the appropriate data-access and database layers, not only disabled or
intercepted GUI actions.

### 6.4 Multilevel Security (MLS)

The current project contains labels such as `Secret` in some GUI tab
names, but labels alone do not implement Multilevel Security.

A complete MLS implementation would need explicit security levels or
clearances for subjects and classifications for data, together with
enforced rules governing which subject can access which object.

**Current status:** The submitted files do not demonstrate a complete
MLS mechanism. This requirement remains to be implemented and tested.

### 6.5 Encryption

`Database/Encryption.sql` contains the following steps:

1.  Creates a Database Master Key if it does not exist.
2.  Creates a certificate named `SRMS_Certificate`.
3.  Creates a symmetric key named `SRMS_SymmetricKey` using `AES_256`.
4.  Adds an `EncryptedGrade` column to `dbo.Grades` if it does not
    exist.
5.  Opens the symmetric key and encrypts existing values from `Grade`
    into `EncryptedGrade`.
6.  Closes the symmetric key.

The script currently contains this placeholder:

``` sql
ENCRYPTION BY PASSWORD = 'REPLACE_WITH_LOCAL_PASSWORD';
```

Replace it with a strong local password before running the script. Do
not commit real passwords or secrets to source control.

**Current limitations:**

-   The original plaintext `Grade` column remains in the table.
-   Existing Python grade queries read `Grade`, not `EncryptedGrade`.
-   The submitted application does not show a complete
    decrypt-and-display workflow.
-   The encryption script protects the additional encrypted column, but
    the application is not yet consistently using that column.

### 6.6 Role Upgrade Request Controls

`Database/RoleRequests.sql` defines:

-   `SubmitRoleRequest`: validates the user and requested role, prevents
    requesting the current role, and inserts a pending request.
-   `ReviewRoleRequest`: checks the admin role and admin account,
    validates the decision, updates a pending request, and changes the
    user's role when the request is approved.
-   A filtered unique index to prevent multiple pending requests for the
    same user.

**Important permission issue to review:** The current script grants
execution of `SubmitRoleRequest` to `SRMS_Admin`, while it denies direct
table modifications to the application roles. It does not grant
`SubmitRoleRequest` to `SRMS_Student`. As written, the intended student
submission workflow is not fully enabled by the current permissions.

Also, `SubmitRoleRequest` accepts a `@UserID` parameter and does not
independently verify that the caller is submitting a request for their
own account. This must be corrected before relying on the procedure as a
secure student self-service operation.

## 7. Python Application

The desktop interface uses Tkinter.

### 7.1 Guest Portal

File: `PythonApp/forms/guest.py`

The Guest screen provides a public course catalog and a refresh action.
Its query joins `Courses` and `Instructors` to show course information
and instructor names.

### 7.2 Student Portal

File: `PythonApp/forms/student.py`

The Student screen contains tabs for:

-   My Profile
-   Courses
-   My Attendance
-   My Grades (Secret)

The screen loads profile, course, attendance, and grade information for
the configured student ID. It also includes an Export Grades button
whose handler displays a flow-control warning.

**Important:** The current source uses a default `user_id` value in the
form constructor. A complete login and authenticated session flow is not
present in the submitted project.

### 7.3 Instructor Portal

File: `PythonApp/forms/instructor.py`

The Instructor screen contains:

-   Manage Grades (Secret)
-   View Attendance
-   Course Stats (Inference Control)

The grade-management screen accepts student ID, course ID, and a grade
between 0 and 100. It includes logic to insert or update a grade. The
attendance screen displays attendance records. The Course Stats screen
applies the minimum-count display rule described in the Inference
Control section.

The screen also includes an export-blocking warning handler.

### 7.4 Teaching Assistant Portal

File: `PythonApp/forms/ta.py`

The current file contains a copy of the Student form implementation and
class name. It does not currently provide a distinct TA-specific
workflow or a separate TA permission design.

### 7.5 Models

The `PythonApp/models/` directory contains data classes or model helpers
for:

-   Users
-   Students
-   Instructors
-   Courses
-   Grades
-   Attendance
-   Role requests

The grade and attendance models include basic validation and methods for
reading or saving records using a supplied database cursor.

The role-request model contains Python functions that call the SQL
stored procedures:

``` python
submit_role_request(user_id, requested_role)
review_role_request(request_id, admin_id, decision)
```

These are backend helper functions; they do not by themselves provide a
student request form or an Admin pending-requests dashboard.

### 7.6 Database Connection Layer

`PythonApp/config.py` reads database configuration from a `.env` file.

`PythonApp/database.py` provides:

-   `get_connection()`: creates a SQL Server connection using `pyodbc`.
-   `execute_query()`: executes a parameterized query and optionally
    fetches rows.
-   `test_connection()`: checks whether the database connection works.

## 8. Role Upgrade Request Workflow

The intended workflow is:

1.  A student selects a role they want to request.
2.  The application calls `dbo.SubmitRoleRequest`.
3.  The procedure validates the request and inserts it into
    `RoleRequests` with status `Pending`.
4.  An administrator views pending requests.
5.  The administrator approves or rejects a request.
6.  The application calls `dbo.ReviewRoleRequest`.
7.  If approved, the user's `UserRole` is updated to the requested role.
    If rejected, the user's role remains unchanged.
8.  The request records the reviewing administrator and review date.

**Current implementation status:** The SQL table and stored procedures
exist, and Python helper functions exist for submitting and reviewing
requests. However, the submitted `forms/role_requests.py`,
`forms/admin.py`, and `main.py` files are empty. Therefore, the student
request interface and Admin pending-requests dashboard are not currently
integrated in the submitted GUI. The SQL permission issue described
above also needs to be fixed.

## 9. Installation and Setup

### 9.1 Prerequisites

Install or prepare:

-   Windows or another environment supported by your SQL Server and ODBC
    setup.
-   Python 3.12 or later.
-   Microsoft SQL Server (for example, SQL Server Express).
-   SQL Server Management Studio (SSMS) or another SQL query tool.
-   Microsoft ODBC Driver 17 for SQL Server.
-   Python packages `pyodbc` and `python-dotenv`.

### 9.2 Clone or Extract the Project

Extract the ZIP archive or clone the repository:

``` bash
git clone <YOUR_REPOSITORY_URL>
cd Secure-Student-Records-Management-System
```

Replace `<YOUR_REPOSITORY_URL>` with the actual repository URL if using
Git.

### 9.3 Create a Python Virtual Environment

From the project root:

``` bash
python -m venv .venv
```

Activate it on Windows:

``` powershell
.venv\Scripts\activate
```

Install the current Python dependencies:

``` bash
pip install pyodbc python-dotenv
```

**Note:** The submitted `requirements.txt` file is currently empty.
Until it is populated, install the packages above explicitly.

### 9.4 Create the Database

Open SQL Server Management Studio and connect to your SQL Server
instance.

Run the SQL scripts in this order:

1.  `Database/CreateDatabase.sql`
2.  `Database/CreateTables.sql`
3.  `Database/SampleData.sql`
4.  `Database/Security.sql`
5.  `Database/Encryption.sql` (after replacing the master-key password
    placeholder)
6.  `Database/RoleRequests.sql`

Run each script in SSMS and check the Messages tab for errors.

**Execution notes:**

-   `CreateTables.sql` creates the tables and is not written as a fully
    repeatable migration script. Avoid running it repeatedly against a
    database where those tables already exist.
-   `SampleData.sql` inserts records and is not idempotent. Running it
    more than once can create duplicate sample users or fail on unique
    constraints.
-   `Security.sql` checks whether several roles, logins, and users exist
    before creating them, but review role membership statements if
    rerunning the script.
-   `RoleRequests.sql` creates the table and filtered index without
    existence guards. Do not rerun it unchanged after those objects have
    already been created.
-   Review and correct the role-request permissions before testing
    student submissions.
-   The sample password-hash strings are placeholders, not usable
    password hashes for a production authentication system.

### 9.5 Configure the Python Database Connection

Create a file named `.env` inside the `PythonApp` directory:

``` env
DB_DRIVER=ODBC Driver 17 for SQL Server
DB_SERVER=.\SQLEXPRESS
DB_NAME=SRMS_DB
DB_TRUSTED_CONNECTION=yes
DB_USERNAME=
DB_PASSWORD=
```

Change `DB_SERVER` to match your SQL Server instance.

For SQL Server Authentication, use:

``` env
DB_DRIVER=ODBC Driver 17 for SQL Server
DB_SERVER=.\SQLEXPRESS
DB_NAME=SRMS_DB
DB_TRUSTED_CONNECTION=no
DB_USERNAME=your_sql_username
DB_PASSWORD=your_sql_password
```

Use your own credentials. Never commit `.env` to GitHub or share
database passwords.

### 9.6 Verify the Database Connection

From the project root, run:

``` bash
python -m PythonApp.verify
```

The verification script checks model creation/serialization, connects to
the configured database, and attempts to read one student record.

A successful run should print messages similar to:

``` text
Models verification passed.
Connected successfully: SRMS_DB
Database read test passed.
```

The exact output depends on the SQL Server connection and whether sample
student records exist.

## 10. Running the Current Verification Script

The supported verification command in the submitted files is:

``` bash
python -m PythonApp.verify
```

The submitted `PythonApp/main.py` is empty, so the project does not
currently provide a working unified application entry point. The
individual implemented form modules contain their own Tkinter startup
blocks in some cases, but they are not integrated into a complete
role-based application launcher.

Do not assume that `python -m PythonApp.main` launches the full system
until `main.py` has been implemented.

## 11. Sample Data

`Database/SampleData.sql` inserts example records for development and
demonstration:

-   One Admin user.
-   Two Student users.
-   One Instructor user.
-   One Teaching Assistant user.
-   Two student profiles.
-   One instructor profile.
-   Two courses.
-   Three grade records.
-   Three attendance records.

The sample users contain temporary values such as `TEMP_HASH_ADMIN` and
`TEMP_HASH_STUDENT` in `PasswordHash`. These are explicitly sample
placeholders and must be replaced with real password hashes if
authentication is implemented.

The sample data includes the following example course names:

-   Database Systems
-   Data Structures

## 12. Manual Testing Guide

Use a development database and non-production test accounts.

### Database tests

-   Confirm that `SRMS_DB` exists.
-   Confirm that all six main tables exist: `Users`, `Students`,
    `Instructors`, `Courses`, `Grades`, and `Attendance`.
-   Confirm foreign-key relationships.
-   Try inserting a grade below 0 or above 100 and confirm that the
    CHECK constraint rejects it.
-   Try inserting an invalid attendance status and confirm that the
    CHECK constraint rejects it.
-   Try inserting a duplicate grade for the same student-course pair and
    confirm that the UNIQUE constraint rejects it.
-   Try inserting duplicate attendance for the same student, course, and
    date and confirm that the UNIQUE constraint rejects it.

### Access-control tests

-   Confirm that the four `SRMS_` database roles exist.
-   Confirm that each intended database user is a member of the
    corresponding role.
-   Inspect effective permissions for each role.
-   Test allowed and denied operations using separate role accounts.
-   Do not treat successful role creation as proof that least-privilege
    permissions are complete.

### Inference-control tests

-   Test a course with fewer than three grade records.
-   Test a course with at least three grade records.
-   Confirm the Instructor Course Stats screen hides the average below
    the threshold and displays it at or above the threshold.
-   Check whether other query paths expose individual grades or allow
    the average to be inferred.

### Flow-control tests

-   Test the Student and Instructor export-blocking buttons.
-   Confirm that the warning appears.
-   Separately test whether direct database access can retrieve the
    protected data; GUI warnings alone do not prove database-level flow
    control.

### Encryption tests

-   Confirm that the master key, certificate, and symmetric key exist.
-   Confirm that `EncryptedGrade` contains encrypted values after
    running the encryption script.
-   Confirm that the original plaintext `Grade` column remains present
    in the current schema.
-   Verify that the application is not yet using the encrypted column
    for its regular grade queries.

### Role-request tests

-   Confirm that a request can be inserted through `SubmitRoleRequest`
    after fixing the execution permissions.
-   Confirm that a user cannot request their current role.
-   Confirm that a second pending request for the same user is rejected
    by the filtered unique index.
-   Confirm that only an authorized administrator can review requests.
-   Confirm that approval changes the user's role.
-   Confirm that rejection does not change the user's role.
-   Confirm that a student cannot submit a request on behalf of another
    user.
-   Confirm that the Admin GUI can list pending requests once that
    interface has been implemented.

## 13. Current Implementation Status and Known Limitations

The following table reflects the submitted ZIP contents, not a claim
that all features have passed runtime testing.

  -----------------------------------------------------------------------
  Component / Requirement             Current status in submitted files
  ----------------------------------- -----------------------------------
  Database creation                   SQL script present

  Core relational tables              SQL script present

  Sample records                      SQL script present

  Four database roles                 SQL script present

  Four SQL Server logins and database SQL script present
  users                               

  Complete least-privilege permission Not demonstrated; needs completion
  matrix                              

  Guest course catalog                Tkinter form present

  Student portal                      Tkinter form present

  Instructor portal                   Tkinter form present

  Separate TA portal                  Not implemented as a distinct
                                      workflow; current file duplicates
                                      Student form

  Admin dashboard                     `forms/admin.py` is empty

  Login screen                        `forms/login.py` is empty

  Main application launcher           `main.py` is empty

  Role-request SQL table and          SQL script present
  procedures                          

  Python submit/review helper         Present
  functions                           

  Student role-request GUI            `forms/role_requests.py` is empty

  Admin pending-requests GUI          Not implemented

  AES-256 grade-encryption script     Present; application integration
                                      incomplete

  Inference-control display rule      Present in Instructor GUI; not a
                                      complete database-side control

  Flow-control warning handlers       Present in GUI; not a complete
                                      database-level control

  Full Multilevel Security            Not demonstrated in submitted files
  enforcement                         

  Setup guide                         `PythonApp/SETUP.md` present

  Complete project documentation      This README provides the
                                      project-level documentation

  Dependency manifest                 `requirements.txt` is empty in the
                                      submitted ZIP

  Video demonstration                 Not included in the submitted ZIP
  -----------------------------------------------------------------------

### Important files that are currently empty

The following files exist in the ZIP but contain no implementation:

-   `PythonApp/main.py`
-   `PythonApp/services.py`
-   `PythonApp/forms/admin.py`
-   `PythonApp/forms/login.py`
-   `PythonApp/forms/role_requests.py`
-   `requirements.txt`

These files should be completed before describing the desktop
application as a fully integrated system.

## 14. Security Notes

This is an academic project and should be treated as a development/demo
system until the outstanding security work is completed.

-   Do not use the example SQL login passwords in a real environment.
    Change them and store credentials securely.
-   Do not commit `.env` files, passwords, connection strings, or real
    student records.
-   Replace the sample password-hash placeholders with hashes generated
    by a suitable password-hashing algorithm if authentication is
    implemented.
-   Do not rely on GUI visibility or warning messages as the only
    authorization mechanism.
-   Enforce authorization in SQL Server or in a trusted backend layer.
-   Ensure that the identity used by a database operation is derived
    from an authenticated session rather than trusting a user ID
    supplied by the GUI.
-   Complete the permission matrix and test each role using separate
    database identities.
-   Decide whether plaintext grades should remain in the database. If
    not, migrate the application to a secure decrypt-on-authorized-read
    workflow and restrict access to the plaintext column.
-   Protect and back up encryption keys. A database backup without its
    required key material may not be sufficient for recovery.
-   Use parameterized SQL queries for values supplied by users.

## 15. Future Work

Recommended next development steps:

1.  Implement a secure login flow and authenticated session management.
2.  Complete the SQL permission matrix for Admin, Instructor, TA, and
    Student.
3.  Add server-side identity validation to the role-request submission
    procedure.
4.  Grant the correct student role permission to execute the submission
    procedure, while keeping direct table modification denied.
5.  Implement the Student Role Upgrade Request form.
6.  Implement the Admin Dashboard with a Pending Requests table and
    Approve/Reject actions.
7.  Add a pending-request retrieval procedure or a properly permissioned
    query.
8.  Implement a distinct TA workflow with explicitly defined
    permissions.
9.  Integrate the AES-256 encrypted grade column into authorized
    application reads and writes.
10. Implement and enforce MLS security levels and classifications if
    required by the project specification.
11. Move inference-control enforcement closer to the database and
    address inference through alternate queries.
12. Implement robust flow-control enforcement beyond GUI warning
    dialogs.
13. Complete `main.py` to launch the correct interface based on the
    authenticated role.
14. Populate `requirements.txt` with the project's dependencies.
15. Add automated tests for database constraints, permissions, stored
    procedures, and role workflows.
16. Record and include a project demonstration video if required for
    submission.

## 16. Contributors

Add the names, student IDs, and contributions of all team members here
before submission.

    No. Team Member   Student ID   Main Contribution
  ----- ------------- ------------ -------------------
      1 Add name      Add ID       Add contribution
      2 Add name      Add ID       Add contribution
      3 Add name      Add ID       Add contribution
      4 Add name      Add ID       Add contribution
      5 Add name      Add ID       Add contribution
      6 Add name      Add ID       Add contribution

------------------------------------------------------------------------

## Academic Project Disclaimer

This repository documents an academic database-security project. The
README describes the current submitted source files and identifies
incomplete functionality. All security claims should be validated
through database execution and role-based tests before the project is
presented as fully implemented.
