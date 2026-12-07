# Module 05 – Automated Deployment: Local Docker Server or Kubernetes

**Level:** Intermediate · **Time:** ~40 min

## 1. Two targets, one pipeline
| | `DEPLOY_TARGET=docker` | `DEPLOY_TARGET=kubernetes` |
|---|---|---|
| Simulates | a single VM/server running containers | a container platform (EKS/AKS/GKE) |
| Strategy | replace container (seconds of downtime) | **rolling update** (zero downtime, `maxUnavailable: 0`) |
| Previous version kept in | `.deploy/previous_image` | ReplicaSet history (`revisionHistoryLimit: 10`) |
| Bad release protection | health check → rollback script | readiness probe stops the rollout + `rollout undo` |
| URL | http://localhost:8000 | http://localhost:30090 (Docker Desktop) or `kubectl port-forward` |

## 2. Docker target – how it works
```mermaid
sequenceDiagram
    participant J as Jenkins
    participant R as Registry
    participant D as Docker host
    J->>D: docker pull localhost:5000/cicd-demo-app:1.0.0-5-abc
    D->>R: fetch layers
    J->>D: docker inspect cicd-demo-app → save previous image
    J->>D: docker rm -f cicd-demo-app ; docker run -p 8000:8000 ...new
    J->>D: health_check.sh http://host.docker.internal:8000
```

### Hands-on
```bash
# Jenkins: Build with Parameters → DEPLOY_TARGET=docker
curl http://localhost:8000/
docker ps --filter name=cicd-demo-app --format '{{.Image}} {{.Status}}'
docker inspect cicd-demo-app --format '{{index .Config.Labels "deployed-by"}}'    # jenkins
```

## 3. Kubernetes target – how it works
```mermaid
sequenceDiagram
    participant J as Jenkins (kubectl)
    participant API as kube-apiserver
    participant RS as ReplicaSets
    J->>API: apply namespace, configmap, service
    J->>API: apply deployment (image = new tag) + change-cause annotation
    API->>RS: create new ReplicaSet, scale up 1 Pod (maxSurge 1)
    RS-->>API: new Pod READY? (readinessProbe /ready)
    API->>RS: scale old ReplicaSet down one by one
    J->>API: kubectl rollout status --timeout=120s
    J->>J: port-forward svc :18080 → health_check.sh
```

### Prerequisites
- Docker Desktop Kubernetes enabled, `kubeconfig` credential in Jenkins ([Module 02, Step 6](02-setup.md)).
- Docker Desktop's single-node cluster can pull from `localhost:5000` because the registry runs on the same Docker host.
- **kind instead?** Create it with a registry mirror or load images manually: `kind load docker-image localhost:5000/cicd-demo-app:<tag>`; use `kubectl port-forward` instead of NodePort 30090.

### Hands-on
```bash
# Jenkins: Build with Parameters → DEPLOY_TARGET=kubernetes
kubectl get all -n cicd-demo
kubectl rollout history deployment/cicd-demo-app -n cicd-demo
# REVISION  CHANGE-CAUSE
# 1         Jenkins build 6: localhost:5000/cicd-demo-app:1.0.0-6-abc1234
curl http://localhost:30090/
```
Run a second build and watch the rolling update live:
```bash
kubectl get pods -n cicd-demo -w
```
New Pods appear and become `1/1 READY` **before** old Pods terminate.

## 4. Verification
- [ ] Docker target: `curl localhost:8000/` shows the new build number.
- [ ] Kubernetes target: `rollout history` lists one revision per Jenkins build with its image.
- [ ] Requests kept working during a Kubernetes rolling update (try a `while true; do curl -s localhost:30090/ ; sleep 0.5; done` loop).

## 5. Common errors
| Error | Fix |
|---|---|
| `ErrImagePull` for `localhost:5000/...` | Cluster can't reach the host registry (kind/minikube) → load the image or configure a registry mirror |
| `error: deployment "cicd-demo-app" exceeded its progress deadline` | New Pods never became READY → this is the bad-release path, rollback runs automatically (Module 06) |
| `Unable to connect to the server` | `kubeconfig` credential wrong / cluster stopped / missing `extra_hosts` in Repo 3 compose |
| `provided port is already allocated` (30090) | Another Service uses it → change `nodePort` |
| `Bind for 0.0.0.0:8000 failed` | Port 8000 taken → change `HOST_PORT`/`DOCKER_APP_URL` |

➡️ Next: [Module 06 – Health Checks, Failure Handling & Rollback](06-health-checks-failure-rollback.md)
