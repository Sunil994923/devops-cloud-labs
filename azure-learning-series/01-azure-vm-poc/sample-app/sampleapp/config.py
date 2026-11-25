"""Runtime configuration, read once from environment variables (12-factor style)."""
from __future__ import annotations

import os
import socket
from dataclasses import dataclass


def _int(name: str, default: int) -> int:
    raw = os.getenv(name, "").strip()
    if not raw:
        return default
    try:
        return int(raw)
    except ValueError:
        raise ValueError(f"{name} must be an integer, got {raw!r}") from None


@dataclass(frozen=True)
class Settings:
    app_env: str
    app_version: str
    # "services" = Postgres + Redis (containers); "memory" = in-process (tests, quick demos)
    backend: str
    database_url: str
    redis_url: str
    queue_name: str
    upload_dir: str
    max_upload_mb: int
    work_seconds: int
    max_slow_seconds: int
    stale_seconds: int
    db_pool_size: int
    public_base_url: str
    served_by: str

    @classmethod
    def from_env(cls) -> "Settings":
        backend = os.getenv("APP_BACKEND", "services").strip().lower()
        if backend not in {"services", "memory"}:
            raise ValueError("APP_BACKEND must be 'services' or 'memory'")
        settings = cls(
            app_env=os.getenv("APP_ENV", "local"),
            app_version=os.getenv("APP_VERSION", "0.1.0"),
            backend=backend,
            database_url=os.getenv("DATABASE_URL", ""),
            redis_url=os.getenv("REDIS_URL", ""),
            queue_name=os.getenv("QUEUE_NAME", "jobs"),
            upload_dir=os.getenv("UPLOAD_DIR", "/data/uploads"),
            max_upload_mb=_int("MAX_UPLOAD_MB", 10),
            work_seconds=_int("WORK_SECONDS", 3),
            max_slow_seconds=_int("MAX_SLOW_SECONDS", 150),
            stale_seconds=_int("STALE_SECONDS", 300),
            db_pool_size=_int("DB_POOL_SIZE", 5),
            public_base_url=os.getenv("PUBLIC_BASE_URL", "http://localhost:8080").rstrip("/"),
            served_by=socket.gethostname(),
        )
        if settings.backend == "services":
            missing = [n for n, v in (("DATABASE_URL", settings.database_url),
                                      ("REDIS_URL", settings.redis_url)) if not v]
            if missing:
                raise ValueError(f"Missing required environment variables: {', '.join(missing)}")
        return settings
