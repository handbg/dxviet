from __future__ import annotations

import random
import time
from typing import Callable, TypeVar

T = TypeVar("T")


def with_retry(fn: Callable[[], T], retries: int = 3, backoff: float = 1.4, base_delay: float = 0.35) -> T:
    last_err: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            return fn()
        except Exception as exc:  # noqa: PERF203
            last_err = exc
            if attempt >= retries:
                break
            delay = (base_delay * (backoff ** (attempt - 1))) + random.uniform(0.0, 0.15)
            time.sleep(delay)
    raise RuntimeError(f"retry_failed after {retries} attempts") from last_err
