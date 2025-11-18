-- Rollback Migration 002: Restore PostgreSQL ENUMs to events table
-- WARNING: This will recreate ENUMs - use only if migration fails
-- Date: 2025-11-17

BEGIN;

-- Step 1: Recreate ENUM types
CREATE TYPE eventcategory AS ENUM ('Sport', 'Podcast', 'Social Events', 'Voyage', 'Social', 'Training', 'Other');
CREATE TYPE eventstatus AS ENUM ('draft', 'published', 'ongoing', 'completed', 'cancelled');

-- Step 2: Add temporary columns with ENUM type
ALTER TABLE events 
  ADD COLUMN category_enum eventcategory,
  ADD COLUMN status_enum eventstatus;

-- Step 3: Copy data from VARCHAR to ENUM
UPDATE events SET category_enum = category::eventcategory;
UPDATE events SET status_enum = status::eventstatus;

-- Step 4: Drop CHECK constraints
ALTER TABLE events DROP CONSTRAINT IF EXISTS ck_events_category;
ALTER TABLE events DROP CONSTRAINT IF EXISTS ck_events_status;

-- Step 5: Drop VARCHAR columns
ALTER TABLE events DROP COLUMN category;
ALTER TABLE events DROP COLUMN status;

-- Step 6: Rename ENUM columns
ALTER TABLE events RENAME COLUMN category_enum TO category;
ALTER TABLE events RENAME COLUMN status_enum TO status;

-- Step 7: Add NOT NULL constraints
ALTER TABLE events ALTER COLUMN category SET NOT NULL;
ALTER TABLE events ALTER COLUMN status SET NOT NULL;

-- Step 8: Drop indexes created in migration
DROP INDEX IF EXISTS idx_events_category;
DROP INDEX IF EXISTS idx_events_status;
DROP INDEX IF EXISTS idx_events_start_date;
DROP INDEX IF EXISTS idx_events_organizer;
DROP INDEX IF EXISTS idx_events_date_range;
DROP INDEX IF EXISTS idx_events_status_date;

COMMIT;

SELECT 'Rollback 002 completed - ENUMs restored' AS status;
