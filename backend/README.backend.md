# Memocards Backend

FastAPI backend for the Memocards flashcard learning application with spaced repetition.

## Architecture

- **FastAPI**: Modern async web framework
- **PostgreSQL**: Primary database with async SQLAlchemy
- **Alembic**: Database migrations
- **JWT**: Authentication
- **SM-2 Algorithm**: Spaced repetition implementation

## Project Structure

```
backend/
  app/
    main.py                 # FastAPI application entry point
    core/
      config.py            # Settings and configuration
      security.py          # Password hashing, JWT
      dependencies.py      # FastAPI dependencies
    db/
      base.py              # SQLAlchemy base and mixins
      session.py           # Database session management
    models/                # SQLAlchemy ORM models
      user.py
      deck.py
      flashcard.py
      progress.py
    schemas/               # Pydantic request/response models
      auth.py
      deck.py
      flashcard.py
      learning.py
    repositories/          # Database access layer
      user_repository.py
      deck_repository.py
      flashcard_repository.py
      progress_repository.py
    services/              # Business logic
      auth_service.py
      deck_service.py
      flashcard_service.py
      learning_service.py
      sm2_service.py       # Isolated SM-2 algorithm
      tts_service.py
    api/
      v1/
        routers/           # API endpoints
          auth.py
          decks.py
          cards.py
          learning.py
          tts.py
    alembic/               # Database migrations
      versions/
      env.py
      script.py.mako
    alembic.ini
```

## Setup

### Prerequisites

- Python 3.11+
- PostgreSQL 14+
- pip or poetry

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
   ```bash
   cp .env.example .env
   # Edit .env with your database credentials and API keys
   ```

6. **Run migrations:**
   ```bash
   cd app
   alembic upgrade head
   ```

7. **Start the server:**
   ```bash
   # From backend directory
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

   Or using the server.py entry point (if configured):
   ```bash
   python -m uvicorn app.main:app --reload
   ```

## Environment Variables

See `.env.example` for all required variables:

- `DATABASE_URL`: PostgreSQL connection string
- `JWT_SECRET`: Secret key for JWT tokens
- `EMERGENT_LLM_KEY`: OpenAI API key for TTS (optional)
- `CORS_ORIGINS`: Allowed CORS origins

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

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login
- `GET /api/v1/auth/me` - Get current user
- `PATCH /api/v1/auth/me` - Update user

### Decks
- `GET /api/v1/decks` - Get user's decks
- `POST /api/v1/decks` - Create deck
- `GET /api/v1/decks/{deck_id}` - Get deck
- `PUT /api/v1/decks/{deck_id}` - Update deck
- `DELETE /api/v1/decks/{deck_id}` - Delete deck
- `GET /api/v1/decks/official` - Get official decks
- `GET /api/v1/decks/public` - Get public decks
- `POST /api/v1/decks/{deck_id}/copy` - Copy deck

### Flashcards
- `GET /api/v1/cards/deck/{deck_id}` - Get deck cards
- `POST /api/v1/cards/deck/{deck_id}` - Create card
- `POST /api/v1/cards/deck/{deck_id}/bulk` - Create multiple cards
- `GET /api/v1/cards/{card_id}` - Get card
- `PUT /api/v1/cards/{card_id}` - Update card
- `DELETE /api/v1/cards/{card_id}` - Delete card

### Learning
- `GET /api/v1/learning/session/{deck_id}` - Get learning session
- `POST /api/v1/learning/review` - Submit card review
- `GET /api/v1/learning/due-count` - Get due cards count
- `GET /api/v1/learning/stats/{deck_id}` - Get deck stats

### TTS
- `POST /api/v1/tts/generate` - Generate TTS audio
- `POST /api/v1/tts/card` - Generate TTS for card

## Development

### Code Style
- Follow PEP 8
- Use type hints
- Format with Black: `black app/`
- Lint with flake8: `flake8 app/`

### Testing
```bash
pytest
```

### Database Schema

#### Users
- Authentication and user management
- Plan types (free, premium, pro)
- Feature flags and limits

#### Decks
- User-owned or official decks
- Language pairs (optional)
- Public/private visibility

#### Flashcards
- Front/back content
- Optional media (images, audio)
- JSONB metadata for extensibility

#### UserCardProgress
- SM-2 spaced repetition data
- Review scheduling
- Statistics

## SM-2 Algorithm

The SM-2 spaced repetition algorithm is implemented in `app/services/sm2_service.py` as a pure, isolated service with no database dependencies. It takes current progress state and a grade (0-5) and returns updated values.

## Future Enhancements

- [ ] Premium subscription logic
- [ ] Public deck marketplace
- [ ] Advanced analytics
- [ ] Deck sharing and collaboration
- [ ] Mobile app API optimizations
- [ ] Rate limiting
- [ ] Caching layer (Redis)
- [ ] Background job processing

## Troubleshooting

### Database Connection Issues
- Verify PostgreSQL is running
- Check DATABASE_URL format
- Ensure database exists

### Migration Errors
- Check Alembic version compatibility
- Verify model changes match migration
- Use `alembic current` to check state

### Import Errors
- Ensure you're running from correct directory
- Check Python path includes app directory
- Verify all dependencies installed

## License

[Your License Here]

