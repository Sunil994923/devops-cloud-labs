#!/usr/bin/env bash
# Generate some traffic (incl. errors and slow calls) so the dashboards have data.
#   ./monitoring/generate_traffic.sh http://localhost:8001 60
BASE_URL="${1:-http://localhost:8001}"
SECONDS_TO_RUN="${2:-60}"
end=$((SECONDS + SECONDS_TO_RUN))
echo "Sending traffic to ${BASE_URL} for ${SECONDS_TO_RUN}s (Ctrl+C to stop)"
while (( SECONDS < end )); do
  curl -s -o /dev/null "${BASE_URL}/"
  curl -s -o /dev/null "${BASE_URL}/api/tasks"
  curl -s -o /dev/null -X POST -H "Content-Type: application/json" -d '{"title":"load"}' "${BASE_URL}/api/tasks"
  (( RANDOM % 5 == 0 )) && curl -s -o /dev/null "${BASE_URL}/api/simulate/error"
  (( RANDOM % 10 == 0 )) && curl -s -o /dev/null "${BASE_URL}/api/simulate/slow?seconds=1.5"
  sleep 0.2
done
echo "done"
