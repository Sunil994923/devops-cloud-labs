#!/usr/bin/env bash
# =============================================================================
# deploy.sh - replace the running container with a new image, verify it with a
# health check, and roll back automatically if the new version is unhealthy.
#
# Usage:   ./scripts/deploy.sh <image:tag>
# Example: ./scripts/deploy.sh docker-poc:2.0.0
#
# Tunables (environment variables):
#   CONTAINER_NAME  default docker-poc-app
#   HOST_PORT       default 5000
#   HEALTH_RETRIES  default 15   (one attempt per second)
# =============================================================================
set -euo pipefail

IMAGE="${1:?Usage: $0 <image:tag>}"
CONTAINER_NAME="${CONTAINER_NAME:-docker-poc-app}"
HOST_PORT="${HOST_PORT:-5000}"
HEALTH_RETRIES="${HEALTH_RETRIES:-15}"
HEALTH_URL="http://localhost:${HOST_PORT}/health"
VOLUME="app-data"

log() { echo "==> $*"; }

run_container() {
  docker run -d \
    --name "$CONTAINER_NAME" \
    -p "${HOST_PORT}:5000" \
    -v "${VOLUME}:/data" \
    --restart unless-stopped \
    "$1" >/dev/null
}

health_check() {
  log "Waiting for ${HEALTH_URL} ..."
  for i in $(seq 1 "$HEALTH_RETRIES"); do
    if curl -fsS -m 2 "$HEALTH_URL" >/dev/null 2>&1; then
      log "Healthy after ${i} attempt(s)."
      return 0
    fi
    sleep 1
  done
  return 1
}

# 1. Remember what is running now (empty on first deployment)
PREVIOUS_IMAGE="$(docker inspect --format '{{.Config.Image}}' "$CONTAINER_NAME" 2>/dev/null || true)"
log "Deploying ${IMAGE} (previous: ${PREVIOUS_IMAGE:-none})"

# 2. Replace the container
docker rm -f "$CONTAINER_NAME" >/dev/null 2>&1 || true
run_container "$IMAGE"

# 3. Verify, 4. roll back on failure
if health_check; then
  log "Deployment of ${IMAGE} succeeded."
  exit 0
fi

log "Health check FAILED for ${IMAGE}"
docker logs --tail 20 "$CONTAINER_NAME" 2>&1 | sed 's/^/    | /' || true

if [[ -n "$PREVIOUS_IMAGE" ]]; then
  log "Rolling back to ${PREVIOUS_IMAGE}"
  docker rm -f "$CONTAINER_NAME" >/dev/null
  run_container "$PREVIOUS_IMAGE"
  health_check && log "Rollback complete." || log "Rollback ALSO failed - manual action needed!"
else
  log "No previous version to roll back to."
fi
exit 1
