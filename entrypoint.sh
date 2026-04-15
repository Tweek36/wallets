#!/usr/bin/env sh
set -e

echo "Starting entrypoint.sh"
echo "DATABASE_URL: $DATABASE_URL"

echo "Running alembic upgrade"
alembic upgrade head

echo "Starting uvicorn"
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --log-level debug --reload
