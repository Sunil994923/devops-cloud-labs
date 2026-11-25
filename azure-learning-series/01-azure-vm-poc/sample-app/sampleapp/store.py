"""Job persistence: PostgreSQL in containers, an in-memory dict for tests."""
from __future__ import annotations

import copy
import threading
from datetime import datetime, timedelta, timezone
from typing import Any, Protocol

STATUSES = ("queued", "processing", "done", "failed")


def _now() -> datetime:
    return datetime.now(timezone.utc)


class JobStore(Protocol):
    def init_schema(self) -> None: ...
    def ping(self) -> None: ...
    def create(self, job: dict[str, Any]) -> dict[str, Any]: ...
    def get(self, job_id: str) -> dict[str, Any] | None: ...
    def list(self, limit: int = 50) -> list[dict[str, Any]]: ...
    def set_status(self, job_id: str, status: str, *, result: dict | None = None,
                   error: str | None = None) -> None: ...
    def stale_ids(self, older_than_seconds: int) -> list[str]: ...


class MemoryStore:
    """Thread-safe in-process store. Data disappears when the process exits."""

    def __init__(self) -> None:
        self._jobs: dict[str, dict[str, Any]] = {}
        self._lock = threading.Lock()

    def init_schema(self) -> None:
        return None

    def ping(self) -> None:
        return None

    def create(self, job: dict[str, Any]) -> dict[str, Any]:
        now = _now()
        row = {**job, "created_at": now, "updated_at": now, "result": None, "error": None}
        with self._lock:
            self._jobs[job["id"]] = row
        return _public(row)

    def get(self, job_id: str) -> dict[str, Any] | None:
        with self._lock:
            row = self._jobs.get(job_id)
            return _public(copy.deepcopy(row)) if row else None

    def list(self, limit: int = 50) -> list[dict[str, Any]]:
        with self._lock:
            rows = sorted(self._jobs.values(), key=lambda r: r["created_at"], reverse=True)
            return [_public(copy.deepcopy(r)) for r in rows[:limit]]

    def set_status(self, job_id, status, *, result=None, error=None) -> None:
        _check_status(status)
        with self._lock:
            row = self._jobs[job_id]
            row.update(status=status, result=result, error=error, updated_at=_now())

    def stale_ids(self, older_than_seconds: int) -> list[str]:
        cutoff = _now() - timedelta(seconds=older_than_seconds)
        with self._lock:
            return [r["id"] for r in self._jobs.values()
                    if r["status"] in ("queued", "processing") and r["updated_at"] < cutoff]


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS jobs (
    id            TEXT PRIMARY KEY,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    submitted_by  TEXT NOT NULL,
    kind          TEXT NOT NULL,
    filename      TEXT,
    status        TEXT NOT NULL,
    result        JSONB,
    error         TEXT,
    served_by     TEXT
);
CREATE INDEX IF NOT EXISTS jobs_created_at_idx ON jobs (created_at DESC);
CREATE INDEX IF NOT EXISTS jobs_status_idx ON jobs (status);
"""

_COLUMNS = ("id, created_at, updated_at, submitted_by, kind, filename, status, "
            "result, error, served_by")


class PostgresStore:
    """PostgreSQL store with a small connection pool (pool size = DB_POOL_SIZE)."""

    def __init__(self, dsn: str, pool_size: int = 5) -> None:
        # Imported lazily so unit tests do not need the PostgreSQL driver.
        from psycopg.rows import dict_row
        from psycopg_pool import ConnectionPool

        self._pool = ConnectionPool(
            dsn, min_size=1, max_size=pool_size, open=False,
            kwargs={"autocommit": True, "row_factory": dict_row},
        )
        self._pool.open(wait=False)

    def init_schema(self) -> None:
        # web (several gunicorn workers) and worker start at the same time:
        # an advisory lock stops two CREATE TABLE statements racing each other.
        with self._pool.connection() as conn, conn.transaction():
            conn.execute("SELECT pg_advisory_xact_lock(424242)")
            conn.execute(SCHEMA_SQL)

    def ping(self) -> None:
        with self._pool.connection(timeout=3) as conn:
            conn.execute("SELECT 1")

    def create(self, job: dict[str, Any]) -> dict[str, Any]:
        with self._pool.connection() as conn:
            row = conn.execute(
                f"""INSERT INTO jobs (id, submitted_by, kind, filename, status, served_by)
                    VALUES (%(id)s, %(submitted_by)s, %(kind)s, %(filename)s, %(status)s,
                            %(served_by)s)
                    RETURNING {_COLUMNS}""",
                job,
            ).fetchone()
        return _public(row)

    def get(self, job_id: str) -> dict[str, Any] | None:
        with self._pool.connection() as conn:
            row = conn.execute(f"SELECT {_COLUMNS} FROM jobs WHERE id = %s", (job_id,)).fetchone()
        return _public(row) if row else None

    def list(self, limit: int = 50) -> list[dict[str, Any]]:
        with self._pool.connection() as conn:
            rows = conn.execute(
                f"SELECT {_COLUMNS} FROM jobs ORDER BY created_at DESC LIMIT %s", (limit,)
            ).fetchall()
        return [_public(r) for r in rows]

    def set_status(self, job_id, status, *, result=None, error=None) -> None:
        _check_status(status)
        from psycopg.types.json import Jsonb

        with self._pool.connection() as conn:
            conn.execute(
                """UPDATE jobs SET status = %s, result = %s, error = %s, updated_at = now()
                   WHERE id = %s""",
                (status, Jsonb(result) if result is not None else None, error, job_id),
            )

    def stale_ids(self, older_than_seconds: int) -> list[str]:
        with self._pool.connection() as conn:
            rows = conn.execute(
                """SELECT id FROM jobs
                   WHERE status IN ('queued', 'processing')
                     AND updated_at < now() - make_interval(secs => %s)""",
                (older_than_seconds,),
            ).fetchall()
        return [r["id"] for r in rows]


def _check_status(status: str) -> None:
    if status not in STATUSES:
        raise ValueError(f"unknown status {status!r}")


def _public(row: dict[str, Any]) -> dict[str, Any]:
    out = dict(row)
    for key in ("created_at", "updated_at"):
        if isinstance(out.get(key), datetime):
            out[key] = out[key].isoformat()
    return out
