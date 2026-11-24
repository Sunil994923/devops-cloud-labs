#!/usr/bin/env bash
# =============================================================================
# deploy_docker.sh <image> - deploy to the local Docker "server".
#   1. pull the image FROM THE REGISTRY (proves the published artifact is used)
#   2. save the currently running image to .deploy/previous_image (for rollback)
#   3. replace the container
# Env: CONTAINER_NAME (cicd-demo-app), HOST_PORT (8000)
# =============================================================================
set -euo pipefail

IMAGE="${1:?Usage: $0 <registry/image:tag>}"
NAME="${CONTAINER_NAME:-cicd-demo-app}"
PORT="${HOST_PORT:-8000}"
STATE_DIR=".deploy"
mkdir -p "$STATE_DIR"

echo "==> Pulling ${IMAGE} from the registry"
docker pull "$IMAGE"

PREVIOUS="$(docker inspect --format '{{.Config.Image}}' "$NAME" 2>/dev/null | head -1 || true)"
echo "${PREVIOUS}" > "${STATE_DIR}/previous_image"
echo "==> Previous image: ${PREVIOUS:-<none - first deployment>}"

echo "==> Starting ${NAME} from ${IMAGE} on port ${PORT}"
docker rm -f "$NAME" >/dev/null 2>&1 || true
docker run -d \
  --name "$NAME" \
  -p "${PORT}:8000" \
  -e APP_ENV=docker \
  --restart unless-stopped \
  --label "deployed-by=jenkins" \
  "$IMAGE" >/dev/null

echo "${IMAGE}" > "${STATE_DIR}/current_image"
echo "==> Container started"
