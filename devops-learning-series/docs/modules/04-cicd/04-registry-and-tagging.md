# Module 04 – Container Registry & Image Tagging in the Pipeline

**Level:** Intermediate · **Time:** ~20 min

## 1. Local registry (default, free, offline)
```bash
docker compose -f infra/docker-compose.registry.yml up -d
curl http://localhost:5000/v2/_catalog
curl http://localhost:5000/v2/cicd-demo-app/tags/list
# manifest digest of a tag (what "immutable" means):
curl -sI -H "Accept: application/vnd.docker.distribution.manifest.v2+json" \
  http://localhost:5000/v2/cicd-demo-app/manifests/latest | grep -i docker-content-digest
```
`registry:2` is the open-source reference implementation of the OCI Distribution spec – the same API that Docker Hub, GHCR, ECR, ACR and Harbor speak.

## 2. Docker Hub (optional)
1. Free account → **Account settings → Personal access tokens → Generate** (Read & Write).
2. Jenkins credential **Username with password**, ID `registry-credentials` (username + token).
3. **Build with Parameters** → `REGISTRY = docker.io/<your-username>`.
4. Console shows `docker login ... Login Succeeded`, three pushes, `docker logout`.
5. Check `https://hub.docker.com/r/<user>/cicd-demo-app/tags`.

> 💰 New Docker Hub repositories are **public** by default – switch the repository to private in Docker Hub if you prefer (the free plan includes a limited number of private repos). No payment is needed for this lab.

## 3. Tagging strategy
```mermaid
flowchart LR
    B["Build #2 of commit 3fce1da"] --> T1["1.0.0-2-3fce1da<br/>immutable → deploy & rollback"]
    B --> T2["sha-3fce1da<br/>commit lookup"]
    B --> T3["latest<br/>convenience"]
```
- **Bump the version:** edit [`VERSION`](../../../04-cicd-poc/VERSION) (SemVer) in a PR → tags become `1.1.0-<build>-<sha>`.
- **Traceability chain:** running container → `GET /` (version, git_commit, build) → Jenkins build #N → commit → PR → issue.

## 4. Housekeeping
```bash
docker images localhost:5000/cicd-demo-app      # local copies made by builds
docker image prune -f                           # dangling layers
# registry garbage collection (after deleting tags via the API)
docker exec local-registry bin/registry garbage-collect /etc/docker/registry/config.yml
```

## 5. Common errors
| Error | Fix |
|---|---|
| `connection refused` to `localhost:5000` | Start the registry (step 1); port conflict → `REGISTRY_PORT` in `.env` + use that port in the `REGISTRY` parameter |
| `denied: requested access to the resource is denied` (Docker Hub) | `REGISTRY` must be `docker.io/<your-username>`; token needs *Write* |
| `unauthorized: incorrect username or password` | Token revoked/expired → update the `registry-credentials` credential |
| `toomanyrequests` | Docker Hub rate limit – use the local registry |

➡️ Next: [Module 05 – Deployment to Docker & Kubernetes](05-deployment-docker-and-kubernetes.md)
