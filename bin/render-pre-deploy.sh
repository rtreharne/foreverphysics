#!/usr/bin/env bash
set -euo pipefail

if [[ -z "${DATABASE_URL:-}" ]]; then
  echo "DATABASE_URL is required for the production pre-deploy step." >&2
  exit 1
fi

python manage.py check --deploy --fail-level ERROR
python manage.py migrate --noinput
