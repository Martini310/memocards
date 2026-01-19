# AGENTS.md - Context & Instructions for AI Agents

This file contains critical context, conventions, and workflows for AI agents working on the Memocards repository.

## 1. Project Overview

**Memocards** is a flashcard learning application using the SM-2 spaced repetition algorithm.
- **Frontend**: Next.js 15 (App Router), TypeScript, Tailwind CSS, shadcn/ui.
- **Backend**: FastAPI, PostgreSQL (SQLAlchemy + Alembic), Pydantic.
- **Core Feature**: Spaced repetition learning sessions, deck management, internationalization (PL/EN).

## 2. Technology Stack & Structure

### Frontend (`frontend/`)
- **Key Libs**: `next-intl` (i18n), `zod` (validation), `zustand` (state), `sonner` (toasts).
- **Structure**:
    - `app/[locale]/`: Routes (auth, dashboard).
    - `components/ui/`: Reusable shadcn components.
    - `lib/api.ts`: **Centralized API client**. All data fetching MUST go through here.
    - `messages/`: Translation JSONs (`en.json`, `pl.json`).

### Backend (`backend/`)
- **Key Libs**: `fastapi`, `sqlalchemy` (async), `alembic`, `pydantic`.
- **Structure**:
    - `app/api/v1/routers/`: Thin endpoints (validation only).
    - `app/services/`: **Business logic** (orchestration).
    - `app/repositories/`: **Database queries only** (no logic).
    - `app/models/`: SQLAlchemy models.
    - `app/schemas/`: Pydantic DTOs.

## 3. Workflows & Commands

### Backend
*Run all commands from `backend/` directory.*

- **Setup**: `python -m venv venv && source venv/bin/activate && pip install -r requirements.txt`
- **Run Dev**: `python run.py` (or `uvicorn app.main:app --reload`)
- **Run Tests**: `pytest`
- **Database Migrations**:
    1. `cd app`
    2. `alembic revision --autogenerate -m "desc"`
    3. `alembic upgrade head`
- **Formatting**: `black app/`

### Frontend
*Run all commands from `frontend/` directory.*

- **Setup**: `yarn install`
- **Run Dev**: `yarn dev`
- **Lint**: `yarn lint`

## 4. Coding Conventions

### General
- **Files**: Use `snake_case` for Python files, `kebab-case` for React components/filenames.
- **Paths**: ALWAYS use **Absolute Paths** when reading/writing files (e.g., `/Users/senpo/Projekty/memocards/...`).

### Frontend Rules
1. **API Calls**: Never fetch directly in components. Add a method to `ApiClient` in `lib/api.ts`.
2. **I18n**: All user-facing text must be translated. Use `useTranslations()`.
3. **Styles**: Use Tailwind utility classes. Avoid custom CSS files.
4. **Server Components**: Prefer Server Components where possible, but use Client Components (`"use client"`) for interactivity.

### Backend Rules
1. **Async**: All DB operations must be `async/await`.
2. **Architecture**: Router -> Service -> Repository.
   - Routers verify input.
   - Services contain logic.
   - Repositories execute SQL.
3. **SM-2**: The algorithm is pure and stateless (`sm2_service.py`). Do NOT add DB calls there.
4. **Auth**: Use `Depends(get_current_user)` for protected endpoints.

## 5. Common Tasks

### Adding a New Feature
1. **Backend**: generic flow -> `Schema` -> `Model` -> `Repository` -> `Service` -> `Router` -> `Main.py registration`.
2. **Migration**: Generate and check alembic migration script.
3. **Frontend**: Update `api.ts`, add translations, create components/pages.

### Debugging
- Backend logs show SQL queries if `DEBUG=True`.
- Frontend errors are caught by `sonner` toasts if using `lib/api.ts`.

## 6. Critical Files
- `backend/app/core/config.py`: Environment config.
- `backend/app/services/sm2_service.py`: Core algorithm.
- `frontend/lib/api.ts`: API Client.
- `frontend/middleware.ts`: Auth & Locale routing.
