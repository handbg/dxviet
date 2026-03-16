from datetime import date, timedelta
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.entities import PlanItem

TOPICS = {
    "climate": [
        "How Early Humans Survived the Ice Age",
        "How Early Humans Survived Extreme Droughts",
        "How Early Humans Survived Sudden Climate Shifts",
    ],
    "predator": [
        "How Early Humans Survived Giant Predators",
        "How Early Humans Survived Saber-Toothed Cats",
        "How Early Humans Survived Night Hunters",
    ],
    "adaptation": [
        "How Early Humans Survived With Fire",
        "How Early Humans Survived Through Cooperation",
        "How Early Humans Survived Long Migrations",
    ],
}


def generate_two_week_plan(db: Session) -> list[PlanItem]:
    start = date.today()
    end = start + timedelta(days=settings.min_topic_cooldown_days)
    recent = {x[0] for x in db.query(PlanItem.title).filter(PlanItem.planned_date.between(start - timedelta(days=30), end)).all()}

    total = settings.videos_per_week * settings.planning_weeks
    created: list[PlanItem] = []
    day_offset = 0
    for category in ["climate", "predator", "adaptation"] * 3:
        if len(created) >= total:
            break
        for topic in TOPICS[category]:
            if topic in recent:
                continue
            item = PlanItem(title=topic, category=category, planned_date=start + timedelta(days=day_offset))
            db.add(item)
            created.append(item)
            recent.add(topic)
            day_offset += 2
            break
    db.commit()
    return created
