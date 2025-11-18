-- Rollback Migration 001: Restore PostgreSQL ENUMs to users table
-- WARNING: This will recreate ENUMs - use only if migration fails
-- Date: 2025-11-17

BEGIN;

-- Step 1: Recreate ENUM types
CREATE TYPE userrole AS ENUM ('admin', 'president', 'vice-president', 'events-organizer', 'media-responsable', 'sponsor-manager', 'member');
CREATE TYPE userstatus AS ENUM ('active', 'inactive', 'pending', 'suspended');
CREATE TYPE fieldofstudy AS ENUM ('GLSI', 'IRS', 'LISI', 'LAI', 'IOT', 'LT');

-- Step 2: Add temporary columns with ENUM type
ALTER TABLE users 
  ADD COLUMN role_enum userrole,
  ADD COLUMN status_enum userstatus,
  ADD COLUMN field_enum fieldofstudy;

-- Step 3: Copy data from VARCHAR to ENUM
UPDATE users SET role_enum = role::userrole;
UPDATE users SET status_enum = status::userstatus;
UPDATE users SET field_enum = field::fieldofstudy;

-- Step 4: Drop CHECK constraints
ALTER TABLE users DROP CONSTRAINT IF EXISTS ck_users_role;
ALTER TABLE users DROP CONSTRAINT IF EXISTS ck_users_status;
ALTER TABLE users DROP CONSTRAINT IF EXISTS ck_users_field;

-- Step 5: Drop VARCHAR columns
ALTER TABLE users DROP COLUMN role;
ALTER TABLE users DROP COLUMN status;
ALTER TABLE users DROP COLUMN field;

-- Step 6: Rename ENUM columns
ALTER TABLE users RENAME COLUMN role_enum TO role;
ALTER TABLE users RENAME COLUMN status_enum TO status;
ALTER TABLE users RENAME COLUMN field_enum TO field;

-- Step 7: Add NOT NULL constraints
ALTER TABLE users ALTER COLUMN role SET NOT NULL;
ALTER TABLE users ALTER COLUMN status SET NOT NULL;
ALTER TABLE users ALTER COLUMN field SET NOT NULL;

-- Step 8: Drop indexes created in migration
DROP INDEX IF EXISTS idx_users_role;
DROP INDEX IF EXISTS idx_users_status;
DROP INDEX IF EXISTS idx_users_field;
DROP INDEX IF EXISTS idx_users_is_bureau;
DROP INDEX IF EXISTS idx_users_points;
DROP INDEX IF EXISTS idx_users_email_active;

COMMIT;

SELECT 'Rollback 001 completed - ENUMs restored' AS status;
