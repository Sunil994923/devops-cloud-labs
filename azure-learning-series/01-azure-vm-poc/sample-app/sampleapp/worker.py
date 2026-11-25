"""Worker process: takes job ids from the queue and processes them. No listening port.

Run:          python -m sampleapp.worker
Healthcheck:  python -m sampleapp.worker --check   (exit 0 if the loop ran recently)
"""
from __future__ import annotations

import logging
import signal
import sys
import time
from pathlib import Path

from . import backends, logs
from .config import Settings
from .jobqueue import JobQueue
from .processing import analyse
from .store import JobStore

log = logging.getLogger("sampleapp.worker")
HEARTBEAT = Path("/tmp/worker-heartbeat")
HEARTBEAT_MAX_AGE = 30  # seconds; pop() blocks at most 5 s, so 30 s means "stuck"


def process_one(store: JobStore, settings: Settings, job_id: str) -> None:
    job = store.get(job_id)
    if job is None:
        log.warning("job not found", extra={"fields": {"job": job_id}})
        return
    if job["status"] in ("done", "failed"):
        return  # already handled (e.g. re-queued twice) - processing is idempotent
    store.set_status(job_id, "processing")
    started = time.perf_counter()
    try:
        path = Path(settings.upload_dir) / job_id / job["filename"]
        result = analyse(path.read_bytes())
        time.sleep(settings.work_seconds)  # simulated slow work, makes queueing visible
        result["worker_ms"] = round((time.perf_counter() - started) * 1000)
        store.set_status(job_id, "done", result=result)
        log.info("job done", extra={"fields": {"job": job_id, "ms": result["worker_ms"]}})
    except Exception as exc:  # noqa: BLE001 - a bad job must not kill the worker
        store.set_status(job_id, "failed", error=f"{exc.__class__.__name__}: {exc}")
        log.exception("job failed", extra={"fields": {"job": job_id}})


def requeue_stale(store: JobStore, queue: JobQueue, older_than_seconds: int) -> int:
    """Recover jobs stuck in queued/processing (worker crashed, queue data lost)."""
    ids = store.stale_ids(older_than_seconds)
    for job_id in ids:
        store.set_status(job_id, "queued")
        queue.push(job_id)
    if ids:
        log.warning("re-queued stale jobs", extra={"fields": {"count": len(ids)}})
    return len(ids)


def run(settings: Settings, store: JobStore, queue: JobQueue,
        stop_after: int | None = None) -> int:
    """Main loop. `stop_after` limits iterations (used by tests)."""
    stopping = False

    def _stop(signum, _frame):
        nonlocal stopping
        log.info("stop signal received", extra={"fields": {"signal": signum}})
        stopping = True

    signal.signal(signal.SIGTERM, _stop)
    signal.signal(signal.SIGINT, _stop)

    requeue_stale(store, queue, settings.stale_seconds)
    last_sweep = time.monotonic()
    handled = 0
    iterations = 0
    while not stopping and (stop_after is None or iterations < stop_after):
        iterations += 1
        _beat()
        job_id = queue.pop(timeout=5)
        if job_id:
            process_one(store, settings, job_id)
            handled += 1
        if time.monotonic() - last_sweep > settings.stale_seconds:
            requeue_stale(store, queue, settings.stale_seconds)
            last_sweep = time.monotonic()
    return handled


def _beat() -> None:
    try:
        HEARTBEAT.touch()
    except OSError:
        pass


def check() -> int:
    try:
        age = time.time() - HEARTBEAT.stat().st_mtime
    except FileNotFoundError:
        print("no heartbeat yet")
        return 1
    print(f"heartbeat age {age:.0f}s")
    return 0 if age < HEARTBEAT_MAX_AGE else 1


def main() -> int:
    if "--check" in sys.argv:
        return check()
    logs.configure()
    settings = Settings.from_env()
    store, queue = backends.build(settings)
    backends.wait_until_ready(store, queue)
    log.info("worker started", extra={"fields": {"version": settings.app_version,
                                                 "work_seconds": settings.work_seconds}})
    run(settings, store, queue)
    log.info("worker stopped")
    return 0


if __name__ == "__main__":
    sys.exit(main())
