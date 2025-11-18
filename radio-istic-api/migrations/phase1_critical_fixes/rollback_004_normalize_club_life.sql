-- Rollback Migration 004: Restore club_life_events table
-- WARNING: This will drop new normalized tables and restore old JSON structure
-- Date: 2025-11-17

BEGIN;

-- Restore old table from backup
CREATE TABLE club_life_events AS SELECT * FROM club_life_events_backup;

-- Drop backup table
DROP TABLE club_life_events_backup;

-- Drop new normalized tables
DROP TABLE IF EXISTS club_life_comment_likes CASCADE;
DROP TABLE IF EXISTS club_life_comments CASCADE;
DROP TABLE IF EXISTS club_life_votes CASCADE;
DROP TABLE IF EXISTS club_life_posts CASCADE;

COMMIT;

SELECT 'Rollback 004 completed - club_life_events restored' AS status;
