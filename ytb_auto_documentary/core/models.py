from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Any


class CheckpointState(StrEnum):
    RESEARCH = "research_done"
    VIRAL = "viral_score_done"
    FACTS = "facts_done"
    SCRIPT = "script_done"
    SCENES = "scenes_done"
    FOOTAGE = "footage_done"
    VOICE = "voice_done"
    SUBTITLE = "subtitle_done"
    MUSIC = "music_done"
    TIMELINE = "timeline_done"
    RENDER = "render_done"
    SEO = "seo_done"
    THUMBNAIL = "thumbnail_done"
    QC = "qc_done"


CHECKPOINT_STATES = [s.value for s in CheckpointState]


@dataclass(slots=True)
class ProjectConfig:
    project_name: str
    topic: str
    niche: str = "Documentary"
    language: str = "en"
    duration_minutes: int = 18
    style_preset: str = "Netflix Cinematic"
    output_resolution: str = "3840x2160"
    voice_preset: str = "Narrator Pro"
    render_preset: str = "Cinematic 4K"


@dataclass(slots=True)
class PipelineContext:
    project_id: int
    base_dir: Path
    config: ProjectConfig
    settings: dict[str, Any]
    metadata: dict[str, Any] = field(default_factory=dict)
