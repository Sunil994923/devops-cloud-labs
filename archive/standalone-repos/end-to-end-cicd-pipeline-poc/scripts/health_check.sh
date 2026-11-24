#!/usr/bin/env bash
# =============================================================================
# health_check.sh <base-url> - post-deployment verification.
#   1. /health must return 200 within RETRIES x 3 s
#   2. smoke tests on real endpoints
#   3. the running version must be the one we just deployed (EXPECTED_VERSION)
# Exit 0 = healthy, 1 = unhealthy (pipeline then rolls back).
# =============================================================================
set -uo pipefail
BASE_URL="${1:?Usage: $0 <base-url>}"
RETRIES="${RETRIES:-15}"
EXPECTED_VERSION="${EXPECTED_VERSION:-}"

echo "==> Health check ${BASE_URL}/health (max ${RETRIES} attempts)"
ok=0
for i in $(seq 1 "$RETRIES"); do
  code="$(curl -s -o /dev/null -w '%{http_code}' -m 3 "${BASE_URL}/health" || true)"
  if [[ "$code" == "200" ]]; then ok=1; echo "    attempt ${i}: 200 OK"; break; fi
  echo "    attempt ${i}: HTTP ${code:-000}"
  sleep 3
done
[[ "$ok" == 1 ]] || { echo "==> FAILED: /health never returned 200"; exit 1; }

echo "==> Smoke tests"
fail=0
check() {
  local path="$1" expected="$2"
  local code
  code="$(curl -s -o /dev/null -w '%{http_code}' -m 5 "${BASE_URL}${path}")"
  if [[ "$code" == "$expected" ]]; then
    echo "    PASS ${path} -> ${code}"
  else
    echo "    FAIL ${path} -> ${code} (expected ${expected})"; fail=1
  fi
}
check /ready 200
check /api/items 200
check /api/items/1 200
check /api/items/999 404
check /metrics 200

if [[ -n "$EXPECTED_VERSION" ]]; then
  running="$(curl -s -m 5 "${BASE_URL}/" \
    | python3 -c 'import json,sys; print(json.load(sys.stdin).get("version",""))' 2>/dev/null || true)"
  if [[ "$running" == "$EXPECTED_VERSION" ]]; then
    echo "    PASS running version = ${running}"
  else
    echo "    FAIL running version '${running}' != expected '${EXPECTED_VERSION}'"; fail=1
  fi
fi

[[ "$fail" == 0 ]] && echo "==> HEALTHY" || echo "==> FAILED smoke tests"
exit "$fail"
