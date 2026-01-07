# Migration Guide: MongoDB to PostgreSQL

This document outlines the migration from the previous MongoDB/NoSQL implementation to the new PostgreSQL-based architecture.

## Key Changes

### 1. Database Layer
- **Before**: MongoDB with Motor (async driver)
- **After**: PostgreSQL with SQLAlchemy (async) + Alembic migrations

### 2. Project Structure
- **Before**: Flat structure with `models/`, `repositories/`, `routers/` at root
- **After**: Organized `app/` directory with clear separation:
  - `app/models/` - SQLAlchemy ORM models
  - `app/schemas/` - Pydantic request/response models
  - `app/repositories/` - Database access layer
  - `app/services/` - Business logic
  - `app/api/v1/routers/` - API endpoints

### 3. Models
- **Before**: Pydantic models used as data models
- **After**: 
  - SQLAlchemy models for database (`app/models/`)
  - Pydantic schemas for API I/O (`app/schemas/`)

### 4. Repositories
- **Before**: MongoDB collection operations
- **After**: SQLAlchemy async queries with proper relationships

### 5. Services
- **Before**: Services instantiated repositories without DB session
- **After**: Services receive DB session via dependency injection

### 6. SM-2 Algorithm
- **Before**: Mixed with learning service
- **After**: Isolated in `app/services/sm2_service.py` (pure algorithm, no DB)

## Migration Steps

### 1. Database Setup
```bash
# Create PostgreSQL database
createdb memocards

# Update .env with DATABASE_URL
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/memocards
```

### 2. Run Migrations
```bash
cd app
alembic upgrade head
```

### 3. Data Migration (if needed)
If you have existing MongoDB data, you'll need to:
1. Export data from MongoDB
2. Transform to match new schema
3. Import to PostgreSQL

### 4. Update Environment
- Remove `MONGO_URL` and `DB_NAME`
- Add `DATABASE_URL`
- Update other env vars as needed

## Breaking Changes

### API Changes
- Field names changed:
  - `user_id` → `owner_id` (in Deck responses)
  - `learning_type` → `deck_type`
  - `next_review_date` → `next_review_at`
  - `last_reviewed` → `last_review_at`

### Model Changes
- User model: `password_hash` instead of `password_hash`
- Deck model: `owner_id` (nullable) instead of `user_id`
- Progress model: Uses `date` for `next_review_at` instead of `datetime`

## Testing

After migration:
1. Test authentication (register/login)
2. Test deck CRUD operations
3. Test card CRUD operations
4. Test learning/review flow
5. Verify SM-2 algorithm calculations

## Rollback

If you need to rollback:
1. Keep old code in a branch
2. Restore MongoDB connection
3. Revert database changes

## Notes

- All timestamps are now timezone-aware (UTC)
- Foreign keys enforce referential integrity
- Unique constraints prevent duplicate progress records
- Cascade deletes handle cleanup automatically

