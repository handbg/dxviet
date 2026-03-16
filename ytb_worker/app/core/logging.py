import logging
import sys
from pythonjsonlogger import jsonlogger


class ServiceFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        if not hasattr(record, "service"):
            record.service = "ytb_worker"
        if not hasattr(record, "request_id"):
            record.request_id = "-"
        if not hasattr(record, "task_id"):
            record.task_id = "-"
        return True


def setup_logging() -> None:
    handler = logging.StreamHandler(sys.stdout)
    formatter = jsonlogger.JsonFormatter(
        "%(asctime)s %(levelname)s %(name)s %(service)s %(request_id)s %(task_id)s %(message)s"
    )
    handler.setFormatter(formatter)
    handler.addFilter(ServiceFilter())

    root = logging.getLogger()
    root.setLevel(logging.INFO)
    root.handlers = [handler]
