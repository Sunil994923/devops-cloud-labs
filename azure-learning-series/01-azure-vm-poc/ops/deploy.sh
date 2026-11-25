#!/usr/bin/env bash
# Build and (re)start the whole stack on this machine, then run the smoke test.
# Run on the VM from the POC folder:   ./ops/deploy.sh
#   SERVICES="web worker" ./ops/deploy.sh   # rebuild/restart only some services
set -euo pipefail

POC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$POC_DIR"
ENV_FILE="${ENV_FILE:-$POC_DIR/.env}"
[[ -f "$ENV_FILE" ]] || { echo "ERROR: $ENV_FILE missing. cp .env.example .env and edit it." >&2; exit 1; }

env_value() { grep -E "^$1=" "$ENV_FILE" | tail -n 1 | cut -d= -f2- | tr -d '\r' || true; }

if grep -qE '^(POSTGRES_PASSWORD|REDIS_PASSWORD)=change-me' "$ENV_FILE" && [[ "${ALLOW_DEFAULT_SECRETS:-0}" != "1" ]]; then
  echo "ERROR: replace the change-me passwords in $ENV_FILE (openssl rand -hex 24)." >&2
  echo "       Local throwaway run only: ALLOW_DEFAULT_SECRETS=1 ./ops/deploy.sh" >&2
  exit 1
fi

services=()
if [[ -n "${SERVICES:-}" ]]; then
  read -r -a services <<< "$SERVICES"
fi

echo "==> Building images"
./ops/compose.sh build "${services[@]}"
echo "==> Starting containers (waits for healthchecks)"
./ops/compose.sh up -d --remove-orphans --wait --wait-timeout 300 "${services[@]}"
./ops/compose.sh ps

mode="$(env_value PROXY_MODE)"
if [[ "${mode:-http}" == "https" ]]; then
  domain="$(env_value SITE_DOMAIN)"
  # Inside the VM: call the proxy locally but present the real hostname (SNI + certificate).
  CURL_EXTRA="--resolve $domain:443:127.0.0.1" ./ops/smoke-test.sh "https://$domain"
else
  port="$(env_value HTTP_PORT)"
  ./ops/smoke-test.sh "http://127.0.0.1:${port:-8080}"
fi

echo "$(date -u +%FT%TZ) deployed version=$(env_value APP_VERSION) mode=${mode:-http}" >> "$HOME/.azlab-deployments.log"
echo "==> Done. Deployment history: ~/.azlab-deployments.log"
echo "    Disk tip: 'docker image prune -f' removes dangling images left by rebuilds."
