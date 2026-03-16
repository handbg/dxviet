from datetime import datetime
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.entities import PublishJob, QuotaLog


def log_quota(db: Session, endpoint: str, units: int) -> None:
    used = sum(x[0] for x in db.query(QuotaLog.units).all())
    if used + units > settings.youtube_daily_quota:
        raise RuntimeError("YouTube quota exhausted")
    db.add(QuotaLog(endpoint=endpoint, units=units, total_used=used + units))
    db.commit()


def publish_video(db: Session, plan_item_id: int, title: str, video_path: str) -> PublishJob:
    log_quota(db, "videos.insert", 1600)
    job = PublishJob(
        plan_item_id=plan_item_id,
        youtube_video_id=f"mock_{int(datetime.utcnow().timestamp())}",
        privacy=settings.youtube_default_privacy,
        status="uploaded" if video_path else "failed",
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job
