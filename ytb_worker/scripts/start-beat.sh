#!/usr/bin/env bash
set -euo pipefail
celery -A app.core.celery_app.celery_app beat -l info
