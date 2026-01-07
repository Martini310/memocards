# Memocards Backend

This repository contains the backend for Memocards (FastAPI + async SQLAlchemy + Alembic + JWT).

## Recent changes
- Added refresh token support (server-side hashed tokens with rotation and revocation).
- Security hardening: enforced `JWT_SECRET` in non-dev environments, tightened CORS defaults.
- Consolidated code under `app/` and removed legacy duplicate modules.
- Added unit tests for auth services and token flows.
