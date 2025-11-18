-- Migration 005: Add soft delete and missing columns
-- Add deleted, updated_at, and other missing columns to tables
-- Date: 2025-11-17
-- Phase: 1.5 - Critical Fixes

BEGIN;

-- ======================================
-- event_participants: Add soft delete and updated_at
-- ======================================
ALTER TABLE event_participants 
  ADD COLUMN IF NOT EXISTS deleted BOOLEAN NOT NULL DEFAULT FALSE,
  ADD COLUMN IF NOT EXISTS updated_at TIMESTAMPTZ DEFAULT now();

CREATE INDEX IF NOT EXISTS idx_event_participants_deleted ON event_participants(deleted) WHERE deleted = FALSE;
CREATE INDEX IF NOT EXISTS idx_event_participants_event_user ON event_participants(event_id, user_id) WHERE deleted = FALSE;
CREATE INDEX IF NOT EXISTS idx_event_participants_waitlist ON event_participants(event_id, is_waitlist) WHERE deleted = FALSE;

-- ======================================
-- conversations: Add soft delete
-- ======================================
ALTER TABLE conversations 
  ADD COLUMN IF NOT EXISTS deleted BOOLEAN NOT NULL DEFAULT FALSE;

CREATE INDEX IF NOT EXISTS idx_conversations_deleted ON conversations(deleted) WHERE deleted = FALSE;
CREATE INDEX IF NOT EXISTS idx_conversations_last_message ON conversations(last_message_timestamp DESC) WHERE deleted = FALSE;

-- ======================================
-- conversation_participants: Enhance structure
-- ======================================
-- First, check if table is an association table or has proper structure
-- We need to convert it to a proper table with id, timestamps, etc.

-- Create new enhanced conversation_participants table
CREATE TABLE conversation_participants_new (
  id SERIAL PRIMARY KEY,
  conversation_id INTEGER NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  last_read_at TIMESTAMPTZ,
  joined_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  left_at TIMESTAMPTZ,
  is_admin BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  CONSTRAINT uq_conversation_participants_conv_user UNIQUE (conversation_id, user_id)
);

-- Migrate data from old association table
INSERT INTO conversation_participants_new (conversation_id, user_id, joined_at, created_at)
SELECT conversation_id, user_id, now(), now()
FROM conversation_participants
ON CONFLICT (conversation_id, user_id) DO NOTHING;

-- Drop old table and rename new one
DROP TABLE conversation_participants CASCADE;
ALTER TABLE conversation_participants_new RENAME TO conversation_participants;

-- Create indexes
CREATE INDEX idx_conversation_participants_conv ON conversation_participants(conversation_id);
CREATE INDEX idx_conversation_participants_user ON conversation_participants(user_id);
CREATE INDEX idx_conversation_participants_user_active ON conversation_participants(user_id) WHERE left_at IS NULL;

-- ======================================
-- comment_likes: Add id, created_at, and unique constraint
-- ======================================
-- Create new enhanced comment_likes table
CREATE TABLE comment_likes_new (
  id SERIAL PRIMARY KEY,
  comment_id INTEGER NOT NULL REFERENCES comments(id) ON DELETE CASCADE,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  CONSTRAINT uq_comment_likes_comment_user UNIQUE (comment_id, user_id)
);

-- Migrate data from old association table
INSERT INTO comment_likes_new (comment_id, user_id, created_at)
SELECT comment_id, user_id, now()
FROM comment_likes
ON CONFLICT (comment_id, user_id) DO NOTHING;

-- Drop old table and rename new one
DROP TABLE comment_likes CASCADE;
ALTER TABLE comment_likes_new RENAME TO comment_likes;

-- Create indexes
CREATE INDEX idx_comment_likes_comment ON comment_likes(comment_id);
CREATE INDEX idx_comment_likes_user ON comment_likes(user_id);

-- ======================================
-- comments: Add updated_at if missing
-- ======================================
ALTER TABLE comments 
  ADD COLUMN IF NOT EXISTS updated_at TIMESTAMPTZ DEFAULT now();

CREATE INDEX IF NOT EXISTS idx_comments_event_created ON comments(event_id, created_at DESC) WHERE deleted = FALSE;

-- ======================================
-- media: Add updated_at if missing
-- ======================================
ALTER TABLE media 
  ADD COLUMN IF NOT EXISTS updated_at TIMESTAMPTZ DEFAULT now();

-- ======================================
-- sponsors: Add updated_at if missing
-- ======================================
ALTER TABLE sponsors 
  ADD COLUMN IF NOT EXISTS updated_at TIMESTAMPTZ DEFAULT now();

CREATE INDEX IF NOT EXISTS idx_sponsors_active ON sponsors(id) WHERE deleted = FALSE;

COMMIT;

-- Validation queries
SELECT 'Migration 005 completed successfully' AS status;

-- Check all tables have required columns
SELECT 
  table_name,
  CASE WHEN EXISTS (SELECT 1 FROM information_schema.columns WHERE table_schema = 'public' AND c.table_name = information_schema.columns.table_name AND column_name = 'id') THEN 'YES' ELSE 'NO' END as has_id,
  CASE WHEN EXISTS (SELECT 1 FROM information_schema.columns WHERE table_schema = 'public' AND c.table_name = information_schema.columns.table_name AND column_name = 'created_at') THEN 'YES' ELSE 'NO' END as has_created_at,
  CASE WHEN EXISTS (SELECT 1 FROM information_schema.columns WHERE table_schema = 'public' AND c.table_name = information_schema.columns.table_name AND column_name = 'updated_at') THEN 'YES' ELSE 'NO' END as has_updated_at,
  CASE WHEN EXISTS (SELECT 1 FROM information_schema.columns WHERE table_schema = 'public' AND c.table_name = information_schema.columns.table_name AND column_name = 'deleted') THEN 'YES' ELSE 'NO' END as has_deleted
FROM information_schema.tables c
WHERE table_schema = 'public' 
  AND table_type = 'BASE TABLE'
  AND table_name NOT LIKE '%_backup'
ORDER BY table_name;
