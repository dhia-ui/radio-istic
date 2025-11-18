-- Migration 006: Remove message_reads table
-- Replace with conversation_participants.last_read_at pattern
-- Date: 2025-11-17
-- Phase: 1.6 - Critical Fixes

BEGIN;

-- Before dropping, migrate last read data to conversation_participants
-- Update last_read_at in conversation_participants based on most recent message read
UPDATE conversation_participants cp
SET last_read_at = (
  SELECT MAX(mr.read_at)
  FROM message_reads mr
  JOIN messages m ON mr.message_id = m.id
  WHERE mr.user_id = cp.user_id 
    AND m.conversation_id = cp.conversation_id
)
WHERE EXISTS (
  SELECT 1 
  FROM message_reads mr
  JOIN messages m ON mr.message_id = m.id
  WHERE mr.user_id = cp.user_id 
    AND m.conversation_id = cp.conversation_id
);

-- Create backup of message_reads before dropping
CREATE TABLE message_reads_backup AS SELECT * FROM message_reads;

-- Drop message_reads table
DROP TABLE IF EXISTS message_reads CASCADE;

COMMIT;

-- Validation queries
SELECT 'Migration 006 completed successfully' AS status;

-- Show sample of conversation read status
SELECT 
  cp.id,
  c.id as conversation_id,
  c.group_name,
  u.email as user_email,
  cp.last_read_at,
  c.last_message_timestamp,
  CASE 
    WHEN cp.last_read_at IS NULL THEN TRUE
    WHEN c.last_message_timestamp IS NULL THEN FALSE
    WHEN cp.last_read_at < c.last_message_timestamp THEN TRUE
    ELSE FALSE
  END as has_unread
FROM conversation_participants cp
JOIN conversations c ON cp.conversation_id = c.id
JOIN users u ON cp.user_id = u.id
WHERE cp.left_at IS NULL
  AND c.deleted = FALSE
LIMIT 10;
