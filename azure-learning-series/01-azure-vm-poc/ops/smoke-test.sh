#!/usr/bin/env bash
# End-to-end check through the proxy: health -> ready -> submit job -> worker finishes it.
#
#   ./ops/smoke-test.sh                                   # http://127.0.0.1:8080
#   ./ops/smoke-test.sh http://<PUBLIC_IP>:8080           # from your PC (Git Bash)
#   CURL_EXTRA="--resolve app.example.com:443:127.0.0.1" ./ops/smoke-test.sh https://app.example.com
set -euo pipefail

BASE_URL="${1:-http://127.0.0.1:8080}"
BASE_URL="${BASE_URL%/}"
TIMEOUT="${SMOKE_TIMEOUT:-60}"
EXTRA=()
if [[ -n "${CURL_EXTRA:-}" ]]; then
  read -r -a EXTRA <<< "$CURL_EXTRA"
fi

pass() { printf '  \033[32mPASS\033[0m %s\n' "$1"; }
fail() { printf '  \033[31mFAIL\033[0m %s\n' "$1" >&2; exit 1; }
get()  { curl -fsS --max-time 10 "${EXTRA[@]}" "$@"; }

echo "Smoke test against $BASE_URL"

if get "$BASE_URL/health" | grep -q '"status":"ok"'; then pass "GET /health"; else fail "GET /health"; fi
if get "$BASE_URL/ready" | grep -q '"status":"ready"'; then pass "GET /ready (database + queue)"; else fail "GET /ready"; fi

response="$(get -X POST -F "submitted_by=smoke-test" -F "text=smoke test $(date -u +%FT%TZ)" "$BASE_URL/api/jobs")" \
  || fail "POST /api/jobs"
job_id="$(printf '%s' "$response" | grep -oE '"id":"[0-9a-f]{32}"' | head -n 1 | cut -d'"' -f4 || true)"
if [[ -n "$job_id" ]]; then pass "POST /api/jobs -> 202, job $job_id"; else fail "no job id in: $response"; fi

deadline=$((SECONDS + TIMEOUT))
status=""
while (( SECONDS < deadline )); do
  status="$(get "$BASE_URL/api/jobs/$job_id" | grep -oE '"status":"[a-z]+"' | head -n 1 | cut -d'"' -f4 || true)"
  [[ "$status" == "done" || "$status" == "failed" ]] && break
  sleep 2
done
if [[ "$status" == "done" ]]; then
  pass "worker processed job (status=done)"
else
  fail "job status '$status' after ${TIMEOUT}s - is the worker running? ./ops/compose.sh logs worker"
fi

echo "All checks passed."
