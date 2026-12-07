# Module 08 – Kubernetes Fundamentals: Clusters, Nodes, Pods, Deployments & Services

**Level:** Intermediate · **Time:** ~90 min · **Files:** [`k8s/base/`](../../../02-devops-poc/k8s/base), [`k8s/overlays/`](../../../02-devops-poc/k8s/overlays)

## Learning objectives
- Explain the Kubernetes architecture (control plane, nodes) and its core objects.
- Deploy the app to dev, qa and prod namespaces with Kustomize.
- Scale, self-heal, roll out, roll back, and debug Pods.

---

## 1. What is Kubernetes?
An open-source **container orchestrator**: you declare *"I want 3 replicas of this image, reachable on port 80"* and Kubernetes makes it so – on one machine or a thousand – and **keeps it that way** (restarts crashed containers, replaces failed nodes, rolls out new versions).

## 2. Why? (Docker Compose vs Kubernetes)
| Need | Docker / Compose | Kubernetes |
|---|---|---|
| Run containers on **one** host | ✅ | ✅ |
| Spread across **many** hosts | ❌ | ✅ scheduler |
| Self-healing | restart policy only | ✅ replaces Pods/nodes, health probes |
| Zero-downtime rolling updates + rollback | manual scripts | ✅ built-in |
| Service discovery & load balancing | per host | ✅ cluster-wide |
| Autoscaling | ❌ | ✅ HPA |

## 3. How it works internally
```mermaid
flowchart TB
    U["kubectl apply -k ..."] -->|REST| API
    subgraph CP["Control plane"]
        API["kube-apiserver<br/>(front door, validates)"] --> ETCD[("etcd<br/>cluster state")]
        SCH["kube-scheduler<br/>picks a node for each Pod"] --> API
        CM["controller-manager<br/>reconciliation loops<br/>(Deployment → ReplicaSet → Pods)"] --> API
    end
    subgraph N1["Worker node"]
        KL["kubelet<br/>runs Pods, probes"] --> CR["container runtime<br/>(containerd)"]
        KP["kube-proxy<br/>Service routing"]
        P1["Pod"] & P2["Pod"]
    end
    API <--> KL
```
**Reconciliation loop:** controllers constantly compare *desired state* (your YAML in etcd) with *actual state* and act on the difference. Delete a Pod → the ReplicaSet controller sees 2 of 3 → creates a new one.

### Core objects
| Object | What it is | In this repo |
|---|---|---|
| **Cluster** | Control plane + nodes | Docker Desktop's single-node cluster or kind |
| **Node** | A machine (VM/physical) that runs Pods | `docker-desktop` / `kind-control-plane` |
| **Namespace** | Virtual cluster for isolation | `devops-dev`, `devops-qa`, `devops-prod` |
| **Pod** | Smallest unit: 1+ containers sharing network/storage, ephemeral | created by the Deployment |
| **ReplicaSet** | Keeps N identical Pods running | created by the Deployment |
| **Deployment** | Declarative updates for Pods (rolling update, rollback) | [`deployment.yaml`](../../../02-devops-poc/k8s/base/deployment.yaml) |
| **Service** | Stable IP/DNS + load balancing to ready Pods | [`service.yaml`](../../../02-devops-poc/k8s/base/service.yaml) (NodePort) |
| **ConfigMap / Secret** | Configuration / sensitive configuration | [`configmap.yaml`](../../../02-devops-poc/k8s/base/configmap.yaml); Secret created with kubectl |
| **Probes** | liveness (restart) / readiness (receive traffic?) | `/health`, `/ready` |

### Service types
| Type | Reachable from | Use |
|---|---|---|
| `ClusterIP` (default) | Inside the cluster | Internal services |
| `NodePort` | `<node-ip>:30000-32767` | Local labs (used here: 30081/30082/30083) |
| `LoadBalancer` | Cloud load balancer IP | Production in the cloud (💰 costs money in the cloud) |
| Ingress (object) | HTTP routing by host/path | Production web apps |

### Kustomize layout
```
k8s/base/           shared Deployment, Service, ConfigMap
k8s/overlays/dev    namespace devops-dev,  1 replica, DEBUG, flags on,  NodePort 30081
k8s/overlays/qa     namespace devops-qa,   2 replicas,                  NodePort 30082
k8s/overlays/prod   namespace devops-prod, 3 replicas, WARNING,        NodePort 30083
```

## 4. Real-world usage
Managed Kubernetes (EKS, AKS, GKE, OpenShift) runs most modern microservice platforms. The objects and `kubectl` commands you learn locally are identical there.

---

## 5. Hands-on

### Step 0 – Get a free local cluster (choose one)
| Option | How | Notes |
|---|---|---|
| **Docker Desktop Kubernetes** (simplest) | Settings → Kubernetes → *Enable Kubernetes* → Apply | Single node; uses ~1–2 GB extra RAM. Locally built images are usable directly (kubeadm mode) |
| **kind** (Kubernetes in Docker) | `winget install Kubernetes.kind` → `kind create cluster --name devops` | Load images with `kind load docker-image devops-poc-app:1.0.0 --name devops`. NodePorts need `extraPortMappings` – or use `kubectl port-forward` |
| minikube | https://minikube.sigs.k8s.io | `minikube image load devops-poc-app:1.0.0` |

```bash
kubectl version
kubectl cluster-info
kubectl get nodes -o wide          # STATUS Ready
```

### Step 1 – Build the image the manifests use
```bash
docker build -t devops-poc-app:1.0.0 --build-arg APP_VERSION=1.0.0 app
```

### Step 2 – Preview, then deploy dev
```bash
kubectl kustomize k8s/overlays/dev            # rendered YAML - read it!
kubectl apply -k k8s/overlays/dev
kubectl get all -n devops-dev
```
**Expected:**
```
NAME                                  READY   STATUS    RESTARTS   AGE
pod/devops-poc-app-7c9d8f6b5d-x2x4k   1/1     Running   0          20s
NAME                     TYPE       CLUSTER-IP     PORT(S)        AGE
service/devops-poc-app   NodePort   10.96.120.15   80:30081/TCP   20s
NAME                             READY   UP-TO-DATE   AVAILABLE
deployment.apps/devops-poc-app   1/1     1            1
```
```bash
curl http://localhost:30081/                  # Docker Desktop
# kind/minikube:  kubectl port-forward -n devops-dev svc/devops-poc-app 8081:80  ->  curl localhost:8081/
```

### Step 3 – Inspect & debug Pods
```bash
kubectl get pods -n devops-dev -o wide
kubectl describe pod -n devops-dev -l app=devops-poc-app      # events, probes, image, node
kubectl logs -n devops-dev -l app=devops-poc-app --tail 5
kubectl exec -it -n devops-dev deploy/devops-poc-app -- sh -c "printenv | grep APP_"
kubectl get endpoints -n devops-dev devops-poc-app             # Pod IPs behind the Service
```

### Step 4 – Self-healing & scaling
```bash
kubectl delete pod -n devops-dev -l app=devops-poc-app
kubectl get pods -n devops-dev -w                 # a new Pod appears immediately (Ctrl+C)
kubectl scale deployment devops-poc-app -n devops-dev --replicas=3
for i in 1 2 3 4 5 6; do curl -s localhost:30081/ ; echo; done   # different "hostname" values
```

### Step 5 – Readiness in action
```bash
kubectl port-forward -n devops-dev deploy/devops-poc-app 9999:5000 &   # talks to ONE pod
curl -X POST localhost:9999/api/simulate/not-ready
kubectl get pods -n devops-dev           # that pod shows READY 0/1 - but is NOT restarted
kubectl get endpoints -n devops-dev devops-poc-app     # its IP disappeared from the Service
curl -X POST localhost:9999/api/simulate/not-ready      # back to ready
kill %1
```

### Step 6 – Rolling update & rollback
```bash
docker build -t devops-poc-app:1.1.0 --build-arg APP_VERSION=1.1.0 app
kubectl set image deployment/devops-poc-app app=devops-poc-app:1.1.0 -n devops-dev
kubectl rollout status deployment/devops-poc-app -n devops-dev
curl -s localhost:30081/                               # "version":"1.1.0"
kubectl rollout history deployment/devops-poc-app -n devops-dev

# a bad release: image that doesn't exist
kubectl set image deployment/devops-poc-app app=devops-poc-app:9.9.9 -n devops-dev
kubectl get pods -n devops-dev          # new Pod: ErrImagePull/ImagePullBackOff; old Pods still serve (maxUnavailable: 0)
kubectl rollout undo deployment/devops-poc-app -n devops-dev
kubectl rollout status deployment/devops-poc-app -n devops-dev
```

### Step 7 – qa and prod (with a Secret)
```bash
kubectl apply -k k8s/overlays/qa
kubectl apply -k k8s/overlays/prod
kubectl get pods -n devops-prod           # CrashLoopBackOff!  -> why?
kubectl logs -n devops-prod -l app=devops-poc-app --tail 3
# ConfigError: SECRET_KEY must be set ... in prod
kubectl create secret generic devops-poc-secrets -n devops-prod \
  --from-literal=SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
kubectl rollout restart deployment/devops-poc-app -n devops-prod
kubectl get pods -n devops-prod           # 3/3 Running
curl -s localhost:30083/
```
> Secrets are only **base64-encoded**, not encrypted: `kubectl get secret devops-poc-secrets -n devops-prod -o jsonpath='{.data.SECRET_KEY}' | base64 -d`. Production clusters enable encryption at rest and use RBAC, External Secrets/Vault or Sealed Secrets.

### Step 8 – Clean up
```bash
kubectl delete -k k8s/overlays/dev
kubectl delete -k k8s/overlays/qa
kubectl delete -k k8s/overlays/prod
kubectl delete namespace devops-prod --ignore-not-found    # also removes the Secret
```

---

## 6. Verification
- [ ] A deleted Pod was recreated automatically.
- [ ] Scaling to 3 replicas load-balanced requests.
- [ ] A not-ready Pod left the Service endpoints without being restarted.
- [ ] A broken rollout was undone with `kubectl rollout undo`.
- [ ] Prod failed without the Secret and recovered after creating it.

## 7. Common errors
| Status / error | Meaning | Fix |
|---|---|---|
| `ErrImagePull` / `ImagePullBackOff` | Image not found by the node | Build the tag; kind/minikube: load the image into the cluster; check spelling |
| `CrashLoopBackOff` | Container starts and crashes repeatedly | `kubectl logs <pod> --previous`; usually config/secret |
| `Pending` | No node can fit the Pod | `kubectl describe pod` → Events (insufficient cpu/memory) |
| `CreateContainerConfigError` | Missing ConfigMap/Secret key referenced without `optional: true` | Create it; check names |
| `container has runAsNonRoot and image has non-numeric user` | kubelet can't verify non-root | `runAsUser: 1000` (already set) |
| `provided port is already allocated` (NodePort) | Another Service uses that nodePort | Change it in the overlay |
| `The connection to the server localhost:6443 was refused` | Cluster not running / wrong context | Start the cluster; `kubectl config get-contexts` / `use-context` |
| Readiness probe failing → `0/1 READY` | App not ready or wrong probe path/port | `kubectl describe pod` → Events |

🎓 **Repository complete.** Review [interview-questions.md](interview-questions.md), then continue with **Repo 3 – `jenkins-github-integration-poc`**.
