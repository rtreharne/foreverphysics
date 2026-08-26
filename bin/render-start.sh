#!/usr/bin/env bash
set -euo pipefail

PORT="${PORT:-10000}"
MEDIA_ROOT="${MEDIA_ROOT:-/app/data/media}"
FILE_UPLOAD_TEMP_DIR="${FILE_UPLOAD_TEMP_DIR:-/tmp/foreverphysics-uploads}"
export MEDIA_ROOT
export FILE_UPLOAD_TEMP_DIR

mkdir -p "$MEDIA_ROOT"
mkdir -p "$FILE_UPLOAD_TEMP_DIR"

if [[ "${REQUIRE_DATABASE_URL:-false}" =~ ^(1|true|TRUE|yes|YES|on|ON)$ ]] && [[ -z "${DATABASE_URL:-}" ]]; then
  echo "DATABASE_URL is required but is not configured." >&2
  exit 1
fi

if [[ "${RUN_MIGRATIONS_ON_STARTUP:-true}" =~ ^(1|true|TRUE|yes|YES|on|ON)$ ]]; then
  python manage.py migrate --noinput
fi

python manage.py ensure_admin_user

if [[ "${RUN_COLLECTSTATIC_ON_STARTUP:-false}" =~ ^(1|true|TRUE|yes|YES|on|ON)$ ]]; then
  python manage.py collectstatic --noinput
fi

if [[ "${QUESTION_BANK_BUILDER_LOOP_ENABLED:-false}" =~ ^(1|true|TRUE|yes|YES|on|ON)$ ]]; then
  python manage.py run_question_bank_builder &
fi

exec gunicorn config.wsgi:application \
  --bind "0.0.0.0:${PORT}" \
  --workers "${WEB_CONCURRENCY:-2}" \
  --timeout "${GUNICORN_TIMEOUT:-120}"
