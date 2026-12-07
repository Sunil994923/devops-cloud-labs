"""
DevOps Hands-On POC - "Task Tracker" API.

Endpoints
    GET  /                       app name, version, environment
    GET  /health                 LIVENESS  - is the process alive?          (k8s livenessProbe)
    GET  /ready                  READINESS - can it take traffic right now? (k8s readinessProbe)
    GET  /metrics                Prometheus metrics
    GET  /api/config             non-secret runtime configuration
    GET  /api/tasks              list tasks
    POST /api/tasks              create a task  {"title": "..."}

Failure simulation (only when ENABLE_DEBUG_ENDPOINTS=true, never in prod)
    GET  /api/simulate/error     raises an exception -> HTTP 500 + stack trace in logs
    GET  /api/simulate/slow?seconds=2   slow response (latency investigation)
    POST /api/simulate/not-ready toggles readiness (watch k8s remove the pod from the Service)
"""

import os
import socket
import time
import uuid

from flask import Flask, g, jsonify, request
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from werkzeug.exceptions import HTTPException

from config import Config
from logging_config import setup_logging
from metrics import APP_INFO, LATENCY, REQUESTS, TASKS


def create_app(config: Config = None) -> Flask:
    config = (config or Config()).validate()  # fail fast on bad configuration
    log = setup_logging(config.log_level, config.log_format)

    app = Flask(__name__)
    app.config["APP"] = config
    app.config["READY"] = True
    tasks = []

    APP_INFO.info({"version": config.app_version, "environment": config.app_env})

    # ------------------------------------------------------------------ hooks
    @app.before_request
    def start_timer():
        g.start = time.perf_counter()
        # Re-use the caller's request id (e.g. from a load balancer) or create one
        g.request_id = request.headers.get("X-Request-ID", uuid.uuid4().hex[:12])

    @app.after_request
    def record(response):
        duration = time.perf_counter() - g.get("start", time.perf_counter())
        endpoint = request.url_rule.rule if request.url_rule else "unknown"
        if endpoint != "/metrics":
            REQUESTS.labels(request.method, endpoint, response.status_code).inc()
            LATENCY.labels(endpoint).observe(duration)
            log.info(
                "request completed",
                extra={
                    "request_id": g.get("request_id"),
                    "method": request.method,
                    "path": request.path,
                    "status": response.status_code,
                    "duration_ms": round(duration * 1000, 2),
                },
            )
        response.headers["X-Request-ID"] = g.get("request_id", "")
        return response

    @app.errorhandler(Exception)
    def unhandled(exc):
        if isinstance(exc, HTTPException):  # 404, 405 ... are not server errors
            return exc
        log.exception("unhandled error", extra={"request_id": g.get("request_id")})
        return jsonify(error="internal server error", request_id=g.get("request_id")), 500

    # ------------------------------------------------------------- endpoints
    @app.get("/")
    def index():
        greeting = "Welcome to the NEW Task Tracker!" if config.feature_new_greeting else "Task Tracker API"
        return jsonify(
            message=greeting,
            version=config.app_version,
            environment=config.app_env,
            hostname=socket.gethostname(),
        )

    @app.get("/health")
    def health():
        return jsonify(status="ok")

    @app.get("/ready")
    def ready():
        if app.config["READY"]:
            return jsonify(status="ready")
        return jsonify(status="not ready"), 503

    @app.get("/metrics")
    def metrics():
        return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}

    @app.get("/api/config")
    def show_config():
        return jsonify(config.public_dict())

    @app.get("/api/tasks")
    def list_tasks():
        return jsonify(tasks=tasks, count=len(tasks))

    @app.post("/api/tasks")
    def create_task():
        body = request.get_json(silent=True) or {}
        title = str(body.get("title", "")).strip()
        if not title:
            return jsonify(error='JSON body {"title": "..."} is required'), 400
        if len(tasks) >= config.max_tasks:
            log.warning("task limit reached", extra={"request_id": g.request_id})
            return jsonify(error=f"task limit ({config.max_tasks}) reached"), 409
        task = {"id": len(tasks) + 1, "title": title, "done": False}
        tasks.append(task)
        TASKS.set(len(tasks))
        return jsonify(task), 201

    # ------------------------------------------------ failure simulation
    if config.enable_debug_endpoints:

        @app.get("/api/simulate/error")
        def simulate_error():
            raise ValueError("Simulated failure for troubleshooting practice")

        @app.get("/api/simulate/slow")
        def simulate_slow():
            seconds = min(float(request.args.get("seconds", "2")), 10.0)
            time.sleep(seconds)
            return jsonify(slept_seconds=seconds)

        @app.post("/api/simulate/not-ready")
        def toggle_ready():
            app.config["READY"] = not app.config["READY"]
            log.warning("readiness toggled", extra={"request_id": g.request_id})
            return jsonify(ready=app.config["READY"])

    log.info(
        "application started",
        extra={"app_env": config.app_env, "version": config.app_version},
    )
    return app


# gunicorn entry point:  gunicorn "app:create_app()"
if __name__ == "__main__":
    create_app().run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
