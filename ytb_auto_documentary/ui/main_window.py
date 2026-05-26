from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QThread
from PySide6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QPushButton,
    QProgressBar,
    QSpinBox,
    QStackedWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from core.models import PipelineContext, ProjectConfig
from workers.pipeline_worker import PipelineWorker

TABS = [
    "Dashboard", "Project", "Settings", "Research", "Script", "Scenes", "Footage", "Voice", "Music",
    "Timeline", "Render", "SEO", "Thumbnail", "QC", "Batch Queue", "Logs",
]
STYLE_PRESETS = [
    "Travel Documentary", "Dark Documentary", "Netflix Cinematic", "BBC Earth", "Johnny Harris",
    "Vox", "Sleep Documentary", "Isolated Islands", "Hidden Africa", "Impossible Places", "Ancient Civilizations",
]


class MainWindow(QMainWindow):
    def __init__(self, app_ctx):
        super().__init__()
        self.ctx = app_ctx
        self.thread = None
        self.worker = None
        self.setWindowTitle("YTB Auto Documentary Studio PRO")
        self.resize(1500, 920)
        root = QWidget()
        self.setCentralWidget(root)
        layout = QHBoxLayout(root)

        self.sidebar = QListWidget()
        self.sidebar.addItems(TABS)
        layout.addWidget(self.sidebar, 1)

        self.stack = QStackedWidget()
        layout.addWidget(self.stack, 6)
        self.pages = {n: self._build_page(n) for n in TABS}
        for n in TABS:
            self.stack.addWidget(self.pages[n])
        self.sidebar.currentRowChanged.connect(self.stack.setCurrentIndex)
        self.sidebar.setCurrentRow(0)

    def _build_page(self, name: str) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        v.addWidget(QLabel(f"{name}"))

        if name == "Project":
            form = QFormLayout()
            self.project_name = QLineEdit("Untitled")
            self.topic = QLineEdit("The Lost Kingdom in Desert")
            self.niche = QLineEdit("History")
            self.language = QLineEdit("en")
            self.duration = QSpinBox(); self.duration.setRange(5, 180); self.duration.setValue(20)
            self.style = QComboBox(); self.style.addItems(STYLE_PRESETS)
            self.resolution = QLineEdit("3840x2160")
            self.voice = QLineEdit("Narrator Pro")
            self.render_preset = QLineEdit("Cinematic 4K")
            for lbl, widget in [
                ("project_name", self.project_name), ("topic", self.topic), ("niche", self.niche),
                ("language", self.language), ("duration", self.duration), ("style_preset", self.style),
                ("output_resolution", self.resolution), ("voice_preset", self.voice), ("render_preset", self.render_preset),
            ]:
                form.addRow(lbl, widget)
            v.addLayout(form)
            row = QHBoxLayout()
            self.run_btn = QPushButton("Run Full Pipeline")
            self.cancel_btn = QPushButton("Cancel")
            self.cancel_btn.setEnabled(False)
            self.run_btn.clicked.connect(self.run_pipeline)
            self.cancel_btn.clicked.connect(self.cancel_pipeline)
            row.addWidget(self.run_btn); row.addWidget(self.cancel_btn)
            v.addLayout(row)
            self.progress = QProgressBar(); v.addWidget(self.progress)

        if name == "Settings":
            form = QFormLayout()
            self.ffmpeg_path = QLineEdit(self.ctx.config.get("ffmpeg_path", "ffmpeg"))
            self.max_threads = QSpinBox(); self.max_threads.setRange(1, 16); self.max_threads.setValue(int(self.ctx.config.get("max_worker_threads", 4)))
            self.mock_mode = QComboBox(); self.mock_mode.addItems(["True", "False"]); self.mock_mode.setCurrentText(str(self.ctx.config.get("mock_mode", True)))
            form.addRow("ffmpeg_path", self.ffmpeg_path)
            form.addRow("max_worker_threads", self.max_threads)
            form.addRow("mock_mode", self.mock_mode)
            save_btn = QPushButton("Save Settings")
            save_btn.clicked.connect(self.save_settings)
            v.addLayout(form); v.addWidget(save_btn)

        if name == "Logs":
            self.logs = QTextEdit()
            self.logs.setReadOnly(True)
            v.addWidget(self.logs)
        return w

    def save_settings(self):
        self.ctx.config["ffmpeg_path"] = self.ffmpeg_path.text().strip() or "ffmpeg"
        self.ctx.config["max_worker_threads"] = self.max_threads.value()
        self.ctx.config["mock_mode"] = self.mock_mode.currentText() == "True"
        self.ctx.cfg_mgr.save(self.ctx.config)
        self._log("settings_saved")

    def run_pipeline(self):
        conf = ProjectConfig(
            project_name=self.project_name.text().strip() or "Untitled",
            topic=self.topic.text().strip() or "Unknown",
            niche=self.niche.text().strip() or "General",
            language=self.language.text().strip() or "en",
            duration_minutes=self.duration.value(),
            style_preset=self.style.currentText(),
            output_resolution=self.resolution.text().strip() or "1920x1080",
            voice_preset=self.voice.text().strip() or "Narrator Pro",
            render_preset=self.render_preset.text().strip() or "Cinematic 1080p",
        )
        cur = self.ctx.db.execute("INSERT INTO projects(name,topic,status) VALUES(?,?,?)", (conf.project_name, conf.topic, "running"))
        project_id = cur.lastrowid
        self.ctx.checkpoint.init_project(project_id)
        pdir = Path("projects") / f"project_{project_id}"
        pdir.mkdir(parents=True, exist_ok=True)
        pc = PipelineContext(project_id=project_id, base_dir=pdir, config=conf, settings=self.ctx.config)

        self.thread = QThread()
        self.worker = PipelineWorker(self.ctx.pipeline, pc)
        self.worker.moveToThread(self.thread)
        self.thread.started.connect(self.worker.run)
        self.worker.progress.connect(self.on_progress)
        self.worker.finished.connect(self.on_done)
        self.worker.failed.connect(self.on_fail)
        self.worker.finished.connect(self.thread.quit)
        self.worker.failed.connect(self.thread.quit)
        self.thread.finished.connect(lambda: self.run_btn.setEnabled(True))
        self.thread.finished.connect(lambda: self.cancel_btn.setEnabled(False))
        self.run_btn.setEnabled(False); self.cancel_btn.setEnabled(True)
        self.thread.start()

    def cancel_pipeline(self):
        if self.worker:
            self.worker.cancel()
            self._log("cancel_requested")

    def on_progress(self, value: int, msg: str):
        self.progress.setValue(value)
        self._log(msg)

    def on_done(self):
        self._log("pipeline_done")

    def on_fail(self, err: str):
        self._log(f"pipeline_failed: {err}")

    def _log(self, text: str):
        if hasattr(self, "logs"):
            self.logs.append(text)
        self.ctx.logger.info(text)
