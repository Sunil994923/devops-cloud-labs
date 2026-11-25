#!/usr/bin/env bash
# One-screen health summary of the VM and the stack.
set -uo pipefail
POC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

section() { printf '\n\033[1m== %s ==\033[0m\n' "$1"; }

section "Host"
uptime
free -m 2>/dev/null || true
df -h / | tail -n 1

section "Containers"
"$POC_DIR/ops/compose.sh" ps --format 'table {{.Service}}\t{{.Status}}\t{{.Ports}}'

section "Resource usage"
docker stats --no-stream --format 'table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.MemPerc}}'

section "Docker disk usage"
docker system df

section "Recent errors (last 15 min)"
"$POC_DIR/ops/compose.sh" logs --since 15m --no-color 2>/dev/null \
  | grep -iE '"level": ?"(ERROR|CRITICAL)"|traceback|exception' | tail -n 10 || echo "none"
