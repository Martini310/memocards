# Memocards Backend

FastAPI backend for the Memocards flashcard learning application with spaced repetition using the SM-2 algorithm.

## Architecture

- **FastAPI**: Modern async web framework with automatic OpenAPI documentation
- **PostgreSQL**: Primary database with async SQLAlchemy 2.0+
- **Alembic**: Database migrations
- **JWT Authentication**: Token-based auth with refresh token rotation
- **SM-2 Algorithm**: Spaced repetition implementation for optimal learning
- **OpenAI TTS**: Optional text-to-speech integration for language learning

## Project Structure

```
backend/
  app/
    main.py                 # FastAPI application entry point
    core/
      config.py            # Settings and configuration (Pydantic v2)
      security.py          # Password hashing, JWT token handling
      dependencies.py      # FastAPI dependencies (auth, DB session)
      rate_limiter.py      # Rate limiting interface (placeholder)
    db/
      base.py              # SQLAlchemy base and mixins
      session.py           # Async database session management
    models/                # SQLAlchemy ORM models
      user.py              # User model with roles, plans, limits
      deck.py              # Deck model with types and visibility
      flashcard.py         # Flashcard model with media support
      progress.py          # UserCardProgress (SM-2 data) + LearningSession
      refresh_token.py     # Refresh token for token rotation
    schemas/               # Pydantic request/response models
      auth.py              # Authentication schemas
      deck.py              # Deck CRUD schemas
      flashcard.py         # Flashcard CRUD schemas
      learning.py          # Learning session schemas
    repositories/          # Database access layer
      user_repository.py
      deck_repository.py
      flashcard_repository.py
      progress_repository.py
      refresh_token_repository.py
    services/              # Business logic
      auth_service.py      # User auth, registration, token refresh
      deck_service.py      # Deck CRUD, official/public decks, copying
      flashcard_service.py # Card CRUD, bulk operations
      learning_service.py  # Learning sessions, review logic
      sm2_service.py       # Pure SM-2 algorithm implementation
      tts_service.py       # OpenAI TTS integration
    api/
      v1/
        routers/           # API endpoints
          auth.py          # /auth/register, /auth/login, /auth/refresh, /auth/me
          decks.py         # /decks CRUD + official/public endpoints
          cards.py         # /cards CRUD + bulk operations
          learning.py      # /learning sessions, reviews, stats
          tts.py           # /tts TTS generation
    alembic/               # Database migrations
      versions/            # Migration files
      env.py
    alembic.ini
  run.py                   # Server entry point script
  requirements.txt         # Python dependencies
  uploads/                 # User-uploaded media files
    images/
    audio/
```

## Setup

### Prerequisites

- Python 3.11+ (tested with 3.13)
- PostgreSQL 14+ with async support
- pip (or poetry)

### Installation

1. **Clone and navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up PostgreSQL:**
   ```bash
   # Create database
   createdb memocards

   # Or using psql:
   psql -U postgres
   CREATE DATABASE memocards;
   ```

5. **Configure environment:**
   Create a `.env` file in the backend directory:
   ```bash
   # Database
   DATABASE_URL="postgresql+asyncpg://memocards:memocards@localhost:5432/memocards"

   # JWT (change in production!)
   JWT_SECRET="your-secret-key-change-in-production"

   # Optional: OpenAI TTS
   OPENAI_API_KEY="your-openai-api-key"

   # CORS
   CORS_ORIGINS='["http://localhost:3000"]'
   ```

6. **Run migrations:**
   ```bash
   cd app
   alembic upgrade head
   ```

7. **Start the server:**
   ```bash
   # From backend directory
   python run.py
   ```

   Or directly with uvicorn:
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

   The API will be available at:
   - API: `http://localhost:8000`
   - Interactive docs: `http://localhost:8000/docs`
   - Alternative docs: `http://localhost:8000/redoc`

## Environment Variables

Key environment variables (configured in `.env`):

### Required
- `DATABASE_URL`: PostgreSQL async connection string (format: `postgresql+asyncpg://user:pass@host:port/dbname`)
- `JWT_SECRET`: Secret key for JWT tokens (required in production)

### Optional
- `OPENAI_API_KEY`: OpenAI API key for TTS features
- `CORS_ORIGINS`: Allowed CORS origins (JSON array or comma-separated, default: `["http://localhost:3000"]`)
- `JWT_EXPIRATION_HOURS`: JWT token expiration time (default: 168 = 7 days)
- `REFRESH_TOKEN_DAYS`: Refresh token expiration time (default: 30 days)
- `ENVIRONMENT`: Environment name (default: `development`)
- `DEBUG`: Enable debug mode (default: `false`)

### Learning Configuration
- `LEARNING_FALLBACK_TARGET_REPETITION`: Target repetition for fallback cards (default: 3)
- `LEARNING_FALLBACK_TARGET_EASE_FACTOR`: Target ease factor for fallback (default: 2.0)
- `LEARNING_FALLBACK_LIMIT`: Max fallback cards to return (default: 50)
- `LEARNING_MAX_INTERVAL_DAYS`: Max scheduling interval to prevent runaway (default: 30)

## Database Migrations

### Create a new migration:
```bash
cd app
alembic revision --autogenerate -m "description"
```

### Apply migrations:
```bash
alembic upgrade head
```

### Rollback:
```bash
alembic downgrade -1
```

## API Endpoints

Full interactive documentation available at `/docs` when server is running.

### Authentication (`/api/v1/auth`)
- `POST /register` - Register new user
- `POST /login` - Login with email and password
- `POST /refresh` - Refresh access token using refresh token
- `GET /me` - Get current user profile
- `PATCH /me` - Update user profile

### Decks (`/api/v1/decks`)
- `GET /` - Get user's decks (with pagination)
- `POST /` - Create new deck
- `GET /{deck_id}` - Get deck by ID
- `PUT /{deck_id}` - Update deck
- `DELETE /{deck_id}` - Delete deck
- `GET /official` - Get official decks (admin-created)
- `POST /official` - Create official deck (admin only)
- `GET /public` - Get public decks
- `POST /{deck_id}/copy` - Copy deck to user's collection

### Flashcards (`/api/v1/cards`)
- `GET /deck/{deck_id}` - Get all cards in deck
- `POST /deck/{deck_id}` - Create card in deck
- `POST /deck/{deck_id}/bulk` - Create multiple cards at once
- `GET /{card_id}` - Get card by ID
- `PUT /{card_id}` - Update card
- `DELETE /{card_id}` - Delete card

### Learning (`/api/v1/learning`)
- `GET /session/{deck_id}` - Get learning session with due cards
- `POST /review` - Submit card review (grades 0-5)
- `GET /due-count` - Get count of due cards per deck
- `GET /stats/{deck_id}` - Get deck statistics

### TTS (`/api/v1/tts`)
- `POST /generate` - Generate TTS audio for text
- `POST /card` - Generate TTS audio for card content

### Health & Info
- `GET /` - API info and version
- `GET /health` - Health check endpoint

## Development

### Code Style
- Follow PEP 8
- Use type hints
- Format with Black: `black app/`
- Lint with flake8: `flake8 app/`

### Testing
```bash
# Run all tests
pytest

# Run specific test file
pytest ../tests/test_auth.py

```
Tests are located in the `/tests` directory at the project root and cover:
- Authentication (registration, login, refresh tokens)
- Deck creation, retrieval, and access control
- Learning sessions and SM-2 algorithm
- User management

Note: Tests should be run from the `backend` directory. To add coverage reporting, install `pytest-cov`: `pip install pytest-cov`, then use `pytest --cov=app --cov-report=html`

### Database Schema

The application uses PostgreSQL with the following main tables:

#### Users
- User authentication with email/password
- Role-based access (user, admin)
- Plan types: free, premium, pro
- Configurable feature flags and limits (JSONB)
- Language preference

#### RefreshTokens
- Secure refresh token storage with hashing
- Token rotation for enhanced security
- Expiration and revocation support

#### Decks
- User-owned, official (admin), or public decks
- Deck types: language, definition, Q&A, concept, quiz, custom
- Optional language pairs (source/target)
- Denormalized card count for performance

#### Flashcards
- Front/back content (up to 5000 chars each)
- Optional media: images and audio files
- JSONB metadata for extensibility
- Position for ordering within deck

#### UserCardProgress
- SM-2 algorithm fields: repetition_count, ease_factor, interval
- Scheduling: next_review_at, last_review_at
- Statistics: total_reviews, correct_reviews
- Unique constraint per user-card pair

#### LearningSession
- Session tracking for analytics
- Cards reviewed/correct counts
- Duration and completion timestamps

## SM-2 Algorithm

The SM-2 (SuperMemo 2) spaced repetition algorithm is implemented in [app/services/sm2_service.py](app/services/sm2_service.py) as a pure, isolated service with no database dependencies.

### How it works:
1. User reviews a card and provides a grade (0-5):
   - 0-2: Incorrect responses (resets learning)
   - 3-5: Correct responses (increases interval)

2. Algorithm calculates:
   - New ease factor (quality of recall)
   - Next interval (days until next review)
   - Updated repetition count

3. Cards are automatically scheduled based on:
   - Current ease factor (starts at 2.5)
   - Number of successful repetitions
   - Grade quality

The service is designed to be framework-agnostic and can be tested independently.

## Features

### Implemented
- ✅ User authentication with JWT and refresh tokens
- ✅ Token rotation for enhanced security
- ✅ Deck management (create, read, update, delete)
- ✅ Official decks (admin-only) and public decks
- ✅ Deck copying/cloning
- ✅ Flashcard CRUD with bulk operations
- ✅ SM-2 spaced repetition algorithm
- ✅ Learning sessions with due card scheduling
- ✅ Statistics and progress tracking
- ✅ OpenAI TTS integration for audio generation
- ✅ Media file support (images, audio)
- ✅ User roles (user, admin)
- ✅ Plan-based feature flags and limits
- ✅ CORS configuration
- ✅ Comprehensive test coverage

### Future Enhancements
- [ ] Active rate limiting implementation
- [ ] Premium subscription payment integration
- [ ] Advanced analytics dashboard
- [ ] Deck sharing and collaboration features
- [ ] Social features (comments, ratings)
- [ ] Caching layer (Redis)
- [ ] Background job processing (Celery)
- [ ] WebSocket support for real-time updates
- [ ] Import/export (Anki, CSV)

## Security Considerations

- JWT tokens expire after 7 days by default (configurable)
- Refresh tokens are hashed before storage
- Passwords are hashed using bcrypt
- CORS is configurable per environment
- Rate limiting interface ready (implementation pending)
- SQL injection protected via SQLAlchemy ORM
- Input validation via Pydantic schemas

**Important**: Always change `JWT_SECRET` in production and never commit it to version control.

## Troubleshooting

### Database Connection Issues
- Verify PostgreSQL is running: `pg_isready`
- Check DATABASE_URL format: `postgresql+asyncpg://` (note the `asyncpg` driver)
- Ensure database exists: `psql -l | grep memocards`
- Check user permissions

### Migration Errors
- Check current migration state: `alembic current`
- View migration history: `alembic history`
- If stuck, try: `alembic stamp head` (only for development)
- Ensure model changes match migration files
- Run migrations from `backend/app/` directory

### Import Errors
- Verify virtual environment is activated
- Check Python version: `python --version` (must be 3.11+)
- Reinstall dependencies: `pip install -r requirements.txt`
- Ensure running from correct directory (backend root)

### Server Won't Start
- Check if port 8000 is already in use: `lsof -i :8000`
- Verify all environment variables are set
- Check logs for specific error messages
- Ensure database migrations are applied

## Contributing

1. Follow PEP 8 style guide
2. Write tests for new features
3. Update this README if adding new features or changing setup
4. Use type hints for all functions
5. Document complex business logic

## License

[Your License Here]

