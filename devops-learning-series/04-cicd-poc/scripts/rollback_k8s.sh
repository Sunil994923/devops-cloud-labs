#!/usr/bin/env bash
# =============================================================================
# rollback_k8s.sh [revision] - undo the last rollout (or go to a given revision).
# Kubernetes keeps old ReplicaSets (revisionHistoryLimit), so rollback is instant.
# =============================================================================
set -euo pipefail
NS="cicd-demo"
REVISION="${1:-}"

echo "==> Rollout history before rollback:"
kubectl rollout history deployment/cicd-demo-app -n "$NS" || true

kubectl describe pods -n "$NS" -l app=cicd-demo-app > .deploy-k8s-failure.txt 2>&1 || true

if [[ -n "$REVISION" ]]; then
  kubectl rollout undo deployment/cicd-demo-app -n "$NS" --to-revision="$REVISION"
else
  kubectl rollout undo deployment/cicd-demo-app -n "$NS"
fi
kubectl rollout status deployment/cicd-demo-app -n "$NS" --timeout=120s
echo "==> Rolled back. Now running:"
kubectl get deployment cicd-demo-app -n "$NS" -o jsonpath='{.spec.template.spec.containers[0].image}{"\n"}'
