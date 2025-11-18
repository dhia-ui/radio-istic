-- Migration 002: Remove PostgreSQL ENUMs from events table
-- Replace with VARCHAR + CHECK constraints
-- Date: 2025-11-17
-- Phase: 1.2 - Critical Fixes

BEGIN;

-- Step 1: Add new columns with VARCHAR type
ALTER TABLE events 
  ADD COLUMN category_new VARCHAR(50),
  ADD COLUMN status_new VARCHAR(20);

-- Step 2: Copy data from ENUM columns to VARCHAR
UPDATE events SET category_new = category::text;
UPDATE events SET status_new = status::text;

-- Step 2.5: Normalize category values to match CHECK constraint
UPDATE events SET category_new = 'Sport' WHERE LOWER(category_new) = 'sport';
UPDATE events SET category_new = 'Podcast' WHERE LOWER(category_new) = 'podcast';
UPDATE events SET category_new = 'Social Events' WHERE LOWER(category_new) = 'social_events' OR LOWER(category_new) = 'social events';
UPDATE events SET category_new = 'Voyage' WHERE LOWER(category_new) = 'voyage';
UPDATE events SET category_new = 'Social' WHERE LOWER(category_new) = 'social';
UPDATE events SET category_new = 'Training' WHERE LOWER(category_new) = 'training';
UPDATE events SET category_new = 'Other' WHERE LOWER(category_new) = 'other' OR category_new NOT IN ('Sport', 'Podcast', 'Social Events', 'Voyage', 'Social', 'Training');

-- Step 3: Drop old ENUM columns
ALTER TABLE events DROP COLUMN category;
ALTER TABLE events DROP COLUMN status;

-- Step 4: Rename new columns to original names
ALTER TABLE events RENAME COLUMN category_new TO category;
ALTER TABLE events RENAME COLUMN status_new TO status;

-- Step 5: Add NOT NULL constraints with defaults
ALTER TABLE events ALTER COLUMN category SET NOT NULL;
ALTER TABLE events ALTER COLUMN status SET DEFAULT 'draft';
ALTER TABLE events ALTER COLUMN status SET NOT NULL;

-- Step 6: Add CHECK constraints
ALTER TABLE events ADD CONSTRAINT ck_events_category 
  CHECK (category IN ('Sport', 'Podcast', 'Social Events', 'Voyage', 'Social', 'Training', 'Other'));

ALTER TABLE events ADD CONSTRAINT ck_events_status 
  CHECK (status IN ('draft', 'published', 'ongoing', 'completed', 'cancelled'));

-- Step 7: Drop old ENUM types
DROP TYPE IF EXISTS eventcategory CASCADE;
DROP TYPE IF EXISTS eventstatus CASCADE;

-- Step 8: Add indexes for better performance
CREATE INDEX idx_events_category ON events(category) WHERE deleted = FALSE;
CREATE INDEX idx_events_status ON events(status) WHERE deleted = FALSE;
CREATE INDEX idx_events_start_date ON events(start_date DESC) WHERE deleted = FALSE AND status = 'published';
CREATE INDEX idx_events_organizer ON events(organizer_id) WHERE deleted = FALSE;
CREATE INDEX idx_events_date_range ON events(start_date, end_date) WHERE deleted = FALSE;
CREATE INDEX idx_events_status_date ON events(status, start_date DESC) WHERE deleted = FALSE;

-- Step 9: Ensure foreign key has proper CASCADE
ALTER TABLE events DROP CONSTRAINT IF EXISTS events_organizer_id_fkey;
ALTER TABLE events ADD CONSTRAINT events_organizer_id_fkey 
  FOREIGN KEY (organizer_id) REFERENCES users(id) ON DELETE CASCADE;

COMMIT;

-- Validation queries
SELECT 'Migration 002 completed successfully' AS status;

-- Show sample of migrated data
SELECT id, title, category, status, start_date 
FROM events 
WHERE deleted = FALSE 
ORDER BY start_date DESC
LIMIT 5;

-- Count events by status
SELECT status, COUNT(*) as count 
FROM events 
WHERE deleted = FALSE 
GROUP BY status;
