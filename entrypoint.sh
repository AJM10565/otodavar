#!/usr/bin/env bash
# Cloud Run container entrypoint: apply migrations, optionally seed demo data,
# then start gunicorn. Runs on every cold start; migrations are idempotent.
set -euo pipefail

python manage.py migrate --noinput

# Seed demo data only when explicitly enabled (safe/idempotent).
if [ "${OTODAVAR_SEED_DEMO:-0}" = "1" ]; then
  python manage.py seed_demo || true
fi

exec gunicorn otodavar.wsgi:application \
  --bind "0.0.0.0:${PORT:-8080}" \
  --workers "${WEB_CONCURRENCY:-2}" \
  --threads "${GUNICORN_THREADS:-4}" \
  --timeout 60
