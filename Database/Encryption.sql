-- ============================================
-- Project: Secure Student Records Management System
-- File: Encryption.sql
-- Description: Protects sensitive data using AES-256
-- ============================================

USE SRMS_DB;
GO

-- 1. Create Database Master Key

IF NOT EXISTS (
    SELECT 1
    FROM sys.symmetric_keys
    WHERE name = '##MS_DatabaseMasterKey##'
)
BEGIN
    CREATE MASTER KEY
    ENCRYPTION BY PASSWORD = 'REPLACE_WITH_STRONG_PASSWORD';
END
GO

USE SRMS_DB;
GO

SELECT name, algorithm_desc, key_length
FROM sys.symmetric_keys;

-- 2. Create Certificate

IF NOT EXISTS (
    SELECT 1 FROM sys.certificates
    WHERE name = 'SRMS_Certificate'
)
BEGIN
    CREATE CERTIFICATE SRMS_Certificate
    WITH SUBJECT = 'SRMS Data Encryption';
END
GO

-- 3. Create Symmetric Key

IF NOT EXISTS (
    SELECT 1 FROM sys.symmetric_keys
    WHERE name = 'SRMS_SymmetricKey'
)
BEGIN
    CREATE SYMMETRIC KEY SRMS_SymmetricKey
    WITH ALGORITHM = AES_256
    ENCRYPTION BY CERTIFICATE SRMS_Certificate;
END
GO

-- 4. Add Encrypted Grade Column

IF COL_LENGTH('dbo.Grades', 'EncryptedGrade') IS NULL -- chekcs whether the column exist
BEGIN
    ALTER TABLE dbo.Grades
    ADD EncryptedGrade VARBINARY(256);
END
GO

-- 5. Encrypt Existing Grades

OPEN SYMMETRIC KEY SRMS_SymmetricKey  -- Unlocks the encryption key.
DECRYPTION BY CERTIFICATE SRMS_Certificate;

UPDATE dbo.Grades
SET EncryptedGrade = EncryptByKey(
    Key_GUID('SRMS_SymmetricKey'),
    CONVERT(NVARCHAR(20), Grade)
)
WHERE EncryptedGrade IS NULL;

CLOSE SYMMETRIC KEY SRMS_SymmetricKey;
GO
