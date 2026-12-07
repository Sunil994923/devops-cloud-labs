#!/usr/bin/env bash
# =============================================================================
# deploy_k8s.sh <image> - rolling update on Kubernetes.
#   Applies namespace/config/service, sets the new image on the Deployment and
#   waits for the rollout. A failing readiness probe makes `rollout status`
#   fail -> the pipeline's failure handler runs rollback_k8s.sh.
# Env: KUBECONFIG (provided by Jenkins credentials), ROLLOUT_TIMEOUT (120s)
# =============================================================================
set -euo pipefail

IMAGE="${1:?Usage: $0 <registry/image:tag>}"
NS="cicd-demo"
TIMEOUT="${ROLLOUT_TIMEOUT:-120s}"

echo "==> Cluster: $(kubectl config current-context)"
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml -f k8s/service.yaml

echo "==> Applying Deployment with image ${IMAGE}"
sed "s|IMAGE_PLACEHOLDER|${IMAGE}|" k8s/deployment.yaml | kubectl apply -f -
kubectl annotate deployment/cicd-demo-app -n "$NS" --overwrite \
  kubernetes.io/change-cause="Jenkins build ${BUILD_NUMBER:-manual}: ${IMAGE}"

echo "==> Waiting for rollout (timeout ${TIMEOUT})"
kubectl rollout status deployment/cicd-demo-app -n "$NS" --timeout="$TIMEOUT"
kubectl get pods -n "$NS" -l app=cicd-demo-app -o wide
