from celery import Celery
from celery.schedules import crontab

from app.core.config import settings

celery_app = Celery(
    "ytb_worker",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=["app.workers.tasks"],
)

celery_app.conf.update(
    task_default_retry_delay=60,
    task_acks_late=True,
    task_routes={
        "app.workers.tasks.planner_worker": {"queue": "planner"},
        "app.workers.tasks.script_worker": {"queue": "writing"},
        "app.workers.tasks.tts_worker": {"queue": "audio"},
        "app.workers.tasks.scene_worker": {"queue": "scene"},
        "app.workers.tasks.render_worker": {"queue": "render"},
        "app.workers.tasks.publish_worker": {"queue": "publish"},
        "app.workers.tasks.analytics_worker": {"queue": "analytics"},
        "app.workers.tasks.optimizer_worker": {"queue": "optimizer"},
        "app.workers.tasks.experiment_worker": {"queue": "experiment"},
    },
    beat_schedule={
        "plan-weekly": {"task": "app.workers.tasks.planner_worker", "schedule": crontab(hour=3, minute=0, day_of_week="mon")},
        "analytics-daily": {"task": "app.workers.tasks.analytics_worker", "schedule": crontab(hour=4, minute=30)},
        "optimizer-daily": {"task": "app.workers.tasks.optimizer_worker", "schedule": crontab(hour=5, minute=0)},
    },
    timezone="UTC",
)
