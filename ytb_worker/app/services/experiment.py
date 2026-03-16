from sqlalchemy.orm import Session

from app.models.entities import Experiment, PlanItem


def generate_variants(db: Session, plan_item_id: int) -> Experiment:
    item = db.query(PlanItem).filter(PlanItem.id == plan_item_id).first()
    if not item:
        raise ValueError("Plan item not found")

    titles = [
        item.title,
        item.title.replace("How", "Why"),
        item.title + " | Human Evolution Documentary",
    ]
    thumbnails = [
        f"{item.category}_thumb_1.png",
        f"{item.category}_thumb_2.png",
        f"{item.category}_thumb_3.png",
    ]
    exp = Experiment(
        plan_item_id=plan_item_id,
        title_variants=titles,
        thumbnail_variants=thumbnails,
        result_summary={"status": "running"},
    )
    db.add(exp)
    db.commit()
    db.refresh(exp)
    return exp
