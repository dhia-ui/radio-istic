-- Migration 003: Remove PostgreSQL ENUM from messages table
-- Replace with VARCHAR + CHECK constraint
-- Date: 2025-11-17
-- Phase: 1.3 - Critical Fixes

BEGIN;

-- Note: type column already migrated to TEXT in previous fix
-- This migration adds CHECK constraint for validation

-- Step 1: Alter type column to VARCHAR(20) if it's TEXT
ALTER TABLE messages ALTER COLUMN type TYPE VARCHAR(20);

-- Step 2: Add CHECK constraint for message types
ALTER TABLE messages ADD CONSTRAINT ck_messages_type 
  CHECK (type IN ('text', 'image', 'file', 'system'));

-- Step 3: Add indexes for better performance
CREATE INDEX idx_messages_type ON messages(type) WHERE deleted = FALSE;
CREATE INDEX idx_messages_created ON messages(created_at DESC) WHERE deleted = FALSE;
CREATE INDEX idx_messages_conversation_created ON messages(conversation_id, created_at DESC) WHERE deleted = FALSE;
CREATE INDEX idx_messages_sender ON messages(sender_id) WHERE deleted = FALSE;

COMMIT;

-- Validation queries
SELECT 'Migration 003 completed successfully' AS status;

-- Show sample of migrated data
SELECT id, type, LEFT(content, 50) as content_preview, created_at 
FROM messages 
WHERE deleted = FALSE 
ORDER BY created_at DESC
LIMIT 5;

-- Count messages by type
SELECT type, COUNT(*) as count 
FROM messages 
WHERE deleted = FALSE 
GROUP BY type;
