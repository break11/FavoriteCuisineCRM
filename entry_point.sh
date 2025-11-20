#!/bin/sh
until pg_isready -h db -p 5432; do
  echo "Waiting for database..."
  sleep 1
done

alembic upgrade head

exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload