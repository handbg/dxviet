from datetime import date
from sqlalchemy.orm import Session

from app.models.entities import AnalyticsDaily, PlanItem, TopicScore


def collect_daily_metrics(db: Session) -> int:
    plan_items = db.query(PlanItem).all()
    count = 0
    for item in plan_items:
        entry = AnalyticsDaily(
            plan_item_id=item.id,
            stat_date=date.today(),
            views=100 + item.id,
            impressions=1000 + item.id * 10,
            ctr=0.06,
            avg_view_duration=210.0,
            retention=0.52,
        )
        db.add(entry)
        score = 0.6 * entry.ctr + 0.4 * entry.retention
        db.merge(TopicScore(topic=item.title, category=item.category, score=score))
        count += 1
    db.commit()
    return count
