#!/bin/sh
set -e

# So uvicorn and alembic can find the app package (required when CWD is /app)
export PYTHONPATH=/app:${PYTHONPATH:-}

# Run migrations when DATABASE_URL is set
if [ -n "$DATABASE_URL" ]; then
  echo "Running database migrations..."
  cd /app/app
  if ! alembic upgrade head; then
    echo "ERROR: Database migrations failed. Check DATABASE_URL and connectivity."
    exit 1
  fi
  cd /app
fi

exec "$@"
