# Memocards

A flashcard learning application with spaced repetition, built with **FastAPI** backend and **Next.js 15** frontend.

## 🚀 Quick Start

### Frontend (Next.js)
```bash
cd frontend
yarn install
yarn dev
```
Open [http://localhost:3000](http://localhost:3000)

See [frontend/README.md](frontend/README.md) for details.

### Backend (FastAPI)
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python run.py
```
API: [http://localhost:8000](http://localhost:8000)
Docs: [http://localhost:8000/docs](http://localhost:8000/docs)

See [backend/README.backend.md](backend/README.backend.md) for details.

## 📚 Documentation

- **[AGENTS.md](AGENTS.md)**: Guide for AI agents working on this repo.
- **[CSV_GUIDE.md](CSV_GUIDE.md)**: Guide for importing/exporting decks via CSV.
- **[CLAUDE.md](CLAUDE.md)**: Original helper file for Claude.

## ✨ Features

- **Spaced Repetition**: Uses SM-2 algorithm to optimize learning.
- **Deck Management**: Create, edit, publish, and copy decks.
- **Flashcards**: Support for text, images, and audio.
- **Learning Modes**: Sessions tailored to your progress.
- **Internationalization**: English and Polish support.
- **TTS**: Text-to-Speech integration (OpenAI).
- **Import/Export**: [CSV support](CSV_GUIDE.md) for bulk management.
- **Secure**: JWT authentication, refresh tokens, row-level security.

## 🏗 Structure

- `frontend/`: Next.js 15 App Router application.
- `backend/`: FastAPI application with SQLAlchemy and Alembic.
- `tests/`: Backend tests (run with pytest).

## Recent Changes
- Added refresh token support (server-side hashed tokens).
- Security hardening (JWT_SECRET enforcement).
- Consolidated code under `app/`.
- **Added CSV import/export functionality** (see [CSV_GUIDE.md](CSV_GUIDE.md)).

## 📊 Logging

Professional structured logging is implemented for both stacks.

### Backend
- Uses **structlog**.
- **Development**: Pretty-printed colored console logs.
- **Production** (`ENVIRONMENT=production`): JSON structured logs for observability.
- Request middleware automatically logs request duration and status.
- Configurable via `LOG_LEVEL` (default: INFO).

### Frontend
- Uses **pino**.
- **Server-side**: Pretty-printed logs in development, JSON in production.
- **Client-side**: Structured object logging for easier browser console inspection.
- Import `logger` from `@/lib/logger` to use.
