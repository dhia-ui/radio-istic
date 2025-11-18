-- Migration 001: Remove PostgreSQL ENUMs from users table
-- Replace with VARCHAR + CHECK constraints
-- Date: 2025-11-17
-- Phase: 1.1 - Critical Fixes

BEGIN;

-- Step 1: Add new columns with VARCHAR type
ALTER TABLE users 
  ADD COLUMN role_new VARCHAR(20),
  ADD COLUMN status_new VARCHAR(20),
  ADD COLUMN field_new VARCHAR(50);

-- Step 2: Copy data from ENUM columns to VARCHAR
UPDATE users SET role_new = role::text;
UPDATE users SET status_new = status::text;
UPDATE users SET field_new = field::text;

-- Step 3: Drop old ENUM columns
ALTER TABLE users DROP COLUMN role;
ALTER TABLE users DROP COLUMN status;
ALTER TABLE users DROP COLUMN field;

-- Step 4: Rename new columns to original names
ALTER TABLE users RENAME COLUMN role_new TO role;
ALTER TABLE users RENAME COLUMN status_new TO status;
ALTER TABLE users RENAME COLUMN field_new TO field;

-- Step 5: Add NOT NULL constraints with defaults
ALTER TABLE users ALTER COLUMN role SET DEFAULT 'member';
ALTER TABLE users ALTER COLUMN role SET NOT NULL;

ALTER TABLE users ALTER COLUMN status SET DEFAULT 'active';
ALTER TABLE users ALTER COLUMN status SET NOT NULL;

ALTER TABLE users ALTER COLUMN field SET NOT NULL;

-- Step 6: Add CHECK constraints
ALTER TABLE users ADD CONSTRAINT ck_users_role 
  CHECK (role IN ('admin', 'president', 'vice-president', 'events-organizer', 'media-responsable', 'sponsor-manager', 'member'));

ALTER TABLE users ADD CONSTRAINT ck_users_status 
  CHECK (status IN ('pending', 'active', 'suspended', 'inactive'));

ALTER TABLE users ADD CONSTRAINT ck_users_field 
  CHECK (field IN ('GLSI', 'IRS', 'LISI', 'LAI', 'IOT', 'LT'));

-- Step 7: Drop old ENUM types (CASCADE will update dependencies)
DROP TYPE IF EXISTS userrole CASCADE;
DROP TYPE IF EXISTS userstatus CASCADE;
DROP TYPE IF EXISTS fieldofstudy CASCADE;

-- Step 8: Add indexes for better performance
CREATE INDEX idx_users_role ON users(role) WHERE deleted = FALSE;
CREATE INDEX idx_users_status ON users(status) WHERE deleted = FALSE;
CREATE INDEX idx_users_field ON users(field) WHERE deleted = FALSE;
CREATE INDEX idx_users_is_bureau ON users(is_bureau) WHERE deleted = FALSE;
CREATE INDEX idx_users_points ON users(points DESC) WHERE deleted = FALSE;
CREATE INDEX idx_users_email_active ON users(email) WHERE deleted = FALSE AND status = 'active';

COMMIT;

-- Validation queries
SELECT 'Migration 001 completed successfully' AS status;

-- Show sample of migrated data
SELECT id, email, role, status, field 
FROM users 
WHERE deleted = FALSE 
LIMIT 5;

-- Count users by role
SELECT role, COUNT(*) as count 
FROM users 
WHERE deleted = FALSE 
GROUP BY role;
