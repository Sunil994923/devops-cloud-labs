#!/usr/bin/env bash
# =============================================================================
# deploy_local.sh - "basic deployment automation" called by the Jenkinsfile.
# Replaces the running app container with the given image on the Docker host.
#
#   ./scripts/deploy_local.sh jenkins-demo-app:12-a1b2c3d
# =============================================================================
set -euo pipefail

IMAGE="${1:?Usage: $0 <image:tag>}"
NAME="${APP_NAME:-jenkins-demo-app}"
PORT="${APP_PORT:-5001}"

PREVIOUS="$(docker inspect --format '{{.Config.Image}}' "$NAME" 2>/dev/null | head -1 || true)"
echo "==> Deploying ${IMAGE} as container '${NAME}' on port ${PORT} (previous: ${PREVIOUS:-none})"

docker rm -f "$NAME" >/dev/null 2>&1 || true
docker run -d --name "$NAME" -p "${PORT}:5000" --restart unless-stopped "$IMAGE"

echo "==> Deployed. Running containers:"
docker ps --filter "name=${NAME}" --format '    {{.Names}}  {{.Image}}  {{.Status}}'
