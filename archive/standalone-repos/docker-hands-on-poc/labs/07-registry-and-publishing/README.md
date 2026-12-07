# Lab 07 – Docker Hub, Container Registries, Tagging & Publishing

**Level:** Intermediate · **Time:** ~40 min
**Optional external service:** a **free** Docker Hub account (https://hub.docker.com). Part A (local registry) needs no account.

## Learning objectives
- Understand image names: `registry/namespace/repository:tag@digest`.
- Apply a sensible tagging strategy.
- Push/pull to a local registry and to Docker Hub securely.

---

## 1. What is a registry?
A **registry** is a server that stores and distributes images. A **repository** is a collection of versions (tags) of one image.

```
docker.io / sunil994923 / docker-poc : 1.0.0
└registry┘ └─namespace─┘ └repository┘ └tag─┘
```
- Default registry is `docker.io` (Docker Hub); default tag is `latest`.
- Other registries: GitHub Container Registry `ghcr.io`, AWS ECR, Azure ACR, Google Artifact Registry, self-hosted `registry:2`, Harbor, Nexus.

## 2. Why?
Build once → **run the identical image** on any server, in any environment. Registries are the hand-off point between CI (which builds) and deployment (which pulls).

## 3. How it works internally
- An image = **manifest** (JSON list of layers + config) + **layer blobs**, each identified by a SHA-256 **digest**.
- `push` uploads only layers the registry doesn't already have → fast pushes after the first.
- A **tag is a movable pointer** to a manifest; a **digest is immutable**. `myimg:latest` today and tomorrow may be different images; `myimg@sha256:ab12...` never changes.

```mermaid
sequenceDiagram
    participant Dev as Developer / CI
    participant Reg as Registry
    participant Srv as Server
    Dev->>Dev: docker build -t user/app:1.0.0 .
    Dev->>Reg: docker push user/app:1.0.0 (only missing layers)
    Srv->>Reg: docker pull user/app:1.0.0
    Srv->>Srv: docker run user/app:1.0.0
```

### Tagging strategy (used later in the CI/CD repo)
| Tag | Example | Purpose |
|---|---|---|
| Semantic version | `1.2.0`, `1.2`, `1` | Human-readable releases |
| Git commit SHA | `a1b2c3d` | Exact traceability to source code |
| Build number | `build-42` | Traceability to the CI run |
| `latest` | `latest` | Convenience only – **never deploy `latest` to production** |

## 4. Real-world usage
CI builds `app:<git-sha>`, pushes it, and the deployment references that exact tag – that is how you know precisely which code runs in production and how rollback works (re-deploy the previous tag).

---

## 5. Hands-on

### Part A – Local registry (no account, fully offline)
```bash
docker run -d --name registry -p 5050:5000 -v registry-data:/var/lib/registry registry:2

docker tag docker-poc:1.0 localhost:5050/docker-poc:1.0.0
docker tag docker-poc:1.0 localhost:5050/docker-poc:latest
docker push localhost:5050/docker-poc:1.0.0
docker push localhost:5050/docker-poc:latest      # "Layer already exists" -> deduplication

curl http://localhost:5050/v2/_catalog                 # {"repositories":["docker-poc"]}
curl http://localhost:5050/v2/docker-poc/tags/list     # {"name":"docker-poc","tags":["1.0.0","latest"]}

docker rmi localhost:5050/docker-poc:1.0.0
docker pull localhost:5050/docker-poc:1.0.0            # pulled back from the registry
docker images --digests localhost:5050/docker-poc
```
> Port 5050 is used because macOS sometimes reserves 5000. Docker treats `localhost` registries as trusted, so no TLS is needed.

### Part B – Docker Hub (optional, free account)
1. Create a free account at https://hub.docker.com.
2. Create an **access token**: Account Settings → Personal access tokens → *Read & Write*. Use the token instead of your password.
3. Log in (the token is read from stdin so it never appears in shell history):
```bash
export DOCKERHUB_USERNAME=your-username           # PowerShell: $env:DOCKERHUB_USERNAME="your-username"
docker login -u "$DOCKERHUB_USERNAME"             # paste the token when prompted
```
4. Tag and push:
```bash
docker tag docker-poc:1.0 $DOCKERHUB_USERNAME/docker-poc:1.0.0
docker tag docker-poc:1.0 $DOCKERHUB_USERNAME/docker-poc:latest
docker push $DOCKERHUB_USERNAME/docker-poc:1.0.0
docker push $DOCKERHUB_USERNAME/docker-poc:latest
```
5. Verify: open `https://hub.docker.com/r/<username>/docker-poc/tags`, then
```bash
docker rmi $DOCKERHUB_USERNAME/docker-poc:1.0.0
docker run --rm -d -p 5000:5000 --name fromhub $DOCKERHUB_USERNAME/docker-poc:1.0.0
curl http://localhost:5000/ && docker rm -f fromhub
docker logout
```
> 💰 **Cost:** Docker Hub's free plan includes unlimited public repositories and a small number of private repositories. Repositories you push are **public by default** – set them to private in the Hub UI if needed. No payment details are required for this lab.

### Part C – Share an image without a registry (air-gapped)
```bash
docker save docker-poc:1.0 -o docker-poc.tar     # *.tar is git-ignored
docker rmi docker-poc:1.0
docker load -i docker-poc.tar
```

### Clean up
```bash
docker rm -f registry && docker volume rm registry-data
```

---

## 6. Verification checklist
- [ ] `/v2/docker-poc/tags/list` showed both tags in the local registry.
- [ ] You can explain the difference between a tag and a digest.
- [ ] (Optional) The image is visible on Docker Hub and you logged in with a token, not a password.

## 7. Common errors
| Error | Cause | Fix |
|---|---|---|
| `denied: requested access to the resource is denied` | Not logged in, or image not prefixed with **your** username | `docker login`; tag as `<username>/docker-poc` |
| `http: server gave HTTP response to HTTPS client` | Pushing to a non-localhost registry without TLS | Use `localhost:<port>` or add it to `insecure-registries` in Docker settings (lab only) |
| `unauthorized: incorrect username or password` | Using the account password with 2FA, or an expired token | Create a new access token |
| `manifest unknown` | Tag does not exist in the registry | Check the tag list; push it first |

> 🔐 **Security:** never put tokens in Dockerfiles, compose files or Git. In CI use secret stores (Jenkins Credentials / GitHub Secrets) – see the Jenkins and CI/CD repos.

➡️ Next: [Lab 08 – Building & Deploying the App](../08-build-and-deploy/README.md)
