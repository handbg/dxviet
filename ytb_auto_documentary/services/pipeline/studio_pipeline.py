from __future__ import annotations

import json
from pathlib import Path

from services.retry import with_retry

PHASES = [
    ("research_done", "research"),
    ("viral_score_done", "viral"),
    ("facts_done", "facts"),
    ("script_done", "script"),
    ("scenes_done", "scenes"),
    ("footage_done", "footage"),
    ("voice_done", "voice"),
    ("subtitle_done", "subtitle"),
    ("music_done", "music"),
    ("timeline_done", "timeline"),
    ("render_done", "render"),
    ("seo_done", "seo"),
    ("thumbnail_done", "thumbnail"),
    ("qc_done", "qc"),
]


class StudioPipeline:
    def __init__(self, checkpoint, logger, db):
        self.cp = checkpoint
        self.logger = logger
        self.db = db

    def run(self, ctx, progress_cb, cancel_flag=lambda: False):
        out = ctx.base_dir / "outputs"
        out.mkdir(parents=True, exist_ok=True)
        for idx, (state, phase) in enumerate(PHASES, start=1):
            if cancel_flag():
                self.logger.warning("project=%s phase=%s canceled", ctx.project_id, phase)
                raise RuntimeError("Pipeline canceled")
            if self.cp.is_done(ctx.project_id, state):
                progress_cb(int(idx / len(PHASES) * 100), f"Skip {phase}")
                continue
            with_retry(lambda: self._execute_phase(ctx, phase), retries=3)
            self.cp.mark_done(ctx.project_id, state)
            self.db.execute("INSERT INTO logs(project_id,level,message) VALUES(?,?,?)", (ctx.project_id, "INFO", f"done:{phase}"))
            progress_cb(int(idx / len(PHASES) * 100), f"Done {phase}")
        self.db.execute("UPDATE projects SET status=? WHERE id=?", ("done", ctx.project_id))

    def _execute_phase(self, ctx, phase: str):
        out = ctx.base_dir / "outputs"
        self.logger.info("phase=%s project=%s", phase, ctx.project_id)
        payload = {
            "phase": phase,
            "topic": ctx.config.topic,
            "style": ctx.config.style_preset,
            "language": ctx.config.language,
            "mock_mode": ctx.settings.get("mock_mode", True),
        }
        if phase == "research":
            (out / "research_brief.md").write_text(f"# Research Brief\nTopic: {ctx.config.topic}\n", encoding="utf-8")
            (out / "competitor_analysis.csv").write_text("channel,views_day\nMockDoc,12000\n", encoding="utf-8")
            (out / "viral_patterns.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
            (out / "content_gap_report.csv").write_text("gap,score\nUntold route mystery,0.82\n", encoding="utf-8")
        elif phase == "viral":
            (out / "viral_score.json").write_text(json.dumps({**payload, "score": 81}, indent=2), encoding="utf-8")
            (out / "top_ideas.csv").write_text("idea,score\nAncient Trade Route Mystery,81\n", encoding="utf-8")
        elif phase == "render":
            ffmpeg = ctx.settings.get("ffmpeg_path", "ffmpeg")
            render_plan = {"command": [ffmpeg, "-i", "timeline.mp4", "-c:v", "libx264", "final.mp4"], **payload}
            (out / "render_plan.json").write_text(json.dumps(render_plan, indent=2), encoding="utf-8")
        else:
            (out / f"{phase}.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
