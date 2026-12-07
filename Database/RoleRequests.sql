-- ============================================
-- Project: Secure Student Records Management System
-- File: RoleRequests.sql
-- Description: Manages role change requests
-- ============================================

USE SRMS_DB;
GO

CREATE TABLE dbo.RoleRequests (
    RequestID INT IDENTITY(1,1) PRIMARY KEY, -- Unique ID for each request.

    UserID INT NOT NULL
        REFERENCES dbo.Users(UserID),

    RequestedRole NVARCHAR(20) NOT NULL -- The role the user wants.
        CHECK (RequestedRole IN
        ('Admin', 'Student', 'Instructor', 'TA')),

    Status NVARCHAR(20) NOT NULL DEFAULT 'Pending'
        CHECK (Status IN
        ('Pending', 'Approved', 'Rejected')),

    RequestDate DATETIME2 NOT NULL DEFAULT SYSDATETIME(), -- When the request was submitted.

    ReviewedBy INT NULL --	ID of the admin who reviewed it.
        REFERENCES dbo.Users(UserID),

    ReviewDate DATETIME2 NULL  --  When the admin reviewed it.
);
GO


-- Instead of allowing users to insert requests directly into the table, we will use a Stored Procedure to control the process.
-- 2. Submit Role Request

CREATE OR ALTER PROCEDURE dbo.SubmitRoleRequest
    @UserID INT,
    @RequestedRole NVARCHAR(20)
AS
BEGIN
    SET NOCOUNT ON;

    -- Check if the user exists
    IF NOT EXISTS (
        SELECT 1 FROM dbo.Users
        WHERE UserID = @UserID
    )
    BEGIN
        THROW 50001, 'User does not exist.', 1;
    END;

    -- Check if the requested role is valid
    IF @RequestedRole IS NULL
       OR @RequestedRole NOT IN
       ('Student', 'Instructor', 'TA', 'Admin')
    BEGIN
        THROW 50002, 'Invalid requested role.', 1;
    END;

    -- Prevent requesting the current role
    IF EXISTS (
        SELECT 1 FROM dbo.Users
        WHERE UserID = @UserID
        AND UserRole = @RequestedRole
    )
    BEGIN
        THROW 50003, 'User already has this role.', 1;
    END;

    -- Submit the request
    INSERT INTO dbo.RoleRequests
        (UserID, RequestedRole)
    VALUES
        (@UserID, @RequestedRole);
END;
GO

-- 3. Review Role Request

CREATE OR ALTER PROCEDURE dbo.ReviewRoleRequest
    @RequestID INT,
    @AdminID INT,
    @Decision NVARCHAR(20)
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    -- Check admin permissions
    IF ISNULL(IS_ROLEMEMBER('SRMS_Admin'), 0) <> 1
        THROW 50004, 'Only admins can review requests.', 1;

    -- Check admin account
    IF NOT EXISTS (
        SELECT 1 FROM dbo.Users
        WHERE UserID = @AdminID
        AND UserRole = 'Admin'
    )
        THROW 50005, 'Invalid admin account.', 1;

    -- Validate decision
    IF @Decision IS NULL
       OR @Decision NOT IN ('Approved', 'Rejected')
        THROW 50006, 'Invalid decision.', 1;

    BEGIN TRANSACTION;

    -- Update only pending requests
    UPDATE dbo.RoleRequests
    SET Status = @Decision,
        ReviewedBy = @AdminID,
        ReviewDate = SYSDATETIME()
    WHERE RequestID = @RequestID
      AND Status = 'Pending'
      AND UserID <> @AdminID;

    IF @@ROWCOUNT = 0
    BEGIN
        ROLLBACK TRANSACTION;
        THROW 50007, 'Invalid or already reviewed request.', 1;
    END;

    -- Change user role only if approved
    IF @Decision = 'Approved'
    BEGIN
        UPDATE U
        SET U.UserRole = R.RequestedRole
        FROM dbo.Users U
        JOIN dbo.RoleRequests R
            ON U.UserID = R.UserID
        WHERE R.RequestID = @RequestID;
    END;

    COMMIT TRANSACTION;
END;
GO


-- 4. Configure Role Request Permissions

GRANT EXECUTE ON dbo.SubmitRoleRequest
TO SRMS_Admin;

GRANT EXECUTE ON dbo.ReviewRoleRequest
TO SRMS_Admin;

DENY EXECUTE ON dbo.ReviewRoleRequest
TO SRMS_Student, SRMS_TA, SRMS_Instructor;

DENY INSERT, UPDATE, DELETE
ON dbo.RoleRequests
TO SRMS_Student, SRMS_TA, SRMS_Instructor, SRMS_Admin;
GO

-- 5. Prevent Duplicate Pending Requests

CREATE UNIQUE INDEX UX_RoleRequests_Pending
ON dbo.RoleRequests (UserID)
WHERE Status = 'Pending';
GO