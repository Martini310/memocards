# Running Memocards with Docker

The app runs in Docker with **frontend** and **backend** only. The database is **external**: set `DATABASE_URL` to your PostgreSQL server.

## Quick start

1. **Create env file** (from project root):
   ```bash
   cp .env.docker.example .env
   ```
   Edit `.env` and set at least:
   - `DATABASE_URL` – PostgreSQL URL (e.g. `postgresql+asyncpg://user:pass@db-host:5432/memocards`)
   - `JWT_SECRET` – secret key for JWTs (use a long random string in production)

2. **Build and run**:
   ```bash
   docker compose up -d
   ```

3. Open **http://localhost:3000**. API is at **http://localhost:8000**.

## Environment variables

| Variable | Description | Required |
|----------|-------------|----------|
| `DATABASE_URL` | PostgreSQL URL (async: `postgresql+asyncpg://...`) | Yes |
| `JWT_SECRET` | JWT signing secret | Yes (production) |
| `CORS_ORIGINS` | Allowed origins (comma-separated), e.g. `http://localhost:3000` | No (default: `http://localhost:3000`) |
| `NEXT_PUBLIC_BACKEND_URL` | Backend URL used by the browser (build-time for frontend) | No (default: `http://localhost:8000`) |

When you deploy behind a domain, set:

- `CORS_ORIGINS` to your frontend origin (e.g. `https://app.example.com`).
- `NEXT_PUBLIC_BACKEND_URL` to your backend URL (e.g. `https://api.example.com`) and **rebuild** the frontend image.

## Commands

```bash
# Build and start
docker compose up -d

# Rebuild after code changes
docker compose up -d --build

# View logs
docker compose logs -f

# Stop
docker compose down
```

## What runs

- **backend** – FastAPI on port 8000. On start it runs `alembic upgrade head` then starts the server. Uploads are stored in a named volume `backend_uploads`.
- **frontend** – Next.js (standalone) on port 3000. Built with `NEXT_PUBLIC_BACKEND_URL` so the browser can call the API.

Database is not included; use your own PostgreSQL and set `DATABASE_URL` in `.env`.

## Troubleshooting

### Backend container exits with code 1

If the backend container fails to start, check the logs:

```bash
docker compose logs backend
```

Common issues:

1. **Database not reachable**: Ensure `DATABASE_URL` points to a reachable PostgreSQL server. From the container, test connectivity:
   ```bash
   docker compose exec backend ping <db-host>
   ```

2. **Wrong DATABASE_URL format**: Must be `postgresql+asyncpg://user:password@host:port/database`. Note the `+asyncpg` driver.

3. **Database doesn't exist**: Create the database first:
   ```sql
   CREATE DATABASE memocards;
   ```

4. **Migration failures**: If migrations fail, check:
   - Database user has CREATE/ALTER permissions
   - Database exists and is accessible
   - Network connectivity from container to database server

5. **Missing environment variables**: Ensure `.env` file exists and contains at least `DATABASE_URL` and `JWT_SECRET`.

### Viewing logs

```bash
# All services
docker compose logs -f

# Backend only
docker compose logs -f backend

# Last 100 lines
docker compose logs --tail=100 backend
```
