from datetime import datetime, date
from sqlalchemy import Date, DateTime, Float, Integer, String, Text, JSON, Boolean, ForeignKey
from sqlalchemy.orm import mapped_column, Mapped

from app.db.base import Base


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Channel(Base, TimestampMixin):
    __tablename__ = "channels"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    youtube_channel_id: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)


class PlanItem(Base, TimestampMixin):
    __tablename__ = "plan_items"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    planned_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="planned")


class Script(Base, TimestampMixin):
    __tablename__ = "scripts"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    plan_item_id: Mapped[int] = mapped_column(ForeignKey("plan_items.id"), nullable=False)
    word_count: Mapped[int] = mapped_column(Integer, default=0)
    content: Mapped[str] = mapped_column(Text, nullable=False)


class Asset(Base, TimestampMixin):
    __tablename__ = "assets"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    plan_item_id: Mapped[int] = mapped_column(ForeignKey("plan_items.id"), nullable=False)
    kind: Mapped[str] = mapped_column(String(50), nullable=False)
    path: Mapped[str] = mapped_column(String(500), nullable=False)
    metadata_json: Mapped[dict] = mapped_column(JSON, default={})


class PublishJob(Base, TimestampMixin):
    __tablename__ = "publish_jobs"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    plan_item_id: Mapped[int] = mapped_column(ForeignKey("plan_items.id"), nullable=False)
    youtube_video_id: Mapped[str] = mapped_column(String(255), default="")
    privacy: Mapped[str] = mapped_column(String(30), default="private")
    status: Mapped[str] = mapped_column(String(30), default="pending")


class AnalyticsDaily(Base, TimestampMixin):
    __tablename__ = "analytics_daily"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    plan_item_id: Mapped[int] = mapped_column(ForeignKey("plan_items.id"), nullable=False)
    stat_date: Mapped[date] = mapped_column(Date, nullable=False)
    views: Mapped[int] = mapped_column(Integer, default=0)
    impressions: Mapped[int] = mapped_column(Integer, default=0)
    ctr: Mapped[float] = mapped_column(Float, default=0.0)
    avg_view_duration: Mapped[float] = mapped_column(Float, default=0.0)
    retention: Mapped[float] = mapped_column(Float, default=0.0)


class OptimizerSnapshot(Base, TimestampMixin):
    __tablename__ = "optimizer_snapshots"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    best_publish_hour: Mapped[int] = mapped_column(Integer, default=12)
    best_category: Mapped[str] = mapped_column(String(50), default="adaptation")
    best_title_style: Mapped[str] = mapped_column(String(100), default="How X Survived")
    payload: Mapped[dict] = mapped_column(JSON, default={})


class Experiment(Base, TimestampMixin):
    __tablename__ = "experiments"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    plan_item_id: Mapped[int] = mapped_column(ForeignKey("plan_items.id"), nullable=False)
    title_variants: Mapped[list] = mapped_column(JSON, default=[])
    thumbnail_variants: Mapped[list] = mapped_column(JSON, default=[])
    result_summary: Mapped[dict] = mapped_column(JSON, default={})


class TopicScore(Base, TimestampMixin):
    __tablename__ = "topic_scores"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    topic: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    score: Mapped[float] = mapped_column(Float, default=0.0)


class QuotaLog(Base, TimestampMixin):
    __tablename__ = "quota_logs"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    endpoint: Mapped[str] = mapped_column(String(100), nullable=False)
    units: Mapped[int] = mapped_column(Integer, nullable=False)
    total_used: Mapped[int] = mapped_column(Integer, nullable=False)


class Incident(Base, TimestampMixin):
    __tablename__ = "incidents"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    service: Mapped[str] = mapped_column(String(100), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    severity: Mapped[str] = mapped_column(String(20), default="error")
    resolved: Mapped[bool] = mapped_column(Boolean, default=False)
