# Radio Istic Backend - GitHub Copilot Instructions

## Project Overview
You are working on the Radio Istic club platform backend - a FastAPI application for managing a radio club at ISTIC university with:
- Members portal with public/hidden bureau profiles
- Events system (registration, waitlist, comments, gallery)
- Club life feed (posts, votes, comments)
- Real-time messaging (private/group chats)
- Media & podcasts (YouTube/Spotify/Instagram integration)
- Bureau analytics dashboard
- Sponsors management

**Live Frontend:** https://radioistic.netlify.app/

## Project Structure
```
radio-istic-api/
├── db/
│   ├── base.py              # SQLAlchemy Base
│   ├── session.py           # Database session management
│   ├── init_db.py           # Database initialization
│   └── check_enums.py       # ENUM validation (to be removed)
├── endpoints/               # FastAPI route handlers
├── exceptions/              # Custom exception handlers
├── models/                  # SQLAlchemy ORM models
├── repository/              # Data access layer (optional)
├── schemas/                 # Pydantic validation schemas
├── uploads/                 # File upload directory
├── utils/                   # Helper functions
├── main.py                  # FastAPI application entry
└── requirements.txt
```

## 🚨 CRITICAL GLOBAL RULES (NEVER BREAK)

### 1. NO POSTGRESQL ENUM TYPES
**NEVER use PostgreSQL ENUM.** Always use:
- **TEXT/VARCHAR with CHECK constraints** for fields with <10 options
- **Lookup tables** for fields with many options or that change frequently

❌ BAD:
```python
from sqlalchemy import Enum as SQLEnum
role = Column(SQLEnum(UserRole, name="userrole"), nullable=False)
```

✅ GOOD:
```python
from sqlalchemy import CheckConstraint
role = Column(String(20), nullable=False)
__table_args__ = (
    CheckConstraint("role IN ('member', 'admin', 'moderator')", name="ck_user_role"),
)
```

### 2. ALL TABLES MUST HAVE
```python
id = Column(Integer, primary_key=True, index=True, autoincrement=True)
created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)
deleted = Column(Boolean, default=False, nullable=False)
```

### 3. FOREIGN KEY RULES
- Use **CASCADE** for child records (comments, votes, participants)
- Use **RESTRICT** or **NO ACTION** for protected entities (users, events)
- Always index foreign keys

### 4. PYDANTIC SCHEMAS
- Use `Literal[...]` instead of Python Enum for responses
- Use `from_attributes = True` (not `orm_mode`)
- Separate Create/Update/Response schemas
- Add field validators for business logic
- Parse JSON strings from database when needed

### 5. API ENDPOINTS
- Use proper HTTP status codes (201 for create, 204 for delete)
- Implement soft deletes (never hard delete)
- Use pagination for lists (page, page_size)
- Return aggregated data (vote counts, comment counts) efficiently
- Implement proper authorization checks
- All list endpoints require authentication

### 6. NAMING CONVENTIONS
- **snake_case** for all database columns, Python variables, file names
- **PascalCase** for classes (models, schemas)
- **UPPER_CASE** for constants
- Descriptive names: `event_participants` not `ep`

### 7. PERFORMANCE
- Add indexes on foreign keys, filter columns, sort columns
- Use `SELECT FOR UPDATE` for concurrent operations (event registration)
- Eager load relationships with `joinedload()` to prevent N+1 queries
- Use aggregation functions instead of counting in Python

### 8. JSON FIELDS IN DATABASE
- For array/object fields stored as TEXT, convert to JSON in repository layer:
```python
# When saving
if 'skills' in data and data['skills'] is not None:
    data['skills'] = json.dumps(data['skills'])

# When loading (in Pydantic schema)
@model_validator(mode='before')
@classmethod
def parse_json_fields(cls, data: Any) -> Any:
    if isinstance(data, dict) and 'skills' in data:
        if isinstance(data['skills'], str):
            data['skills'] = json.loads(data['skills']) if data['skills'] else None
    return data
```

---

## 📋 BUSINESS RULES

### Members Portal
- Normal members can see each other's profiles (full name, field, year, avatar, points)
- **Bureau members' profiles are HIDDEN from public listing**
- Users CAN message bureau members (they appear in conversation searches)
- Bureau can see all member profiles
- Points are earned through event participation and activity
- New users start with status='pending', admin must activate them

### Events System
- Event fields: title, description, category, date, location, capacity, price, image, organizer
- Registration: first-come-first-served up to capacity
- Waitlist: automatic when event is full (is_waitlist flag in event_participants)
- Comments: nested (replies supported via parent_comment_id), likes on comments
- Gallery: array of image URLs
- Users can cancel registration (promotes waitlist person to registered)

### Club Life (Activity Feed)
- Post types: announcement, activity, achievement, news, general
- Only **bureau members can create posts**
- All members can vote (up/down) and comment
- One vote per user per post (stored as JSON: {user_id: "up"/"down"})
- Comments support nested replies (parent_comment_id)
- Comments can be liked (comment_likes junction table)

### Messaging
- Private conversations (2 users) and group chats
- Message types: text, image, file
- Read receipts: MessageRead table tracks who read which message
- Unread count calculated per conversation per user
- Soft delete messages

### Bureau Panel (Admin Dashboard)
- Only bureau users can access (require_bureau dependency)
- Features:
  - Top members by points (leaderboard)
  - Member statistics by field, year, status
  - Upcoming events
  - Activity management

### Authentication
- JWT tokens with 7-day expiry
- Token contains: sub (email), user_id
- Password hashed with bcrypt (72-byte limit enforced in schemas)
- Dependency: `get_current_user` validates token and checks user.status == active

---

## 🔧 CODE GENERATION RULES

### When generating SQLAlchemy models:
```python
from sqlalchemy import Column, Integer, String, Text, Boolean, ForeignKey, CheckConstraint, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from db.base import Base

class Example(Base):
    __tablename__ = "examples"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    status = Column(String(20), nullable=False, default="active")
    deleted = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)
    
    # Relationships
    items = relationship("RelatedModel", back_populates="example")
    
    __table_args__ = (
        CheckConstraint("status IN ('active', 'inactive', 'pending')", name="ck_example_status"),
        Index("idx_example_status", "status", postgresql_where=text("deleted = false")),
    )
```

### When generating Pydantic schemas:
```python
from pydantic import BaseModel, Field, field_validator, model_validator
from typing import Optional, Literal, Any
from datetime import datetime
import json

StatusType = Literal['active', 'inactive', 'pending']

class ExampleCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    status: StatusType = Field(default='active')
    
    @field_validator('name')
    @classmethod
    def name_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError('Name cannot be empty')
        return v.strip()

class ExampleResponse(BaseModel):
    id: int
    name: str
    status: StatusType
    created_at: datetime
    
    @model_validator(mode='before')
    @classmethod
    def parse_json_fields(cls, data: Any) -> Any:
        # Handle JSON fields from database
        if isinstance(data, dict):
            # Parse if stored as JSON string
            pass
        return data
    
    class Config:
        from_attributes = True
```

### When generating FastAPI endpoints:
```python
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from db.session import get_db
from utils.dependencies import get_current_user, require_bureau
from models.user import User
from models.example import Example
from schemas.example import ExampleCreate, ExampleResponse, ExampleListResponse

router = APIRouter(prefix="/examples", tags=["Examples"])

@router.get("", response_model=ExampleListResponse)
def list_examples(
    status: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get list of examples with filtering and pagination."""
    query = db.query(Example).filter(Example.deleted == False)
    
    if status:
        query = query.filter(Example.status == status)
    
    total = query.count()
    items = query.order_by(Example.created_at.desc()).offset((page-1)*page_size).limit(page_size).all()
    
    return {"items": items, "total": total, "page": page, "page_size": page_size}

@router.post("", response_model=ExampleResponse, status_code=status.HTTP_201_CREATED)
def create_example(
    data: ExampleCreate,
    current_user: User = Depends(require_bureau),
    db: Session = Depends(get_db)
):
    """Create new example (bureau only)."""
    new_item = Example(**data.model_dump())
    db.add(new_item)
    db.commit()
    db.refresh(new_item)
    return new_item

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_example(
    id: int,
    current_user: User = Depends(require_bureau),
    db: Session = Depends(get_db)
):
    """Soft delete example (bureau only)."""
    item = db.query(Example).filter(Example.id == id, Example.deleted == False).first()
    if not item:
        raise HTTPException(status_code=404, detail="Not found")
    
    item.deleted = True
    db.commit()
    return None
```

### When generating repository layer:
```python
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from models.example import Example
from exceptions.handlers import NoDataFound, DatabaseError
import json

class ExampleRepository:
    """Repository for Example model CRUD operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create(self, data: Dict[str, Any]) -> Example:
        """Create new example."""
        try:
            # Convert JSON fields if needed
            if 'array_field' in data and data['array_field'] is not None:
                data['array_field'] = json.dumps(data['array_field'])
            
            item = Example(**data)
            self.db.add(item)
            self.db.commit()
            self.db.refresh(item)
            return item
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Failed to create: {str(e)}")
    
    def get_by_id(self, id: int) -> Example:
        """Get by ID."""
        item = self.db.query(Example).filter(
            Example.id == id,
            Example.deleted == False
        ).first()
        
        if not item:
            raise NoDataFound(f"Example with id {id} not found")
        
        return item
```

---

## 🎯 SPECIFIC PROMPTS FOR EACH COMPONENT

### For `models/` files:
"Create SQLAlchemy model for [entity] with proper relationships, indexes, CHECK constraints instead of ENUMs, soft delete, timestamps, and foreign keys with appropriate CASCADE/RESTRICT rules."

### For `schemas/` files:
"Create Pydantic schemas for [entity]: Create (for POST), Update (for PATCH), Response (for GET), and ListResponse (for paginated lists). Use Literal instead of Enum. Add field validators. Handle JSON fields from database."

### For `endpoints/` files:
"Create FastAPI router for [entity] with CRUD operations, pagination, filtering, soft delete, proper HTTP status codes (201, 204), authorization checks (require_bureau for admin actions), and efficient queries."

### For `repository/` files:
"Create repository class for [entity] with CRUD methods, JSON field conversion in create/update, proper exception handling, and efficient queries with relationships."

---

## ⚠️ COMMON MISTAKES TO AVOID

1. **Using PostgreSQL ENUM** ❌ (use CHECK constraints)
2. **Hard deleting records** ❌ (always soft delete with deleted=True)
3. **Missing indexes on foreign keys** ❌
4. **N+1 queries** ❌ (use joinedload)
5. **Not filtering deleted records** ❌ (always add deleted=False)
6. **Missing pagination on list endpoints** ❌
7. **Using Python Enum in Pydantic responses** ❌ (use Literal)
8. **Forgetting to convert JSON fields** ❌ (convert in repository/schemas)
9. **Missing authentication on endpoints** ❌ (all endpoints need get_current_user)
10. **Wrong HTTP status codes** ❌ (201 for create, 204 for delete)

---

## 📚 TECH STACK REFERENCE

- **Python 3.10+**
- **FastAPI 0.104.1**
- **SQLAlchemy 2.0.23** (ORM)
- **Pydantic 2.5.0** (validation)
- **PostgreSQL 17** (database)
- **psycopg2-binary** (PostgreSQL adapter)
- **python-jose[cryptography]** (JWT)
- **passlib[bcrypt]** (password hashing)
- **uvicorn 0.24.0** (ASGI server)

---

## 🔐 AUTHENTICATION & AUTHORIZATION

### Current Implementation
```python
# JWT token structure
{
    "sub": "user@email.com",  # User email
    "user_id": 123,            # User ID (use this for lookups)
    "exp": 1234567890,         # Expiration
    "iat": 1234567890          # Issued at
}

# Dependencies
from utils.dependencies import get_current_user, require_bureau, require_admin

# Usage in endpoints
def endpoint(current_user: User = Depends(get_current_user)):  # Any authenticated user
def endpoint(current_user: User = Depends(require_bureau)):    # Bureau members only
def endpoint(current_user: User = Depends(require_admin)):     # Admin only
```

---

## 🎓 KEY PATTERNS IN THIS PROJECT

### 1. Soft Delete Pattern
Always query with `deleted == False`:
```python
query = db.query(Model).filter(Model.deleted == False)
```

### 2. JSON Fields Pattern
Store as TEXT, convert in repository:
```python
# Repository
data['skills'] = json.dumps(data['skills']) if data['skills'] else None

# Schema
@model_validator(mode='before')
def parse_json(cls, data):
    if 'skills' in data and isinstance(data['skills'], str):
        data['skills'] = json.loads(data['skills'])
    return data
```

### 3. Pagination Pattern
```python
skip = (page - 1) * page_size
total = query.count()
items = query.offset(skip).limit(page_size).all()
return {"items": items, "total": total, "page": page, "page_size": page_size}
```

### 4. Bureau-Only Actions Pattern
```python
@router.post("/", status_code=201)
def create(
    data: CreateSchema,
    current_user: User = Depends(require_bureau),
    db: Session = Depends(get_db)
):
    # Only bureau members can access
```

---

## 📊 DATABASE MIGRATION ROADMAP

### Current State Analysis

**Tables with Issues:**
1. ✅ `users` - Has ENUM (userrole, userstatus, fieldofstudy) - needs migration
2. ✅ `events` - Has ENUM (eventcategory, eventstatus) - needs migration
3. ✅ `event_participants` - OK structure, needs soft delete column
4. ✅ `comments` - OK for events, needs club_life version
5. ✅ `comment_likes` - OK structure, missing primary key
6. ❌ `club_life_events` - **CRITICAL**: Uses JSON for votes/comments (not normalized)
7. ✅ `conversations` - Needs soft delete column
8. ✅ `conversation_participants` - Missing last_read_at column
9. ✅ `messages` - Has ENUM (messagetype) - needs migration
10. ❌ `message_reads` - Redundant table (remove, use conversation_participants.last_read_at)
11. ✅ `media` - Missing fields (thumbnail_url, platform, external_id, etc.)
12. ✅ `sponsors` - OK structure

**Missing Tables:**
- `club_life_posts` (replaces club_life_events)
- `club_life_votes` (normalized from JSON)
- `club_life_comments` (normalized from JSON)
- `club_life_comment_likes`
- `notifications` (for user notifications)
- `activity_logs` (for bureau analytics)
- `user_status` (online/offline tracking)
- `user_settings` (preferences)
- `group_admins` (for group messaging)
- `media_sync_status` (track external API syncs)

### Migration Phases

**PHASE 1: Critical Fixes (Week 1)**
- Remove all PostgreSQL ENUMs from users, events, messages
- Add soft delete columns to all tables
- Normalize club_life_events JSON → proper tables
- Remove message_reads table
- Add missing timestamps (updated_at)

**PHASE 2: New Features (Week 2)**
- Add notifications system
- Add activity_logs for bureau panel
- Add user_settings table
- Add user_status for online tracking
- Add group_admins for messaging
- Enhance media table

**PHASE 3: Optimizations (Week 3)**
- Add indexes on foreign keys
- Add composite indexes for common queries
- Add partial indexes (WHERE deleted = FALSE)
- Optimize N+1 query patterns

**PHASE 4: Validation (Week 4)**
- Validate no ENUMs remain
- Validate all tables have required columns
- Validate foreign keys have indexes
- Performance testing
- Deploy to production

### Critical Migration Examples

**Remove ENUM from Users Table:**
```sql
-- Step 1: Add TEXT columns
ALTER TABLE users 
  ADD COLUMN role_new VARCHAR(20),
  ADD COLUMN status_new VARCHAR(20),
  ADD COLUMN field_new VARCHAR(50);

-- Step 2: Copy data
UPDATE users SET role_new = role::text;
UPDATE users SET status_new = status::text;
UPDATE users SET field_new = field::text;

-- Step 3: Drop old ENUM columns
ALTER TABLE users DROP COLUMN role;
ALTER TABLE users DROP COLUMN status;
ALTER TABLE users DROP COLUMN field;

-- Step 4: Rename new columns
ALTER TABLE users RENAME COLUMN role_new TO role;
ALTER TABLE users RENAME COLUMN status_new TO status;
ALTER TABLE users RENAME COLUMN field_new TO field;

-- Step 5: Add CHECK constraints
ALTER TABLE users ADD CONSTRAINT ck_users_role 
  CHECK (role IN ('member', 'admin', 'moderator', 'bureau'));

ALTER TABLE users ADD CONSTRAINT ck_users_status 
  CHECK (status IN ('pending', 'active', 'suspended', 'inactive'));

-- Step 6: Drop ENUM types
DROP TYPE IF EXISTS userrole CASCADE;
DROP TYPE IF EXISTS userstatus CASCADE;
DROP TYPE IF EXISTS fieldofstudy CASCADE;

-- Step 7: Add indexes
CREATE INDEX idx_users_role ON users(role) WHERE deleted = FALSE;
CREATE INDEX idx_users_status ON users(status) WHERE deleted = FALSE;
```

**Normalize Club Life JSON:**
```sql
-- Create normalized tables
CREATE TABLE club_life_posts (
  id SERIAL PRIMARY KEY,
  type VARCHAR(50) NOT NULL CHECK (type IN ('announcement', 'activity', 'achievement', 'news', 'general')),
  title VARCHAR(200) NOT NULL,
  description TEXT,
  date DATE,
  author_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  deleted BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE club_life_votes (
  id SERIAL PRIMARY KEY,
  post_id INTEGER NOT NULL REFERENCES club_life_posts(id) ON DELETE CASCADE,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  vote_type VARCHAR(10) NOT NULL CHECK (vote_type IN ('up', 'down')),
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  CONSTRAINT uq_club_life_votes_post_user UNIQUE (post_id, user_id)
);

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

-- Migrate data from JSON
INSERT INTO club_life_votes (post_id, user_id, vote_type, created_at)
SELECT 
  e.id as post_id,
  (jsonb_each.key)::integer as user_id,
  jsonb_each.value#>>'{}' as vote_type,
  e.created_at
FROM club_life_events e,
LATERAL jsonb_each(e.user_votes::jsonb) AS jsonb_each
WHERE jsonb_each.value#>>'{}' IN ('up', 'down')
ON CONFLICT (post_id, user_id) DO NOTHING;
```

**Add Notifications System:**
```sql
CREATE TABLE notifications (
  id SERIAL PRIMARY KEY,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  type VARCHAR(50) NOT NULL CHECK (type IN (
    'event_reminder', 'event_announcement', 'event_registration',
    'message_received', 'comment_reply', 'post_like',
    'system_announcement', 'welcome', 'other'
  )),
  title VARCHAR(200) NOT NULL,
  message TEXT NOT NULL,
  link VARCHAR(500),
  read BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_notifications_user ON notifications(user_id);
CREATE INDEX idx_notifications_read ON notifications(user_id, read);
CREATE INDEX idx_notifications_created ON notifications(created_at DESC);
```

**Add Activity Logs (Bureau Panel):**
```sql
CREATE TABLE activity_logs (
  id SERIAL PRIMARY KEY,
  user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
  action VARCHAR(100) NOT NULL,
  entity_type VARCHAR(50),
  entity_id INTEGER,
  details JSONB,
  ip_address INET,
  user_agent TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_activity_logs_user ON activity_logs(user_id);
CREATE INDEX idx_activity_logs_action ON activity_logs(action);
CREATE INDEX idx_activity_logs_created ON activity_logs(created_at DESC);
```

### Migration Safety Procedures

**Before Each Migration:**
1. Backup database: `pg_dump -U postgres radioistic > backup_$(date +%Y%m%d_%H%M%S).sql`
2. Test on staging environment first
3. Create rollback script for each migration
4. Document expected downtime (if any)
5. Schedule during low-traffic hours

**After Each Migration:**
1. Run validation queries (check ENUMs removed, columns exist)
2. Check application logs for errors
3. Test critical API endpoints
4. Monitor database performance
5. Verify data integrity

**Emergency Rollback:**
```bash
# Restore from backup
psql -U postgres radioistic < backup_YYYYMMDD_HHMMSS.sql

# Or run specific rollback script
psql -U postgres radioistic < rollback_XXX.sql
```

### Validation Queries

**Check for remaining ENUMs:**
```sql
SELECT n.nspname as schema, t.typname as enum_name
FROM pg_type t 
JOIN pg_namespace n ON t.typnamespace = n.oid
WHERE t.typtype = 'e';
-- Should return empty after Phase 1
```

**Check all tables have required columns:**
```sql
SELECT 
  table_name,
  CASE WHEN EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = t.table_name AND column_name = 'id') THEN 'YES' ELSE 'NO' END as has_id,
  CASE WHEN EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = t.table_name AND column_name = 'created_at') THEN 'YES' ELSE 'NO' END as has_created_at,
  CASE WHEN EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = t.table_name AND column_name = 'updated_at') THEN 'YES' ELSE 'NO' END as has_updated_at,
  CASE WHEN EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = t.table_name AND column_name = 'deleted') THEN 'YES' ELSE 'NO' END as has_deleted
FROM information_schema.tables t
WHERE table_schema = 'public' AND table_type = 'BASE TABLE';
```

**Check foreign keys have indexes:**
```sql
SELECT
  tc.table_name,
  kcu.column_name,
  CASE WHEN EXISTS (
    SELECT 1 FROM pg_indexes 
    WHERE tablename = tc.table_name 
    AND indexdef LIKE '%' || kcu.column_name || '%'
  ) THEN 'YES' ELSE 'NO' END as has_index
FROM information_schema.table_constraints tc
JOIN information_schema.key_column_usage kcu 
  ON tc.constraint_name = kcu.constraint_name
WHERE tc.constraint_type = 'FOREIGN KEY';
```

### Migration Checklist

**Phase 1: Critical Fixes**
- [x] Migration 1.1: Remove ENUMs from users table ✅ COMPLETED
- [x] Migration 1.2: Remove ENUMs from events table ✅ COMPLETED
- [x] Migration 1.3: Remove ENUMs from messages table ✅ COMPLETED
- [ ] Migration 1.4: Normalize club_life_events (JSON → tables) - IN PROGRESS
- [ ] Migration 1.5: Add soft delete to all tables
- [ ] Migration 1.6: Remove message_reads table
- [ ] Validation: No ENUMs remain in database
- [ ] Update SQLAlchemy models to match new schema
- [ ] Update Pydantic schemas (Literal instead of Enum)

**Phase 2: New Features**
- [ ] Migration 2.1: Create notifications table
- [ ] Migration 2.2: Create activity_logs table
- [ ] Migration 2.3: Create user_settings table
- [ ] Migration 2.4: Create user_status table (online tracking)
- [ ] Migration 2.5: Create group_admins table
- [ ] Migration 2.6: Enhance media table (add columns)
- [ ] Migration 2.7: Create media_sync_status table
- [ ] Create new API endpoints for features
- [ ] Update frontend to use new features

**Phase 3: Optimizations**
- [ ] Migration 3.1: Add indexes on all foreign keys
- [ ] Migration 3.2: Add composite indexes (status+date, etc.)
- [ ] Migration 3.3: Add partial indexes (WHERE deleted = FALSE)
- [ ] Fix N+1 queries with joinedload()
- [ ] Use aggregation functions (COUNT, SUM in SQL)
- [ ] Performance testing with realistic data volume

**Phase 4: Validation & Deployment**
- [ ] Run all validation queries
- [ ] Test all API endpoints
- [ ] Load testing (100+ concurrent users)
- [ ] Backup production database
- [ ] Deploy to production
- [ ] Monitor for 24 hours
- [ ] Update documentation

### When Generating Migration Code:

**DO:**
- ✅ Use VARCHAR with CHECK constraints instead of ENUM
- ✅ Add NOT NULL constraints where appropriate
- ✅ Create indexes on foreign keys immediately
- ✅ Add timestamps (created_at, updated_at) to all tables
- ✅ Add soft delete (deleted BOOLEAN) to all tables
- ✅ Use CASCADE for child records, RESTRICT for protected entities
- ✅ Test migration on copy of production data
- ✅ Create rollback script for each migration

**DON'T:**
- ❌ Use PostgreSQL ENUM types (ever)
- ❌ Hard delete records (use soft delete)
- ❌ Store arrays/objects as JSON in production tables
- ❌ Forget to add indexes on foreign keys
- ❌ Run migrations without backup
- ❌ Skip validation queries after migration
- ❌ Deploy migrations without testing on staging

---

## 🎯 GITHUB COPILOT FIX PROMPTS

### Quick Start Commands

**Generate migration to remove ENUMs:**
```
@workspace Generate SQL migration to remove all PostgreSQL ENUM types from users, events, and messages tables. Replace with VARCHAR + CHECK constraints following Radio Istic ENUM-free architecture.
```

**Fix Pydantic schemas:**
```
@workspace Review all schema files and replace Python Enum with Literal types. Ensure from_attributes=True (not orm_mode) for Pydantic v2.
```

**Fix event registration concurrency:**
```
@workspace Fix event registration endpoint to use SELECT FOR UPDATE for capacity checking and waitlist logic. Include transaction management.
```

**Normalize club_life JSON:**
```
@workspace Generate migration to convert club_life_events table from JSON (user_votes, comments) to normalized tables (club_life_votes, club_life_comments).
```

### Code Review Prompts

**Review models:**
```
@workspace Review all SQLAlchemy models in models/ folder. Check for: ENUM usage, missing deleted column, missing updated_at, missing indexes, improper foreign key CASCADE rules. Generate fixes.
```

**Review endpoints:**
```
@workspace Review all API endpoints. Check for: missing WHERE deleted=FALSE, missing pagination, N+1 queries, missing authorization, hard deletes, improper status codes. Generate fixes.
```

**Review schemas:**
```
@workspace Review all Pydantic schemas. Check for: Python Enum usage (should be Literal), orm_mode (should be from_attributes), missing validators, not separated into Create/Update/Response. Generate fixes.
```

### Specific Feature Prompts

**Event system with concurrency:**
```
@workspace Create event registration system with SELECT FOR UPDATE, capacity checking, waitlist promotion on cancellation, and race condition prevention.
```

**Club life normalized:**
```
@workspace Create club life endpoints using normalized tables (club_life_posts, club_life_votes, club_life_comments) with efficient aggregation queries and nested comment support.
```

**Bureau profile visibility:**
```
@workspace Implement bureau profile hiding: bureau members not shown in public member list, but can be messaged. Include authorization checks.
```

**Read receipts:**
```
@workspace Implement read receipts using conversation_participants.last_read_at with unread count calculation and WebSocket events.
```

---

END OF COPILOT INSTRUCTIONS
