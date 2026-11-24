#!/usr/bin/env bash
# health_check.sh <url> - poll a health endpoint; exit 0 when it returns HTTP 2xx.
set -uo pipefail
URL="${1:?Usage: $0 <health-url>}"
RETRIES="${RETRIES:-20}"
for i in $(seq 1 "$RETRIES"); do
  if curl -fsS -m 2 "$URL" >/dev/null 2>&1; then
    echo "==> Healthy: ${URL} (attempt ${i})"
    exit 0
  fi
  echo "    waiting for ${URL} (${i}/${RETRIES})"
  sleep 2
done
echo "==> UNHEALTHY: ${URL}"
exit 1
