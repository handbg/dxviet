#!/usr/bin/env bash
set -euo pipefail
mkdir -p /app/storage/backups
stamp="$(date +%Y%m%d_%H%M%S)"
pg_dump -h postgres -U "${POSTGRES_USER:-ytb}" "${POSTGRES_DB:-ytb_worker}" > "/app/storage/backups/db_${stamp}.sql"
tar -czf "/app/storage/backups/storage_${stamp}.tar.gz" -C /app storage
echo "backup complete: $stamp"
