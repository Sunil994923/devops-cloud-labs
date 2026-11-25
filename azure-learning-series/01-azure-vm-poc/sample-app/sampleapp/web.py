"""Web process: UI + JSON API. Run with gunicorn: `gunicorn "sampleapp.web:create_app()"`.

Endpoints
  GET  /                 UI (shared job board, refreshes every 3 s)
  GET  /health           liveness  - process is up (no dependency checks)
  GET  /ready            readiness - database and queue reachable (503 otherwise)
  GET  /api/info         version, environment, which container answered
  POST /api/jobs         upload a file or text -> 202 Accepted + job id
  GET  /api/jobs         latest jobs from all users + queue depth
  GET  /api/jobs/<id>    one job (poll until status is done/failed)
  GET  /api/slow?seconds=N  sleeps N seconds (lab: proxy / gunicorn timeouts)
"""
from __future__ import annotations

import logging
import time
import uuid
from pathlib import Path

from flask import Flask, g, jsonify, render_template, request
from werkzeug.exceptions import HTTPException
from werkzeug.utils import secure_filename

from . import backends, logs
from .config import Settings
from .jobqueue import JobQueue
from .store import JobStore

log = logging.getLogger("sampleapp.web")


def create_app(settings: Settings | None = None, store: JobStore | None = None,
               queue: JobQueue | None = None) -> Flask:
    settings = settings or Settings.from_env()
    logs.configure()
    if store is None or queue is None:
        store, queue = backends.build(settings)
        backends.wait_until_ready(store, queue)

    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = settings.max_upload_mb * 1024 * 1024
    upload_root = Path(settings.upload_dir)

    @app.before_request
    def _start_timer():
        g.started = time.perf_counter()

    @app.after_request
    def _access_log(response):
        if request.path not in ("/health", "/ready"):  # keep health probes out of the log
            log.info("request", extra={"fields": {
                "method": request.method, "path": request.path, "status": response.status_code,
                "ms": round((time.perf_counter() - g.get("started", time.perf_counter())) * 1000, 1),
                "client": request.headers.get("X-Forwarded-For", request.remote_addr),
            }})
        response.headers["X-Served-By"] = settings.served_by
        return response

    @app.errorhandler(HTTPException)
    def _http_error(exc: HTTPException):
        if exc.code == 413:
            _drain_request_body()
        return jsonify(error=exc.name, detail=exc.description), exc.code

    @app.get("/")
    def index():
        return render_template("index.html", s=settings)

    @app.get("/health")
    def health():
        return jsonify(status="ok", version=settings.app_version, served_by=settings.served_by)

    @app.get("/ready")
    def ready():
        checks = {}
        for name, probe in (("database", store.ping), ("queue", queue.ping)):
            try:
                probe()
                checks[name] = "ok"
            except Exception as exc:  # noqa: BLE001
                checks[name] = f"error: {exc.__class__.__name__}"
        ok = all(v == "ok" for v in checks.values())
        return jsonify(status="ready" if ok else "not-ready", checks=checks), (200 if ok else 503)

    @app.get("/api/info")
    def info():
        return jsonify(app="azlab-sample-app", version=settings.app_version,
                       environment=settings.app_env, backend=settings.backend,
                       served_by=settings.served_by, public_base_url=settings.public_base_url)

    @app.post("/api/jobs")
    def submit_job():
        submitted_by = (request.form.get("submitted_by") or _json("submitted_by") or
                        "anonymous").strip()[:40]
        upload = request.files.get("file")
        text = request.form.get("text") or _json("text")
        if upload and upload.filename:
            kind, filename, data = "file", secure_filename(upload.filename) or "upload.bin", None
        elif text:
            kind, filename, data = "text", "input.txt", text.encode("utf-8")
        else:
            return jsonify(error="Bad Request", detail="send a 'file' or a 'text' field"), 400

        job_id = uuid.uuid4().hex
        job_dir = upload_root / job_id
        job_dir.mkdir(parents=True, exist_ok=True)
        target = job_dir / filename
        if data is None:
            upload.save(target)
        else:
            target.write_bytes(data)

        job = store.create({"id": job_id, "submitted_by": submitted_by, "kind": kind,
                            "filename": filename, "status": "queued",
                            "served_by": settings.served_by})
        try:
            queue.push(job_id)
        except Exception as exc:  # noqa: BLE001
            store.set_status(job_id, "failed", error="queue unavailable")
            log.error("enqueue failed", extra={"fields": {"job": job_id, "err": str(exc)}})
            return jsonify(error="Service Unavailable", detail="queue unavailable"), 503

        url = f"{settings.public_base_url}/api/jobs/{job_id}"
        return jsonify(job=job, links={"self": url}), 202, {"Location": url}

    @app.get("/api/jobs")
    def list_jobs():
        limit = max(1, min(request.args.get("limit", 50, type=int), 200))
        return jsonify(jobs=store.list(limit), queue_depth=queue.depth(),
                       served_by=settings.served_by)

    @app.get("/api/jobs/<job_id>")
    def get_job(job_id: str):
        job = store.get(job_id)
        if job is None:
            return jsonify(error="Not Found", detail=f"no job {job_id}"), 404
        return jsonify(job=job)

    @app.get("/api/slow")
    def slow():
        seconds = max(0, min(request.args.get("seconds", 5, type=int), settings.max_slow_seconds))
        time.sleep(seconds)
        return jsonify(slept=seconds, served_by=settings.served_by)

    return app


DRAIN_LIMIT = 64 * 1024 * 1024


def _drain_request_body() -> None:
    """Read and discard an oversized body before answering 413.

    If the app answers without reading the body, a reverse proxy that is still
    uploading it can block until its write timeout and the user never sees the 413.
    The proxy's own max body size (MAX_BODY_SIZE) caps how much is drained here.
    """
    stream = request.environ.get("wsgi.input")
    remaining = min(request.content_length or 0, DRAIN_LIMIT)
    while stream is not None and remaining > 0:
        chunk = stream.read(min(65536, remaining))
        if not chunk:
            break
        remaining -= len(chunk)


def _json(key: str) -> str | None:
    body = request.get_json(silent=True)
    if isinstance(body, dict) and isinstance(body.get(key), str):
        return body[key]
    return None
