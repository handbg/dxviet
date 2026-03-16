import logging
from celery import shared_task

from app.db.session import SessionLocal
from app.models.entities import Incident, PlanItem, Script, Asset
from app.services.alerts import send_telegram_alert
from app.services.analytics import collect_daily_metrics
from app.services.experiment import generate_variants
from app.services.optimizer import compute_snapshot
from app.services.planner import generate_two_week_plan
from app.services.render import render_video
from app.services.scene_generator import generate_scene_manifest
from app.services.script_generator import generate_script
from app.services.tts import synthesize_narration
from app.services.youtube import publish_video

logger = logging.getLogger(__name__)


def _record_incident(db, service: str, message: str) -> None:
    db.add(Incident(service=service, message=message, severity="error"))
    db.commit()


@shared_task(bind=True, max_retries=3, default_retry_delay=60, name="app.workers.tasks.planner_worker")
def planner_worker(self):
    db = SessionLocal()
    try:
        items = generate_two_week_plan(db)
        logger.info("planned items", extra={"task_id": self.request.id, "service": "planner", "count": len(items)})
        for item in items:
            script_worker.delay(item.id)
        return len(items)
    except Exception as exc:
        _record_incident(db, "planner", str(exc))
        send_telegram_alert(f"planner failed: {exc}")
        raise self.retry(exc=exc)
    finally:
        db.close()


@shared_task(bind=True, max_retries=3, default_retry_delay=60, name="app.workers.tasks.script_worker")
def script_worker(self, plan_item_id: int):
    db = SessionLocal()
    try:
        item = db.query(PlanItem).filter(PlanItem.id == plan_item_id).first()
        if not item:
            raise ValueError("plan item not found")
        content = generate_script(item.title)
        script = Script(plan_item_id=plan_item_id, content=content, word_count=len(content.split()))
        db.add(script)
        db.commit()
        tts_worker.delay(plan_item_id)
        scene_worker.delay(plan_item_id)
        return script.id
    except Exception as exc:
        _record_incident(db, "script", str(exc))
        send_telegram_alert(f"script task failed: {exc}")
        raise self.retry(exc=exc)
    finally:
        db.close()


@shared_task(bind=True, max_retries=3, default_retry_delay=60, name="app.workers.tasks.tts_worker")
def tts_worker(self, plan_item_id: int):
    db = SessionLocal()
    try:
        script = db.query(Script).filter(Script.plan_item_id == plan_item_id).order_by(Script.id.desc()).first()
        if not script:
            raise ValueError("script missing")
        path = synthesize_narration(plan_item_id, script.content)
        db.add(Asset(plan_item_id=plan_item_id, kind="audio", path=path, metadata_json={}))
        db.commit()
        return path
    except Exception as exc:
        _record_incident(db, "tts", str(exc))
        send_telegram_alert(f"tts failed: {exc}")
        raise self.retry(exc=exc)
    finally:
        db.close()


@shared_task(bind=True, max_retries=3, default_retry_delay=60, name="app.workers.tasks.scene_worker")
def scene_worker(self, plan_item_id: int):
    db = SessionLocal()
    try:
        item = db.query(PlanItem).filter(PlanItem.id == plan_item_id).first()
        if not item:
            raise ValueError("plan item missing")
        manifest = generate_scene_manifest(plan_item_id, item.title)
        db.add(Asset(plan_item_id=plan_item_id, kind="scene_manifest", path=manifest, metadata_json={}))
        db.commit()
        render_worker.delay(plan_item_id)
        return manifest
    except Exception as exc:
        _record_incident(db, "scene", str(exc))
        send_telegram_alert(f"scene failed: {exc}")
        raise self.retry(exc=exc)
    finally:
        db.close()


@shared_task(bind=True, max_retries=3, default_retry_delay=120, name="app.workers.tasks.render_worker")
def render_worker(self, plan_item_id: int):
    db = SessionLocal()
    try:
        audio = db.query(Asset).filter(Asset.plan_item_id == plan_item_id, Asset.kind == "audio").first()
        manifest = db.query(Asset).filter(Asset.plan_item_id == plan_item_id, Asset.kind == "scene_manifest").first()
        if not audio or not manifest:
            raise ValueError("required assets missing")
        output = render_video(plan_item_id, manifest.path, audio.path)
        db.add(Asset(plan_item_id=plan_item_id, kind="video", path=output, metadata_json={"resolution": "1080p"}))
        db.commit()
        publish_worker.delay(plan_item_id)
        return output
    except Exception as exc:
        _record_incident(db, "render", str(exc))
        send_telegram_alert(f"render failed: {exc}")
        raise self.retry(exc=exc)
    finally:
        db.close()


@shared_task(bind=True, max_retries=3, default_retry_delay=180, name="app.workers.tasks.publish_worker")
def publish_worker(self, plan_item_id: int):
    db = SessionLocal()
    try:
        item = db.query(PlanItem).filter(PlanItem.id == plan_item_id).first()
        video = db.query(Asset).filter(Asset.plan_item_id == plan_item_id, Asset.kind == "video").first()
        if not item or not video:
            raise ValueError("publish prerequisites missing")
        job = publish_video(db, plan_item_id, item.title, video.path)
        experiment_worker.delay(plan_item_id)
        return job.id
    except Exception as exc:
        _record_incident(db, "publish", str(exc))
        send_telegram_alert(f"publish failed: {exc}")
        raise self.retry(exc=exc)
    finally:
        db.close()


@shared_task(bind=True, max_retries=2, default_retry_delay=120, name="app.workers.tasks.analytics_worker")
def analytics_worker(self):
    db = SessionLocal()
    try:
        return collect_daily_metrics(db)
    except Exception as exc:
        _record_incident(db, "analytics", str(exc))
        raise self.retry(exc=exc)
    finally:
        db.close()


@shared_task(bind=True, max_retries=2, default_retry_delay=120, name="app.workers.tasks.optimizer_worker")
def optimizer_worker(self):
    db = SessionLocal()
    try:
        snap = compute_snapshot(db)
        return snap.id
    except Exception as exc:
        _record_incident(db, "optimizer", str(exc))
        raise self.retry(exc=exc)
    finally:
        db.close()


@shared_task(bind=True, max_retries=2, default_retry_delay=120, name="app.workers.tasks.experiment_worker")
def experiment_worker(self, plan_item_id: int):
    db = SessionLocal()
    try:
        exp = generate_variants(db, plan_item_id)
        return exp.id
    except Exception as exc:
        _record_incident(db, "experiment", str(exc))
        raise self.retry(exc=exc)
    finally:
        db.close()
