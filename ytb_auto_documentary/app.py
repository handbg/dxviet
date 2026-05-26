from __future__ import annotations

import argparse
from pathlib import Path

from PySide6.QtWidgets import QApplication

from core.config_manager import ConfigManager
from core.logging_setup import setup_logging
from database.db import Database
from services.checkpoint import CheckpointService
from services.pipeline.studio_pipeline import StudioPipeline
from ui.main_window import MainWindow


class AppContext: ...


def build_context() -> AppContext:
    c = AppContext()
    c.cfg_mgr = ConfigManager(Path("config/config.json"))
    c.config = c.cfg_mgr.load()
    c.logger = setup_logging(Path("logs"))
    c.db = Database(Path("database/studio.db"))
    c.db.init()
    c.checkpoint = CheckpointService(c.db)
    c.pipeline = StudioPipeline(c.checkpoint, c.logger, c.db)
    return c


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--headless-smoke", action="store_true")
    args = parser.parse_args()
    ctx = build_context()
    if args.headless_smoke:
        ctx.logger.info("headless smoke passed")
        return
    app = QApplication([])
    main_window = MainWindow(ctx)
    main_window.show()
    app.exec()


if __name__ == "__main__":
    main()
