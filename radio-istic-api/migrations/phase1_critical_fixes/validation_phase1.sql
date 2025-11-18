-- Validation Script: Check for remaining ENUMs
-- Run after Phase 1 migrations to ensure all ENUMs are removed
-- Date: 2025-11-17

-- ======================================
-- Check 1: Find remaining ENUM types
-- ======================================
SELECT 
  n.nspname as schema,
  t.typname as enum_name,
  'DROP TYPE IF EXISTS ' || t.typname || ' CASCADE;' as drop_command
FROM pg_type t 
JOIN pg_namespace n ON t.typnamespace = n.oid
WHERE t.typtype = 'e'
  AND n.nspname = 'public';

-- Expected: No rows (all ENUMs should be removed)

-- ======================================
-- Check 2: Verify all tables have required columns
-- ======================================
SELECT 
  table_name,
  CASE WHEN EXISTS (
    SELECT 1 FROM information_schema.columns 
    WHERE table_schema = 'public' 
      AND table_name = t.table_name 
      AND column_name = 'id'
  ) THEN '✓' ELSE '✗' END as has_id,
  
  CASE WHEN EXISTS (
    SELECT 1 FROM information_schema.columns 
    WHERE table_schema = 'public' 
      AND table_name = t.table_name 
      AND column_name = 'created_at'
  ) THEN '✓' ELSE '✗' END as has_created_at,
  
  CASE WHEN EXISTS (
    SELECT 1 FROM information_schema.columns 
    WHERE table_schema = 'public' 
      AND table_name = t.table_name 
      AND column_name = 'updated_at'
  ) THEN '✓' ELSE '-' END as has_updated_at,
  
  CASE WHEN EXISTS (
    SELECT 1 FROM information_schema.columns 
    WHERE table_schema = 'public' 
      AND table_name = t.table_name 
      AND column_name = 'deleted'
  ) THEN '✓' ELSE '-' END as has_deleted
FROM information_schema.tables t
WHERE table_schema = 'public' 
  AND table_type = 'BASE TABLE'
  AND table_name NOT LIKE '%_backup%'
ORDER BY table_name;

-- Expected: All tables should have id and created_at
-- Most tables should have updated_at and deleted

-- ======================================
-- Check 3: Verify CHECK constraints exist
-- ======================================
SELECT
  tc.table_name,
  tc.constraint_name,
  cc.check_clause
FROM information_schema.table_constraints tc
JOIN information_schema.check_constraints cc 
  ON tc.constraint_name = cc.constraint_name
WHERE tc.table_schema = 'public'
  AND tc.constraint_type = 'CHECK'
  AND tc.constraint_name LIKE 'ck_%'
ORDER BY tc.table_name, tc.constraint_name;

-- Expected: Should see ck_users_role, ck_users_status, ck_users_field,
--           ck_events_category, ck_events_status, ck_messages_type, etc.

-- ======================================
-- Check 4: Verify foreign keys have indexes
-- ======================================
SELECT
  tc.table_name,
  kcu.column_name,
  CASE WHEN EXISTS (
    SELECT 1 FROM pg_indexes 
    WHERE tablename = tc.table_name 
      AND indexdef LIKE '%' || kcu.column_name || '%'
  ) THEN '✓' ELSE '✗' END as has_index
FROM information_schema.table_constraints tc
JOIN information_schema.key_column_usage kcu 
  ON tc.constraint_name = kcu.constraint_name
WHERE tc.constraint_type = 'FOREIGN KEY'
  AND tc.table_schema = 'public'
ORDER BY tc.table_name, kcu.column_name;

-- Expected: All foreign keys should have indexes (✓)

-- ======================================
-- Check 5: Verify new normalized club_life tables exist
-- ======================================
SELECT 
  table_name,
  (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = t.table_name) as column_count
FROM information_schema.tables t
WHERE table_schema = 'public'
  AND table_name LIKE 'club_life_%'
  AND table_name NOT LIKE '%_backup'
ORDER BY table_name;

-- Expected: club_life_posts, club_life_votes, club_life_comments, club_life_comment_likes

-- ======================================
-- Check 6: Verify old tables are removed
-- ======================================
SELECT 
  CASE 
    WHEN EXISTS (SELECT 1 FROM information_schema.tables WHERE table_schema = 'public' AND table_name = 'club_life_events') 
    THEN '✗ club_life_events still exists!' 
    ELSE '✓ club_life_events removed' 
  END as club_life_check,
  
  CASE 
    WHEN EXISTS (SELECT 1 FROM information_schema.tables WHERE table_schema = 'public' AND table_name = 'message_reads') 
    THEN '✗ message_reads still exists!' 
    ELSE '✓ message_reads removed' 
  END as message_reads_check;

-- Expected: Both removed (✓)

-- ======================================
-- Check 7: Data integrity check
-- ======================================
-- Check for invalid values that violate CHECK constraints
SELECT 'Users with invalid roles' as check_name, COUNT(*) as count
FROM users 
WHERE role NOT IN ('admin', 'president', 'vice-president', 'events-organizer', 'media-responsable', 'sponsor-manager', 'member')

UNION ALL

SELECT 'Users with invalid status', COUNT(*)
FROM users 
WHERE status NOT IN ('pending', 'active', 'suspended', 'inactive')

UNION ALL

SELECT 'Users with invalid field', COUNT(*)
FROM users 
WHERE field NOT IN ('GLSI', 'IRS', 'LISI', 'LAI', 'IOT', 'LT')

UNION ALL

SELECT 'Events with invalid category', COUNT(*)
FROM events 
WHERE category NOT IN ('Sport', 'Podcast', 'Social Events', 'Voyage', 'Social', 'Training', 'Other')

UNION ALL

SELECT 'Events with invalid status', COUNT(*)
FROM events 
WHERE status NOT IN ('draft', 'published', 'ongoing', 'completed', 'cancelled')

UNION ALL

SELECT 'Messages with invalid type', COUNT(*)
FROM messages 
WHERE type NOT IN ('text', 'image', 'file', 'system');

-- Expected: All counts should be 0

-- ======================================
-- SUMMARY
-- ======================================
SELECT '========================================' as summary;
SELECT 'Phase 1 Migration Validation Complete' as summary;
SELECT '========================================' as summary;
SELECT 'Review all checks above - look for ✗ marks' as summary;
SELECT 'All ✓ marks indicate successful migration' as summary;
