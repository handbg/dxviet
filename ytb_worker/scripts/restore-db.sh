#!/usr/bin/env bash
set -euo pipefail
if [[ $# -lt 1 ]]; then
  echo "Usage: $0 <backup.sql>"
  exit 1
fi
psql -h postgres -U "${POSTGRES_USER:-ytb}" "${POSTGRES_DB:-ytb_worker}" < "$1"
echo "restore complete"
