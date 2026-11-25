#!/usr/bin/env bash
# Runs `docker compose` with the platform layer + application layer merged.
#
#   ./ops/compose.sh up -d --build        ./ops/compose.sh ps
#   ./ops/compose.sh logs -f web          ./ops/compose.sh down
#
# Environment overrides:
#   ENV_FILE     path to the env file           (default: <POC root>/.env)
#   APP_COMPOSE  application compose file       (default: sample-app/compose.app.yaml)
#   PROJECT_NAME compose project name           (default: azlab)
set -euo pipefail

POC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ENV_FILE="${ENV_FILE:-$POC_DIR/.env}"
APP_COMPOSE="${APP_COMPOSE:-sample-app/compose.app.yaml}"

if [[ ! -f "$ENV_FILE" ]]; then
  echo "ERROR: $ENV_FILE not found. Run: cp .env.example .env  (then edit it)" >&2
  exit 1
fi

env_value() { # last assignment wins, like docker compose
  grep -E "^$1=" "$ENV_FILE" | tail -n 1 | cut -d= -f2- | tr -d '\r' || true
}

PROXY_MODE="$(env_value PROXY_MODE)"
PROXY_MODE="${PROXY_MODE:-http}"
case "$PROXY_MODE" in
  http) ;;
  https)
    for var in SITE_DOMAIN ACME_EMAIL; do
      if [[ -z "$(env_value "$var")" ]]; then
        echo "ERROR: PROXY_MODE=https needs $var in $ENV_FILE" >&2
        exit 1
      fi
    done
    ;;
  *) echo "ERROR: PROXY_MODE must be http or https (got '$PROXY_MODE')" >&2; exit 1 ;;
esac

exec docker compose \
  --project-name "${PROJECT_NAME:-azlab}" \
  --project-directory "$POC_DIR" \
  --env-file "$ENV_FILE" \
  -f "$POC_DIR/platform/compose.proxy.yaml" \
  -f "$POC_DIR/platform/compose.$PROXY_MODE.yaml" \
  -f "$POC_DIR/$APP_COMPOSE" \
  "$@"
