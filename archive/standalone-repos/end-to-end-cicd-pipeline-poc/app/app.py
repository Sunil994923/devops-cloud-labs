"""
End-to-End CI/CD POC - "Inventory" API.

    GET /                  service info: version, git commit, build number
    GET /health            liveness  (Docker HEALTHCHECK, Kubernetes livenessProbe, pipeline health check)
    GET /ready             readiness (Kubernetes readinessProbe)
    GET /metrics           Prometheus metrics
    GET /api/items         list inventory items
    GET /api/items/<id>    one item (404 if unknown)

APP_BROKEN=true (baked in with `--build-arg APP_BROKEN=true`, pipeline parameter
SIMULATE_BAD_RELEASE) makes /health and /ready fail - a realistic "bad release"
that the pipeline must detect and roll back.
"""

import os

from flask import Flask, jsonify, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, generate_latest

APP_VERSION = os.getenv("APP_VERSION", "dev")
GIT_COMMIT = os.getenv("GIT_COMMIT", "unknown")
BUILD_NUMBER = os.getenv("BUILD_NUMBER", "local")
APP_ENV = os.getenv("APP_ENV", "local")

ITEMS = [
    {"id": 1, "name": "Laptop", "quantity": 12},
    {"id": 2, "name": "Monitor", "quantity": 30},
    {"id": 3, "name": "Keyboard", "quantity": 54},
]

REQUESTS = Counter("inventory_requests_total", "Requests by endpoint and status", ["endpoint", "status"])


def is_broken() -> bool:
    return os.getenv("APP_BROKEN", "false").lower() == "true"


def create_app() -> Flask:
    app = Flask(__name__)

    @app.after_request
    def count(response):
        endpoint = request.url_rule.rule if request.url_rule else "unknown"
        if endpoint != "/metrics":
            REQUESTS.labels(endpoint, response.status_code).inc()
        return response

    @app.get("/")
    def index():
        return jsonify(
            service="cicd-demo-app",
            version=APP_VERSION,
            git_commit=GIT_COMMIT,
            build=BUILD_NUMBER,
            environment=APP_ENV,
        )

    @app.get("/health")
    def health():
        if is_broken():
            return jsonify(status="broken", reason="simulated bad release"), 500
        return jsonify(status="ok", version=APP_VERSION)

    @app.get("/ready")
    def ready():
        if is_broken():
            return jsonify(status="not ready"), 503
        return jsonify(status="ready")

    @app.get("/metrics")
    def metrics():
        return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}

    @app.get("/api/items")
    def list_items():
        return jsonify(items=ITEMS, count=len(ITEMS))

    @app.get("/api/items/<int:item_id>")
    def get_item(item_id: int):
        for item in ITEMS:
            if item["id"] == item_id:
                return jsonify(item)
        return jsonify(error=f"item {item_id} not found"), 404

    return app


app = create_app()

if __name__ == "__main__":
    # Development server only - the container runs gunicorn (see Dockerfile).
    # Default to localhost: binding to 0.0.0.0 is flagged by bandit (B104) because it
    # exposes the dev server on every network interface. Set HOST explicitly if needed.
    app.run(host=os.getenv("HOST", "127.0.0.1"), port=int(os.getenv("PORT", "8000")))
