#!/usr/bin/env bash
# =============================================================================
# build.sh - BUILD ONCE: test + build an immutable, traceable image.
#
#   ./scripts/build.sh
#
# Produces three tags for the same image:
#   devops-poc-app:<version>-<git-sha>   immutable, used for deployments
#   devops-poc-app:<version>
#   devops-poc-app:latest                convenience only
# =============================================================================
set -euo pipefail
cd "$(dirname "$0")/.."

VERSION="$(tr -d '[:space:]' < VERSION)"
GIT_SHA="$(git rev-parse --short HEAD 2>/dev/null || echo nogit)"
TAG="${VERSION}-${GIT_SHA}"
IMAGE="devops-poc-app"

echo "==> Building ${IMAGE}:${TAG} (lint + unit tests run inside the build)"
docker build \
  --build-arg APP_VERSION="${VERSION}" \
  --build-arg GIT_COMMIT="${GIT_SHA}" \
  -t "${IMAGE}:${TAG}" -t "${IMAGE}:${VERSION}" -t "${IMAGE}:latest" \
  app

echo "${TAG}" > .last-build-tag
echo "==> Built ${IMAGE}:${TAG}"
echo "    Deploy it with:  bash scripts/deploy.sh dev ${TAG}"
