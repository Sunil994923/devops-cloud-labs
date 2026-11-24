#!/usr/bin/env bash
# =============================================================================
# deploy.sh - DEPLOY MANY: run a given image tag in dev, qa or prod.
#
#   ./scripts/deploy.sh <dev|qa|prod> [image-tag]
#
# The image is NOT rebuilt - the exact image tested in dev is promoted to qa/prod.
# Only the environment file changes.
# =============================================================================
set -euo pipefail
cd "$(dirname "$0")/.."

ENVIRONMENT="${1:?Usage: $0 <dev|qa|prod> [image-tag]}"
TAG="${2:-$(cat .last-build-tag 2>/dev/null || echo latest)}"
ENV_FILE="environments/${ENVIRONMENT}.env"

case "$ENVIRONMENT" in dev|qa|prod) ;; *) echo "Unknown environment: $ENVIRONMENT" >&2; exit 2 ;; esac

if [[ ! -f "$ENV_FILE" ]]; then
  cp "environments/${ENVIRONMENT}.env.example" "$ENV_FILE"
  echo "==> Created ${ENV_FILE} from the example. Review it (git-ignored, never committed)."
fi

if [[ "$ENVIRONMENT" == "prod" ]] && grep -q "SECRET_KEY=change-me" "$ENV_FILE"; then
  echo "!!  ${ENV_FILE} still has the placeholder SECRET_KEY."
  echo "    Generate one: python -c \"import secrets; print(secrets.token_hex(32))\""
  echo "    The app will refuse to start in prod until you set it (that's the point)."
fi

if ! docker image inspect "devops-poc-app:${TAG}" >/dev/null 2>&1; then
  echo "Image devops-poc-app:${TAG} not found. Run bash scripts/build.sh first." >&2
  exit 1
fi

docker network inspect devops-net >/dev/null 2>&1 || docker network create devops-net >/dev/null

echo "==> Deploying devops-poc-app:${TAG} to ${ENVIRONMENT}"
IMAGE_TAG="$TAG" APP_VERSION="${TAG%%-*}" \
  docker compose -p "devops-${ENVIRONMENT}" --env-file "$ENV_FILE" up -d --no-build

PORT="$(grep -E '^HOST_PORT=' "$ENV_FILE" | cut -d= -f2)"
bash scripts/smoke_test.sh "http://localhost:${PORT}"
