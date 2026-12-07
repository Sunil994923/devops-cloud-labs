#!/usr/bin/env bash
# =============================================================================
# smoke_test.sh - quick post-deployment verification.
#   ./scripts/smoke_test.sh http://localhost:8001
# Exit code 0 = healthy, 1 = failed (CI/CD pipelines use the exit code).
# =============================================================================
set -uo pipefail
BASE_URL="${1:?Usage: $0 <base-url>}"
RETRIES="${RETRIES:-20}"

echo "==> Smoke testing ${BASE_URL}"
for i in $(seq 1 "$RETRIES"); do
  if curl -fsS -m 2 "${BASE_URL}/health" >/dev/null 2>&1; then
    break
  fi
  [[ "$i" == "$RETRIES" ]] && { echo "FAIL: /health never became healthy"; exit 1; }
  sleep 1
done

fail=0
check() {  # check <path> <expected-http-code>
  code="$(curl -s -o /dev/null -w '%{http_code}' -m 5 "${BASE_URL}$1")"
  if [[ "$code" == "$2" ]]; then echo "  PASS  $1 -> $code"; else echo "  FAIL  $1 -> $code (expected $2)"; fail=1; fi
}
check /health 200
check /ready 200
check /api/tasks 200
check /metrics 200
curl -s -m 5 "${BASE_URL}/" ; echo

[[ "$fail" == 0 ]] && echo "==> Smoke test PASSED" || echo "==> Smoke test FAILED"
exit "$fail"
