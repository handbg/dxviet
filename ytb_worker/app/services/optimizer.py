from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.entities import AnalyticsDaily, OptimizerSnapshot, PlanItem


def compute_snapshot(db: Session) -> OptimizerSnapshot:
    best_hour = 18
    best_category = "adaptation"

    category_row = (
        db.query(PlanItem.category, func.avg(AnalyticsDaily.ctr * 0.6 + AnalyticsDaily.retention * 0.4).label("score"))
        .join(AnalyticsDaily, PlanItem.id == AnalyticsDaily.plan_item_id)
        .group_by(PlanItem.category)
        .order_by(func.avg(AnalyticsDaily.ctr * 0.6 + AnalyticsDaily.retention * 0.4).desc())
        .first()
    )
    if category_row:
        best_category = category_row[0]

    snap = OptimizerSnapshot(
        best_publish_hour=best_hour,
        best_category=best_category,
        best_title_style="How X Survived",
        payload={"formula": "0.6 * CTR + 0.4 * retention"},
    )
    db.add(snap)
    db.commit()
    db.refresh(snap)
    return snap
