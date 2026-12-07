#!/usr/bin/env bash
# =============================================================================
# ci.sh - LOCAL Continuous Integration: the checks a CI server runs on every push.
#
#   bash scripts/ci.sh
#
#   1. lint (flake8) + unit tests (pytest)  -> Docker "test" stage, no local Python needed
#   2. build the runtime image
#   3. start a throwaway container
#   4. smoke test it, then remove it
# Exit code 0 = green build, anything else = red build (used by the pre-push hook).
# =============================================================================
set -euo pipefail
cd "$(dirname "$0")/.."

NAME=devops-ci
PORT="${CI_PORT:-8099}"

echo "==> [1/4] Lint + unit tests (Docker build target 'test')"
docker build --target test -t devops-poc-app:ci-test app

echo "==> [2/4] Build runtime image"
docker build -q -t devops-poc-app:ci app >/dev/null

echo "==> [3/4] Start a throwaway container (APP_ENV=qa) on port ${PORT}"
docker rm -f "$NAME" >/dev/null 2>&1 || true
trap 'docker rm -f "$NAME" >/dev/null 2>&1 || true' EXIT
docker run -d --name "$NAME" -p "${PORT}:5000" -e APP_ENV=qa devops-poc-app:ci >/dev/null

echo "==> [4/4] Smoke test"
bash scripts/smoke_test.sh "http://localhost:${PORT}"

echo "==> CI PASSED"
