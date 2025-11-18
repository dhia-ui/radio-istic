# Database Migrations - Radio ISTIC API

## Overview
This directory contains all database migrations to transition from PostgreSQL ENUM-based architecture to VARCHAR with CHECK constraints.

## Migration Phases

### Phase 1: Critical Fixes (Week 1)
- **1.1** Remove ENUMs from users table
- **1.2** Remove ENUMs from events table
- **1.3** Remove ENUMs from messages table
- **1.4** Normalize club_life (JSON → tables)
- **1.5** Add soft delete to remaining tables
- **1.6** Remove message_reads table

### Phase 2: New Features (Week 2)
- Notifications system
- Activity logs
- User settings
- Online status tracking
- Group admins
- Enhanced media

### Phase 3: Optimizations (Week 3)
- Additional indexes
- Composite indexes
- Query optimizations

### Phase 4: Validation (Week 4)
- Run validation queries
- Performance testing
- Production deployment

## Running Migrations

### Before Running ANY Migration:
```bash
# 1. Backup database
pg_dump -U postgres radioistic > backup_$(date +%Y%m%d_%H%M%S).sql

# 2. Test on staging first (if available)

# 3. Run migration
psql -U postgres radioistic < migrations/phase1_critical_fixes/migration_001_fix_users.sql
```

### After Each Migration:
```bash
# 1. Validate
psql -U postgres radioistic < migrations/validation/check_enums.sql

# 2. Test API endpoints
# Start server and test critical endpoints

# 3. Check logs for errors
```

### Emergency Rollback:
```bash
# Option 1: Restore from backup
psql -U postgres radioistic < backup_YYYYMMDD_HHMMSS.sql

# Option 2: Run rollback script
psql -U postgres radioistic < migrations/phase1_critical_fixes/rollback_001_fix_users.sql
```

## Migration Status

- [ ] Phase 1.1: Users ENUM removed
- [ ] Phase 1.2: Events ENUM removed
- [ ] Phase 1.3: Messages ENUM removed
- [ ] Phase 1.4: Club Life normalized
- [ ] Phase 1.5: Soft delete added
- [ ] Phase 1.6: message_reads removed
- [ ] Models updated
- [ ] Schemas updated
- [ ] All tests passing

## Important Notes

⚠️ **ALWAYS backup before running migrations**
⚠️ **Test on staging environment first**
⚠️ **Run migrations during low-traffic hours**
⚠️ **Have rollback scripts ready**
⚠️ **Validate after each migration**
