#!/usr/bin/env bash
set -euo pipefail

until nc -z postgres 5432; do echo 'waiting for postgres'; sleep 1; done
until nc -z redis 6379; do echo 'waiting for redis'; sleep 1; done

alembic upgrade head
uvicorn app.main:app --host 0.0.0.0 --port 8000
