# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Memocards is a flashcard-based learning application with spaced repetition using the SM-2 algorithm. It consists of a FastAPI backend and a Next.js 15 frontend with TypeScript.

## Development Commands

### Backend (FastAPI + PostgreSQL)

Run commands from the `backend/` directory:

```bash
# Setup
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Database
cd app
alembic upgrade head                              # Apply migrations
alembic revision --autogenerate -m "description"  # Create migration
alembic downgrade -1                              # Rollback

# Run server
cd ..  # back to backend/
python run.py                                     # Start server
# or: uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Testing (run from backend/ directory)
pytest                                            # Run all tests
pytest ../tests/test_auth.py                      # Run specific test file
pytest --cov=app --cov-report=html               # With coverage

# Code quality
black app/                                        # Format code
flake8 app/                                       # Lint code
```

### Frontend (Next.js 15)

Run commands from the `frontend/` directory:

```bash
# Setup
yarn install

# Development
yarn dev          # Start dev server (http://localhost:3000)
yarn build        # Build for production
yarn start        # Start production server
yarn lint         # Run ESLint
```

### Database (PostgreSQL)

```bash
# Using Docker Compose (from project root)
docker-compose up -d

# Manual setup
createdb memocards
# or: psql -U postgres
# CREATE DATABASE memocards;
```

## Architecture

### Backend Structure (`backend/app/`)

**Three-layer architecture**: Routers → Services → Repositories

```
api/v1/routers/       # API endpoints (thin layer, validation only)
  ├── auth.py         # /auth/register, /login, /refresh, /me
  ├── decks.py        # /decks CRUD + official/public endpoints
  ├── cards.py        # /cards CRUD + bulk operations
  ├── learning.py     # /learning sessions, reviews, stats
  └── tts.py          # /tts TTS generation

services/             # Business logic (orchestrates repositories)
  ├── auth_service.py
  ├── deck_service.py
  ├── flashcard_service.py
  ├── learning_service.py
  ├── sm2_service.py  # Pure SM-2 algorithm (no DB dependencies)
  └── tts_service.py

repositories/         # Database access (queries only)
  ├── user_repository.py
  ├── deck_repository.py
  ├── flashcard_repository.py
  ├── progress_repository.py
  └── refresh_token_repository.py

models/               # SQLAlchemy ORM models
schemas/              # Pydantic request/response models
core/                 # Config, security, dependencies
db/                   # Database session management
```

**Key patterns:**
- **Routers** are thin: validate input, call services, return responses
- **Services** contain business logic: call multiple repositories, orchestrate operations
- **Repositories** handle database queries only: no business logic
- **SM-2 Service** is pure and stateless: can be tested independently

### Frontend Structure (`frontend/`)

**Next.js 15 App Router with internationalization (PL/EN)**

```
app/[locale]/          # Internationalized routes
  (auth)/              # Public routes
    ├── login/
    └── register/
  (dashboard)/         # Protected routes (require authentication)
    ├── dashboard/
    ├── learn/[deckId]/
    ├── deck/[deckId]/
    ├── browse/
    └── settings/

components/
  ├── ui/              # Reusable UI (shadcn/ui + Radix)
  ├── decks/           # Deck-specific components
  ├── learning/        # Learning flow components
  ├── layout/          # Navbar, Footer, etc.
  └── providers/       # Context providers

lib/
  ├── api.ts           # Typed API client (handles auth, errors)
  ├── token.ts         # Token storage/management
  └── utils.ts         # Helper functions

messages/              # i18n translations
  ├── en.json
  └── pl.json
```

**Key patterns:**
- All API calls go through `lib/api.ts` (centralized error handling, auth injection)
- Route groups `(auth)` and `(dashboard)` for layout organization
- `useTranslations()` hook for i18n in all components
- JWT tokens stored client-side, automatically injected in API requests

### Database Schema

**Core entities:**
- `users`: Authentication, roles (user/admin), plans (free/premium/pro), feature flags
- `refresh_tokens`: Secure token rotation (hashed storage)
- `decks`: User-owned, official (admin), or public; includes type, language pairs, card count
- `flashcards`: Front/back content, optional media (images/audio), JSONB metadata
- `user_card_progress`: SM-2 fields (repetition_count, ease_factor, interval, next_review_at)
- `learning_sessions`: Session tracking for analytics

### SM-2 Spaced Repetition Algorithm

Implemented in `backend/app/services/sm2_service.py` as a **pure, stateless service**:

**Grading scale (0-5):**
- 0-2: Incorrect (resets learning)
- 3-5: Correct (increases interval)

**Algorithm calculates:**
- Ease factor (quality of recall, starts at 2.5)
- Next interval (days until next review)
- Repetition count

**Key features:**
- Framework-agnostic: no database dependencies in SM-2 service
- Fallback mechanism: if no due cards, returns cards with low repetition/ease for immediate review
- Configurable via environment variables (thresholds, limits, max interval)

### Authentication Flow

1. **Registration**: `POST /api/v1/auth/register` → returns access_token + refresh_token
2. **Login**: `POST /api/v1/auth/login` → returns access_token + refresh_token
3. **Refresh**: `POST /api/v1/auth/refresh` → token rotation (old token invalidated, new pair issued)
4. **Protected routes**: Use `get_current_user` dependency (validates JWT, checks user is active)

**Security:**
- JWT tokens: 7-day expiration (configurable)
- Refresh tokens: 30-day expiration, hashed before storage, rotation on use
- Passwords: bcrypt hashing
- CORS: configurable per environment

### Testing

Tests are in `/tests` at project root, run from `backend/` directory:

```bash
pytest                    # All tests
pytest ../tests/test_auth.py  # Specific file
```

**Test setup (see `tests/conftest.py`):**
- Uses SQLite in-memory database (aiosqlite)
- Dependency override: `get_db` swapped for test DB
- Fixtures: `async_engine`, `client`
- JWT secret set to "testsecret" for tests

**Coverage:**
- Authentication (registration, login, refresh tokens)
- Deck creation, retrieval, access control
- Learning sessions and SM-2 algorithm
- User management

## Environment Variables

### Backend (`.env` in `backend/`)

**Required:**
- `DATABASE_URL`: PostgreSQL connection string (format: `postgresql+asyncpg://user:pass@host:port/dbname`)
- `JWT_SECRET`: Secret key for JWT tokens (required in production)

**Optional:**
- `OPENAI_API_KEY`: OpenAI API key for TTS features
- `CORS_ORIGINS`: JSON array or comma-separated list (default: `["http://localhost:3000"]`)
- `JWT_EXPIRATION_HOURS`: JWT expiration time (default: 168 = 7 days)
- `REFRESH_TOKEN_DAYS`: Refresh token expiration (default: 30 days)
- `LEARNING_FALLBACK_TARGET_REPETITION`: Target repetition for fallback (default: 3)
- `LEARNING_FALLBACK_TARGET_EASE_FACTOR`: Target ease factor (default: 2.0)
- `LEARNING_FALLBACK_LIMIT`: Max fallback cards (default: 50)
- `LEARNING_MAX_INTERVAL_DAYS`: Max scheduling interval (default: 30)

### Frontend (`.env.local` in `frontend/`)

**Required:**
- `NEXT_PUBLIC_BACKEND_URL`: Backend API base URL (e.g., `http://localhost:8000`)

## Important Implementation Notes

### When Adding New Backend Features

1. **Create model** in `models/` if new entity
2. **Create Pydantic schemas** in `schemas/` for request/response
3. **Create repository** in `repositories/` for database queries
4. **Create service** in `services/` for business logic
5. **Create router** in `api/v1/routers/` for API endpoints
6. **Register router** in `app/main.py`
7. **Create migration**: `cd backend/app && alembic revision --autogenerate -m "description"`
8. **Apply migration**: `alembic upgrade head`
9. **Write tests** in `/tests`

### When Modifying Database Schema

1. **Modify model** in `models/`
2. **Create migration** from `backend/app/`: `alembic revision --autogenerate -m "description"`
3. **Review migration file** in `app/alembic/versions/` (autogenerate may miss some changes)
4. **Apply migration**: `alembic upgrade head`
5. **Update repositories/services** if query logic changes
6. **Update schemas** if API contracts change

### When Adding Frontend Features

1. **Add types** to `lib/api.ts` if new data structures
2. **Add API methods** to `ApiClient` class in `lib/api.ts`
3. **Add translations** to `messages/en.json` and `messages/pl.json`
4. **Create components** in appropriate `components/` subdirectory
5. **Create page** in `app/[locale]/` with proper route group
6. **Use `useTranslations()`** for all user-facing text

### Internationalization (i18n)

The app uses `next-intl` with **cookie-based locale persistence**:

**How it works:**
- User's locale preference is stored in `NEXT_LOCALE` cookie (365-day expiration)
- Middleware automatically redirects users to their preferred locale
- When user changes language in settings or on auth pages, cookie is updated
- Locale is part of URL structure (`/en/*`, `/pl/*`) for SEO and sharing

**To change locale programmatically:**
```typescript
import { setCookie } from '@/lib/cookies';
import { useRouter, usePathname } from 'next/navigation';

const handleLanguageChange = (locale: string) => {
  setCookie('NEXT_LOCALE', locale, 365); // Persist preference
  const pathWithoutLocale = pathname?.replace(/^\/[^/]+/, '') || '/';
  router.push(`/${locale}${pathWithoutLocale}`);
};
```

**Language switcher component:**
- Reusable `<LanguageSwitcher />` component in `components/language-switcher.tsx`
- Currently used in login, registration, and settings pages
- Automatically handles cookie persistence and navigation

### When Working with the Learning System

The learning service (`backend/app/services/learning_service.py`) has a **fallback mechanism**:

- If no cards are due for review, it automatically returns cards with:
  - Low repetition count (< configured threshold)
  - Low ease factor (< configured threshold)
- This allows users to repeat decks immediately without waiting
- Configurable via environment variables (see above)
- Frontend doesn't need to handle this explicitly

### Async/Await Patterns

**Backend:**
- All database operations are async (SQLAlchemy with asyncpg)
- Use `AsyncSession` for database sessions
- Repository methods must be async and awaited
- Service methods orchestrating repositories must be async

**Database session management:**
- FastAPI dependency `get_db` provides session per request
- Session is automatically committed/rolled back
- Don't call `session.commit()` manually in repositories (handled by dependency)

### Common Pitfalls

1. **Don't put business logic in repositories**: Repositories should only handle database queries
2. **Don't skip dependency injection**: Use `Depends(get_db)` and `Depends(get_current_user)`
3. **Don't forget to register new routers** in `app/main.py`
4. **Test database is SQLite, production is PostgreSQL**: Some SQL differences may exist (rare with ORM)
5. **Alembic must be run from `backend/app/` directory**: Paths are relative to alembic.ini location
6. **Frontend API base URL must include protocol**: `http://localhost:8000`, not `localhost:8000`
7. **CORS origins must match exactly**: Include protocol and port (e.g., `http://localhost:3000`)

## Quick Reference

### API Endpoints

All endpoints prefixed with `/api/v1`:

- **Auth**: `/auth/register`, `/auth/login`, `/auth/refresh`, `/auth/me`, `/auth/me` (PATCH)
- **Decks**: `/decks` (CRUD), `/decks/official`, `/decks/public`, `/decks/{id}/copy`
- **Cards**: `/cards/deck/{deck_id}` (GET, POST, POST bulk), `/cards/{id}` (GET, PUT, DELETE)
- **Learning**: `/learning/session/{deck_id}`, `/learning/review`, `/learning/due-count`, `/learning/stats/{deck_id}`
- **TTS**: `/tts/generate`, `/tts/card`
- **Health**: `/health`, `/` (root info)

Interactive docs available at `/docs` when backend is running.

### Common Task Recipes

**Add a new API endpoint:**
1. Add Pydantic schemas in `schemas/`
2. Add repository methods in `repositories/`
3. Add service methods in `services/`
4. Add router endpoint in `api/v1/routers/`
5. Add tests in `/tests`

**Add a new database field:**
1. Modify model in `models/`
2. `cd backend/app && alembic revision --autogenerate -m "add field"`
3. Review and apply: `alembic upgrade head`
4. Update schemas, repositories, services as needed

**Add internationalization:**
1. Add keys to `frontend/messages/en.json` and `pl.json`
2. Use `useTranslations('namespace')` in components
3. Access with `t('key')`

**Debug authentication issues:**
- Check JWT_SECRET is set and consistent
- Check token expiration (default 7 days)
- Check CORS_ORIGINS includes frontend URL with protocol
- Verify user is active (`is_active=True`)
