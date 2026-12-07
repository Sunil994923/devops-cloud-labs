#!/usr/bin/env bash
# =============================================================================
# rollback_docker.sh [image] - restore the previous version.
#   Without an argument it uses .deploy/previous_image written by deploy_docker.sh.
# Exit codes: 0 rolled back, 2 nothing to roll back to, 1 rollback failed.
# =============================================================================
set -euo pipefail

NAME="${CONTAINER_NAME:-cicd-demo-app}"
PORT="${HOST_PORT:-8000}"
TARGET="${1:-$(cat .deploy/previous_image 2>/dev/null || true)}"

if [[ -z "$TARGET" ]]; then
  echo "!! No previous image recorded - first deployment, nothing to roll back to."
  echo "   Removing the failed container so no broken version keeps running."
  docker rm -f "$NAME" >/dev/null 2>&1 || true
  exit 2
fi

echo "==> ROLLBACK: restoring ${TARGET}"
docker logs --tail 20 "$NAME" > .deploy/failed_container.log 2>&1 || true
docker rm -f "$NAME" >/dev/null 2>&1 || true
docker run -d --name "$NAME" -p "${PORT}:8000" -e APP_ENV=docker \
  --restart unless-stopped --label "deployed-by=jenkins-rollback" "$TARGET" >/dev/null
echo "==> Rollback container started"
