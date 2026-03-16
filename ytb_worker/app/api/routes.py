from fastapi import APIRouter, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi import Request
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.core.security import check_basic_auth
from app.db.session import get_db
from app.models.entities import Incident, OptimizerSnapshot, PlanItem, TopicScore
from app.workers.tasks import planner_worker

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}


@router.get("/ready")
def ready(db: Session = Depends(get_db)) -> dict:
    db.execute(text("SELECT 1"))
    return {"status": "ready"}


@router.post("/plan/run")
def run_planner(user: str = Depends(check_basic_auth)) -> dict:
    planner_worker.delay()
    return {"queued": True, "user": user}


@router.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request, _: str = Depends(check_basic_auth), db: Session = Depends(get_db)):
    plans = db.query(PlanItem).order_by(PlanItem.planned_date.desc()).limit(10).all()
    topics = db.query(TopicScore).order_by(TopicScore.score.desc()).limit(10).all()
    best = db.query(OptimizerSnapshot).order_by(OptimizerSnapshot.created_at.desc()).first()
    incidents = db.query(Incident).order_by(Incident.created_at.desc()).limit(10).all()
    return templates.TemplateResponse(
        "dashboard.html",
        {
            "request": request,
            "plans": plans,
            "topics": topics,
            "best": best,
            "incidents": incidents,
        },
    )
