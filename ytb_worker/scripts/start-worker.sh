#!/usr/bin/env bash
set -euo pipefail
celery -A app.core.celery_app.celery_app worker -l info -Q writing,audio,scene,render,publish,analytics,optimizer,planner,experiment
