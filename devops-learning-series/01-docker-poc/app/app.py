"""
Docker Hands-On POC - sample application.

A deliberately small Flask app that is reused in every lab:

    GET  /            -> greeting + container hostname (shows WHICH container answered)
    GET  /health      -> liveness endpoint used by HEALTHCHECK and Compose
    GET  /info        -> version and environment variables the container received
    GET  /visits      -> visit counter stored in Redis       (Lab 06 - Compose)
    POST /notes       -> append a note to a file in DATA_DIR  (Lab 04 - Volumes)
    GET  /notes       -> read the notes back

Configuration comes ONLY from environment variables (12-factor style),
which is exactly how containers are configured in real projects.
"""

import os
import socket
from datetime import datetime, timezone
from pathlib import Path

from flask import Flask, jsonify, request

app = Flask(__name__)

APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
APP_ENV = os.getenv("APP_ENV", "local")
DATA_DIR = Path(os.getenv("DATA_DIR", "/data"))
REDIS_HOST = os.getenv("REDIS_HOST")  # only set in the Compose lab
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))


def get_redis():
    """Return a Redis client, or None when Redis is not configured."""
    if not REDIS_HOST:
        return None
    import redis  # imported lazily so the app runs without Redis in early labs

    return redis.Redis(host=REDIS_HOST, port=REDIS_PORT, socket_connect_timeout=2)


@app.get("/")
def index():
    return jsonify(
        message="Hello from Docker!",
        hostname=socket.gethostname(),  # inside a container this is the container ID
        version=APP_VERSION,
    )


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/info")
def info():
    return jsonify(
        version=APP_VERSION,
        environment=APP_ENV,
        data_dir=str(DATA_DIR),
        redis_configured=bool(REDIS_HOST),
        python_pid=os.getpid(),
    )


@app.get("/visits")
def visits():
    client = get_redis()
    if client is None:
        return jsonify(error="REDIS_HOST is not set. Run the app with Docker Compose (Lab 06)."), 503
    try:
        count = client.incr("visits")
    except Exception as exc:  # redis.exceptions.ConnectionError and friends
        return jsonify(error=f"Cannot reach Redis at {REDIS_HOST}:{REDIS_PORT}", detail=str(exc)), 503
    return jsonify(visits=int(count), served_by=socket.gethostname())


@app.post("/notes")
def add_note():
    payload = request.get_json(silent=True) or {}
    text = str(payload.get("text", "")).strip()
    if not text:
        return jsonify(error='Send JSON like {"text": "my note"}'), 400
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    line = f"{datetime.now(timezone.utc).isoformat()} | {socket.gethostname()} | {text}\n"
    with open(DATA_DIR / "notes.txt", "a", encoding="utf-8") as fh:
        fh.write(line)
    return jsonify(saved=text), 201


@app.get("/notes")
def list_notes():
    notes_file = DATA_DIR / "notes.txt"
    if not notes_file.exists():
        return jsonify(notes=[])
    lines = notes_file.read_text(encoding="utf-8").splitlines()
    return jsonify(notes=lines)


if __name__ == "__main__":
    # Development server only. The Dockerfile uses gunicorn for real runs.
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
