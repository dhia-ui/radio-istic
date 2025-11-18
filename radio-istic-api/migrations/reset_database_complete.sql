-- Complete Database Reset & Fix Script
-- This script will reset the Radio ISTIC database to the new ENUM-free architecture
-- Run this AFTER backing up your database!
-- Date: 2025-11-17

BEGIN;

-- ======================================
-- STEP 1: DROP ALL EXISTING TABLES (CASCADE)
-- ======================================
DROP TABLE IF EXISTS club_life_comment_likes CASCADE;
DROP TABLE IF EXISTS club_life_comments CASCADE;
DROP TABLE IF EXISTS club_life_votes CASCADE;
DROP TABLE IF EXISTS club_life_posts CASCADE;
DROP TABLE IF EXISTS club_life_events CASCADE;
DROP TABLE IF EXISTS message_reads CASCADE;
DROP TABLE IF EXISTS messages CASCADE;
DROP TABLE IF EXISTS conversation_participants CASCADE;
DROP TABLE IF EXISTS conversations CASCADE;
DROP TABLE IF EXISTS comment_likes CASCADE;
DROP TABLE IF EXISTS comments CASCADE;
DROP TABLE IF EXISTS event_participants CASCADE;
DROP TABLE IF EXISTS events CASCADE;
DROP TABLE IF EXISTS media CASCADE;
DROP TABLE IF EXISTS sponsors CASCADE;
DROP TABLE IF EXISTS users CASCADE;

-- Drop all remaining ENUM types
DROP TYPE IF EXISTS userrole CASCADE;
DROP TYPE IF EXISTS userstatus CASCADE;
DROP TYPE IF EXISTS fieldofstudy CASCADE;
DROP TYPE IF EXISTS eventcategory CASCADE;
DROP TYPE IF EXISTS eventstatus CASCADE;
DROP TYPE IF EXISTS messagetype CASCADE;

-- ======================================
-- STEP 2: CREATE USERS TABLE (NO ENUMS)
-- ======================================
CREATE TABLE users (
  id SERIAL PRIMARY KEY,
  first_name VARCHAR(100) NOT NULL,
  last_name VARCHAR(100) NOT NULL,
  email VARCHAR(255) UNIQUE NOT NULL,
  password VARCHAR(255) NOT NULL,
  phone VARCHAR(20),
  field VARCHAR(50) NOT NULL DEFAULT 'GLSI',
  year INTEGER NOT NULL,
  motivation TEXT,
  projects TEXT,
  skills TEXT,
  avatar VARCHAR(500),
  role VARCHAR(20) NOT NULL DEFAULT 'member',
  is_bureau BOOLEAN NOT NULL DEFAULT FALSE,
  points INTEGER NOT NULL DEFAULT 0,
  status VARCHAR(20) NOT NULL DEFAULT 'active',
  deleted BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  last_login TIMESTAMPTZ,
  CONSTRAINT ck_users_role CHECK (role IN ('admin', 'president', 'vice-president', 'events-organizer', 'media-responsable', 'sponsor-manager', 'member')),
  CONSTRAINT ck_users_status CHECK (status IN ('pending', 'active', 'suspended', 'inactive')),
  CONSTRAINT ck_users_field CHECK (field IN ('GLSI', 'IRS', 'LISI', 'LAI', 'IOT', 'LT'))
);

CREATE INDEX idx_users_email ON users(email) WHERE deleted = FALSE;
CREATE INDEX idx_users_role ON users(role) WHERE deleted = FALSE;
CREATE INDEX idx_users_status ON users(status) WHERE deleted = FALSE;
CREATE INDEX idx_users_field ON users(field) WHERE deleted = FALSE;
CREATE INDEX idx_users_is_bureau ON users(is_bureau) WHERE deleted = FALSE;
CREATE INDEX idx_users_points ON users(points DESC) WHERE deleted = FALSE;

-- ======================================
-- STEP 3: CREATE EVENTS TABLE (NO ENUMS)
-- ======================================
CREATE TABLE events (
  id SERIAL PRIMARY KEY,
  title VARCHAR(255) NOT NULL,
  description TEXT NOT NULL,
  category VARCHAR(50) NOT NULL,
  start_date TIMESTAMPTZ NOT NULL,
  end_date TIMESTAMPTZ,
  location VARCHAR(255) NOT NULL,
  capacity INTEGER,
  price FLOAT NOT NULL DEFAULT 0.0,
  image VARCHAR(500),
  requires_registration BOOLEAN NOT NULL DEFAULT TRUE,
  status VARCHAR(20) NOT NULL DEFAULT 'draft',
  organizer_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  deleted BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  CONSTRAINT ck_events_category CHECK (category IN ('Sport', 'Podcast', 'Social Events', 'Voyage', 'Social', 'Training', 'Other')),
  CONSTRAINT ck_events_status CHECK (status IN ('draft', 'published', 'ongoing', 'completed', 'cancelled'))
);

CREATE INDEX idx_events_category ON events(category) WHERE deleted = FALSE;
CREATE INDEX idx_events_status ON events(status) WHERE deleted = FALSE;
CREATE INDEX idx_events_start_date ON events(start_date DESC) WHERE deleted = FALSE;
CREATE INDEX idx_events_organizer ON events(organizer_id);

-- ======================================
-- STEP 4: CREATE EVENT_PARTICIPANTS TABLE
-- ======================================
CREATE TABLE event_participants (
  id SERIAL PRIMARY KEY,
  event_id INTEGER NOT NULL REFERENCES events(id) ON DELETE CASCADE,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  is_waitlist BOOLEAN NOT NULL DEFAULT FALSE,
  registered_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  deleted BOOLEAN NOT NULL DEFAULT FALSE,
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  CONSTRAINT uq_event_participant UNIQUE (event_id, user_id)
);

CREATE INDEX idx_event_participants_event ON event_participants(event_id);
CREATE INDEX idx_event_participants_user ON event_participants(user_id);
CREATE INDEX idx_event_participants_waitlist ON event_participants(event_id, is_waitlist) WHERE deleted = FALSE;

-- ======================================
-- STEP 5: CREATE COMMENTS & COMMENT_LIKES
-- ======================================
CREATE TABLE comments (
  id SERIAL PRIMARY KEY,
  event_id INTEGER NOT NULL REFERENCES events(id) ON DELETE CASCADE,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  content TEXT NOT NULL,
  parent_comment_id INTEGER REFERENCES comments(id) ON DELETE CASCADE,
  edited BOOLEAN NOT NULL DEFAULT FALSE,
  edited_at TIMESTAMPTZ,
  deleted BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_comments_event ON comments(event_id) WHERE deleted = FALSE;
CREATE INDEX idx_comments_user ON comments(user_id);
CREATE INDEX idx_comments_parent ON comments(parent_comment_id) WHERE parent_comment_id IS NOT NULL;

CREATE TABLE comment_likes (
  id SERIAL PRIMARY KEY,
  comment_id INTEGER NOT NULL REFERENCES comments(id) ON DELETE CASCADE,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  CONSTRAINT uq_comment_like UNIQUE (comment_id, user_id)
);

CREATE INDEX idx_comment_likes_comment ON comment_likes(comment_id);
CREATE INDEX idx_comment_likes_user ON comment_likes(user_id);

-- ======================================
-- STEP 6: CREATE CLUB LIFE TABLES (NORMALIZED)
-- ======================================
CREATE TABLE club_life_posts (
  id SERIAL PRIMARY KEY,
  type VARCHAR(50) NOT NULL,
  title VARCHAR(200) NOT NULL,
  description TEXT,
  date DATE,
  author_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  deleted BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  CONSTRAINT ck_club_life_posts_type CHECK (type IN ('announcement', 'activity', 'achievement', 'news', 'general'))
);

CREATE INDEX idx_club_life_posts_type ON club_life_posts(type) WHERE deleted = FALSE;
CREATE INDEX idx_club_life_posts_date ON club_life_posts(date DESC) WHERE deleted = FALSE;
CREATE INDEX idx_club_life_posts_author ON club_life_posts(author_id);
CREATE INDEX idx_club_life_posts_created ON club_life_posts(created_at DESC) WHERE deleted = FALSE;

CREATE TABLE club_life_votes (
  id SERIAL PRIMARY KEY,
  post_id INTEGER NOT NULL REFERENCES club_life_posts(id) ON DELETE CASCADE,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  vote_type VARCHAR(10) NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  CONSTRAINT ck_club_life_votes_type CHECK (vote_type IN ('up', 'down')),
  CONSTRAINT uq_club_life_vote UNIQUE (post_id, user_id)
);

CREATE INDEX idx_club_life_votes_post ON club_life_votes(post_id);
CREATE INDEX idx_club_life_votes_user ON club_life_votes(user_id);

CREATE TABLE club_life_comments (
  id SERIAL PRIMARY KEY,
  post_id INTEGER NOT NULL REFERENCES club_life_posts(id) ON DELETE CASCADE,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  content TEXT NOT NULL,
  parent_comment_id INTEGER REFERENCES club_life_comments(id) ON DELETE CASCADE,
  edited BOOLEAN NOT NULL DEFAULT FALSE,
  edited_at TIMESTAMPTZ,
  deleted BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_club_life_comments_post ON club_life_comments(post_id) WHERE deleted = FALSE;
CREATE INDEX idx_club_life_comments_user ON club_life_comments(user_id);
CREATE INDEX idx_club_life_comments_parent ON club_life_comments(parent_comment_id) WHERE parent_comment_id IS NOT NULL;

CREATE TABLE club_life_comment_likes (
  id SERIAL PRIMARY KEY,
  comment_id INTEGER NOT NULL REFERENCES club_life_comments(id) ON DELETE CASCADE,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  CONSTRAINT uq_club_life_comment_like UNIQUE (comment_id, user_id)
);

CREATE INDEX idx_club_life_comment_likes_comment ON club_life_comment_likes(comment_id);
CREATE INDEX idx_club_life_comment_likes_user ON club_life_comment_likes(user_id);

-- ======================================
-- STEP 7: CREATE CONVERSATIONS & MESSAGES
-- ======================================
CREATE TABLE conversations (
  id SERIAL PRIMARY KEY,
  is_group BOOLEAN NOT NULL DEFAULT FALSE,
  group_name VARCHAR(255),
  last_message_timestamp TIMESTAMPTZ,
  deleted BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_conversations_last_message ON conversations(last_message_timestamp DESC) WHERE deleted = FALSE;

CREATE TABLE conversation_participants (
  id SERIAL PRIMARY KEY,
  conversation_id INTEGER NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  last_read_at TIMESTAMPTZ,
  joined_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  left_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  CONSTRAINT uq_conversation_participant UNIQUE (conversation_id, user_id)
);

CREATE INDEX idx_conversation_participants_conv ON conversation_participants(conversation_id);
CREATE INDEX idx_conversation_participants_user ON conversation_participants(user_id);
CREATE INDEX idx_conversation_participants_active ON conversation_participants(user_id) WHERE left_at IS NULL;

CREATE TABLE messages (
  id SERIAL PRIMARY KEY,
  conversation_id INTEGER NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
  sender_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  content TEXT NOT NULL,
  type VARCHAR(20) NOT NULL DEFAULT 'text',
  media_url VARCHAR(500),
  deleted BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  CONSTRAINT ck_messages_type CHECK (type IN ('text', 'image', 'file', 'system'))
);

CREATE INDEX idx_messages_conversation ON messages(conversation_id) WHERE deleted = FALSE;
CREATE INDEX idx_messages_sender ON messages(sender_id);
CREATE INDEX idx_messages_created ON messages(created_at DESC);
CREATE INDEX idx_messages_conversation_created ON messages(conversation_id, created_at DESC) WHERE deleted = FALSE;

-- ======================================
-- STEP 8: CREATE MEDIA & SPONSORS
-- ======================================
CREATE TABLE media (
  id SERIAL PRIMARY KEY,
  title VARCHAR(255) NOT NULL,
  url VARCHAR(500) NOT NULL,
  type VARCHAR(50) NOT NULL,
  deleted BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_media_type ON media(type) WHERE deleted = FALSE;

CREATE TABLE sponsors (
  id SERIAL PRIMARY KEY,
  name VARCHAR(255) NOT NULL,
  logo VARCHAR(500),
  website VARCHAR(500),
  description TEXT,
  deleted BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_sponsors_deleted ON sponsors(deleted) WHERE deleted = FALSE;

-- ======================================
-- STEP 9: INSERT DEFAULT ADMIN USER
-- ======================================
INSERT INTO users (
  first_name, last_name, email, password, field, year, 
  role, is_bureau, status
) VALUES (
  'Admin',
  'RadioISTIC',
  'admin@radioistic.tn',
  '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5aqK5X8/1R2fi', -- admin123456
  'GLSI',
  3,
  'admin',
  TRUE,
  'active'
);

COMMIT;

-- Validation
SELECT 'Database reset completed successfully!' as status;
SELECT 'Total tables created: ' || COUNT(*) as info FROM information_schema.tables WHERE table_schema = 'public' AND table_type = 'BASE TABLE';
SELECT 'Admin user created: ' || email as info FROM users WHERE role = 'admin';
