# ytb_worker - AI YouTube Video Automation Platform

## Architecture (text diagram)
1. **FastAPI API** exposes `/health`, `/ready`, `/metrics`, and protected `/dashboard` + manual planner trigger.
2. API writes/reads PostgreSQL via SQLAlchemy and enqueues Celery tasks via Redis.
3. **Celery Workers** execute pipeline queues:
   - `planner` -> `writing` -> (`audio` + `scene`) -> `render` -> `publish` -> (`analytics`, `optimizer`, `experiment`).
4. **Celery Beat** schedules planner, analytics, optimizer periodic jobs.
5. **Flower** provides task observability.
6. **Nginx** reverse-proxies external traffic to API.
7. Storage volume stores generated manifests, images, narration, and rendered videos.
8. Telegram alerts fire on failures.

## Worker pipeline
- `planner_worker`
- `script_worker`
- `tts_worker`
- `scene_worker`
- `render_worker`
- `publish_worker`
- `analytics_worker`
- `optimizer_worker`
- `experiment_worker`

## Run
```bash
cp ../.env.example ../.env
docker compose build
docker compose up
```

## Alembic
```bash
alembic revision --autogenerate -m "msg"
alembic upgrade head
```

## Notes
- External API credentials are optional for local dry-run; placeholder outputs are generated when keys are absent.
- YouTube quota guard is enforced in `publish_video`.
