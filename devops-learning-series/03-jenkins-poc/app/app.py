"""
Jenkins & GitHub Integration POC - sample "Calculator" service.

Small on purpose: the focus of this repo is the PIPELINE, not the app.
Change something here, push to GitHub, and watch Jenkins build, test and
deploy it automatically.

    GET /                         service info (version + git commit baked in at build time)
    GET /health                   health check used after deployment
    GET /api/add?a=2&b=3          -> {"result": 5}
    GET /api/divide?a=6&b=3       -> {"result": 2.0}   (b=0 -> HTTP 400)
"""

import os

from flask import Flask, jsonify, request

app = Flask(__name__)

APP_VERSION = os.getenv("APP_VERSION", "dev")
GIT_COMMIT = os.getenv("GIT_COMMIT", "unknown")
BUILD_NUMBER = os.getenv("BUILD_NUMBER", "local")


def add(a: float, b: float) -> float:
    return a + b


def divide(a: float, b: float) -> float:
    if b == 0:
        raise ZeroDivisionError("b must not be 0")
    return a / b


def _numbers():
    try:
        return float(request.args["a"]), float(request.args["b"])
    except (KeyError, ValueError):
        return None


@app.get("/")
def index():
    return jsonify(
        service="jenkins-demo-app",
        message="Deployed by Jenkins!",
        version=APP_VERSION,
        git_commit=GIT_COMMIT,
        jenkins_build=BUILD_NUMBER,
    )


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/api/add")
def api_add():
    nums = _numbers()
    if nums is None:
        return jsonify(error="query parameters a and b must be numbers"), 400
    return jsonify(result=add(*nums))


@app.get("/api/divide")
def api_divide():
    nums = _numbers()
    if nums is None:
        return jsonify(error="query parameters a and b must be numbers"), 400
    try:
        return jsonify(result=divide(*nums))
    except ZeroDivisionError as exc:
        return jsonify(error=str(exc)), 400


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
