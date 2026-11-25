"""Builds the store + queue for the configured backend and waits for them."""
from __future__ import annotations

import logging
import time

from .config import Settings
from .jobqueue import JobQueue, MemoryQueue, RedisQueue
from .store import JobStore, MemoryStore, PostgresStore

log = logging.getLogger(__name__)


def build(settings: Settings) -> tuple[JobStore, JobQueue]:
    if settings.backend == "memory":
        return MemoryStore(), MemoryQueue()
    return (PostgresStore(settings.database_url, settings.db_pool_size),
            RedisQueue(settings.redis_url, settings.queue_name))


def wait_until_ready(store: JobStore, queue: JobQueue, timeout: float = 60.0) -> None:
    """Retry until database and queue answer. Containers can start in any order."""
    deadline = time.monotonic() + timeout
    attempt = 0
    while True:
        attempt += 1
        try:
            store.ping()
            queue.ping()
            store.init_schema()
            return
        except Exception as exc:  # noqa: BLE001 - any connection error means "not yet"
            if time.monotonic() >= deadline:
                raise RuntimeError(f"dependencies not ready after {timeout:.0f}s: {exc}") from exc
            log.warning("waiting for database/queue (attempt %d): %s", attempt, exc)
            time.sleep(min(2 * attempt, 5))
