"""Unit tests run against the in-memory backend: no Postgres, Redis or Docker needed."""
from __future__ import annotations

import hashlib
import io
from dataclasses import replace

import pytest

from sampleapp.config import Settings
from sampleapp.jobqueue import MemoryQueue
from sampleapp.processing import analyse
from sampleapp.store import MemoryStore
from sampleapp.web import create_app
from sampleapp.worker import process_one, requeue_stale, run


@pytest.fixture()
def settings(tmp_path, monkeypatch):
    monkeypatch.setenv("APP_BACKEND", "memory")
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path))
    monkeypatch.setenv("WORK_SECONDS", "0")
    monkeypatch.setenv("MAX_UPLOAD_MB", "1")
    monkeypatch.setenv("MAX_SLOW_SECONDS", "1")
    monkeypatch.setenv("PUBLIC_BASE_URL", "http://203.0.113.10:8080/")
    return Settings.from_env()


@pytest.fixture()
def env(settings):
    store, queue = MemoryStore(), MemoryQueue()
    app = create_app(settings, store, queue)
    return app.test_client(), store, queue, settings


def test_health_and_ready(env):
    client, *_ = env
    assert client.get("/health").get_json()["status"] == "ok"
    ready = client.get("/ready")
    assert ready.status_code == 200
    assert ready.get_json()["checks"] == {"database": "ok", "queue": "ok"}


def test_ready_returns_503_when_queue_down(env):
    client, _, queue, _ = env

    def broken():
        raise ConnectionError("down")

    queue.ping = broken
    res = client.get("/ready")
    assert res.status_code == 503
    assert res.get_json()["checks"]["queue"].startswith("error")


def test_submit_text_returns_202_and_public_link(env):
    client, store, queue, _ = env
    res = client.post("/api/jobs", data={"text": "hello azure\nsecond line", "submitted_by": "asha"})
    assert res.status_code == 202
    job = res.get_json()["job"]
    assert job["status"] == "queued" and job["submitted_by"] == "asha"
    # links use PUBLIC_BASE_URL (trailing slash stripped), never the container hostname
    assert res.headers["Location"] == f"http://203.0.113.10:8080/api/jobs/{job['id']}"
    assert queue.depth() == 1
    assert store.get(job["id"]) is not None


def test_submit_json_body(env):
    client, *_ = env
    res = client.post("/api/jobs", json={"text": "from json", "submitted_by": "api"})
    assert res.status_code == 202


def test_submit_file_and_worker_processes_it(env):
    client, store, queue, settings = env
    payload = b"line one\nline two words here\n"
    res = client.post("/api/jobs", data={"file": (io.BytesIO(payload), "../../etc/notes.txt")},
                      content_type="multipart/form-data")
    assert res.status_code == 202
    job = res.get_json()["job"]
    assert job["filename"] == "etc_notes.txt"  # path traversal stripped by secure_filename

    process_one(store, settings, queue.pop(timeout=0))
    done = client.get(f"/api/jobs/{job['id']}").get_json()["job"]
    assert done["status"] == "done"
    assert done["result"]["sha256"] == hashlib.sha256(payload).hexdigest()
    assert done["result"]["lines"] == 2


def test_submit_without_input_is_400(env):
    client, *_ = env
    assert client.post("/api/jobs", data={}).status_code == 400


def test_upload_too_large_is_413(env):
    client, *_ = env
    big = io.BytesIO(b"x" * (2 * 1024 * 1024))
    res = client.post("/api/jobs", data={"file": (big, "big.bin")}, content_type="multipart/form-data")
    assert res.status_code == 413
    assert res.get_json()["error"] == "Request Entity Too Large"


def test_queue_failure_marks_job_failed_and_returns_503(env):
    client, store, queue, _ = env

    def broken(_job_id):
        raise ConnectionError("redis down")

    queue.push = broken
    res = client.post("/api/jobs", data={"text": "x"})
    assert res.status_code == 503
    assert store.list()[0]["status"] == "failed"


def test_list_jobs_and_404(env):
    client, *_ = env
    client.post("/api/jobs", data={"text": "a"})
    client.post("/api/jobs", data={"text": "b"})
    body = client.get("/api/jobs").get_json()
    assert len(body["jobs"]) == 2 and body["queue_depth"] == 2
    assert client.get("/api/jobs/does-not-exist").status_code == 404


def test_slow_is_capped(env):
    client, *_ = env
    assert client.get("/api/slow?seconds=999").get_json()["slept"] == 1


def test_index_page_shows_public_url(env):
    client, *_ = env
    html = client.get("/").get_data(as_text=True)
    assert "http://203.0.113.10:8080" in html


def test_worker_marks_missing_input_as_failed(env):
    client, store, queue, settings = env
    job = client.post("/api/jobs", data={"text": "x"}).get_json()["job"]
    broken = replace(settings, upload_dir=settings.upload_dir + "-missing")
    process_one(store, broken, queue.pop(timeout=0))
    assert store.get(job["id"])["status"] == "failed"


def test_requeue_stale_and_run_loop(env):
    client, store, queue, settings = env
    job = client.post("/api/jobs", data={"text": "stuck"}).get_json()["job"]
    queue.pop(timeout=0)  # simulate a lost queue entry
    assert requeue_stale(store, queue, older_than_seconds=-1) == 1
    handled = run(settings, store, queue, stop_after=1)
    assert handled == 1
    assert store.get(job["id"])["status"] == "done"


def test_analyse():
    out = analyse(b"one two\nthree")
    assert out == {"bytes": 13, "sha256": hashlib.sha256(b"one two\nthree").hexdigest(),
                   "lines": 2, "words": 3, "preview": "one two"}


def test_settings_require_urls_for_services_backend(monkeypatch):
    monkeypatch.setenv("APP_BACKEND", "services")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("REDIS_URL", raising=False)
    with pytest.raises(ValueError, match="DATABASE_URL"):
        Settings.from_env()
