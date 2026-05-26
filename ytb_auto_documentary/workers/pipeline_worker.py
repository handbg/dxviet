from __future__ import annotations

from PySide6.QtCore import QObject, Signal, Slot


class PipelineWorker(QObject):
    progress = Signal(int, str)
    finished = Signal()
    failed = Signal(str)

    def __init__(self, pipeline, ctx):
        super().__init__()
        self.pipeline = pipeline
        self.ctx = ctx
        self._cancel = False

    def cancel(self):
        self._cancel = True

    @Slot()
    def run(self):
        try:
            self.pipeline.run(self.ctx, self.progress.emit, cancel_flag=lambda: self._cancel)
            self.finished.emit()
        except Exception as e:
            self.failed.emit(str(e))
