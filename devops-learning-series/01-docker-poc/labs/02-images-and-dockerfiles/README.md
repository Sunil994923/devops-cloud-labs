# Lab 02 – Images, Dockerfiles & Image Layers

**Level:** Beginner · **Time:** ~45 min · **Files:** [`app/Dockerfile.basic`](../../app/Dockerfile.basic), [`app/Dockerfile`](../../app/Dockerfile), [`app/.dockerignore`](../../app/.dockerignore)

## Learning objectives
- Write a Dockerfile and explain every instruction.
- Understand image **layers** and the **build cache**.
- Optimize an image for size, speed and security.

---

## 1. What is an image / a Dockerfile?
- **Image** – a read-only, versioned package: a stack of filesystem **layers** + metadata (default command, env vars, exposed ports).
- **Dockerfile** – a text recipe that tells `docker build` how to create the image, one instruction at a time.

## 2. Why?
The Dockerfile is **infrastructure as code** for your runtime: reviewed in Git, rebuilt identically by CI, no hand-configured servers.

## 3. How it works internally – layers
Each instruction that changes the filesystem (`FROM`, `RUN`, `COPY`, `ADD`) creates a new **layer** (a tarball of changed files). Layers are stacked using a union filesystem (overlay2). When a container starts, Docker adds a thin **writable layer** on top.

```mermaid
flowchart BT
    L1["Layer 1: python:3.12-slim (Debian + Python)"] --> L2["Layer 2: COPY requirements.txt"]
    L2 --> L3["Layer 3: RUN pip install"]
    L3 --> L4["Layer 4: RUN useradd"]
    L4 --> L5["Layer 5: COPY app.py"]
    L5 --> W["Container writable layer (deleted with the container)"]
```

**Build cache rule:** Docker reuses a cached layer if the instruction **and everything before it** is unchanged (for `COPY`, the file checksums must match). The first changed layer and **all layers after it** are rebuilt.
➡️ Put things that change rarely (dependencies) **before** things that change often (source code).

### Key instructions
| Instruction | Purpose |
|---|---|
| `FROM image:tag` | Base image. Always pin a tag – never rely on `latest` |
| `WORKDIR /app` | Sets (and creates) the working directory |
| `COPY src dest` | Copies files from the build context into the image |
| `RUN cmd` | Executes a command at **build** time, creates a layer |
| `ENV KEY=value` | Environment variable available at build and run time |
| `ARG NAME=default` | Build-time variable (`--build-arg`), not in the running container |
| `EXPOSE 5000` | Documents the port (does **not** publish it) |
| `USER appuser` | Run subsequent instructions/the container as a non-root user |
| `HEALTHCHECK` | Command Docker runs periodically to mark the container healthy/unhealthy |
| `CMD [...]` | Default command when the container starts (overridable) |
| `ENTRYPOINT [...]` | Fixed executable; `CMD` becomes its default arguments |

**Exec form vs shell form:** `CMD ["gunicorn", "app:app"]` (exec) makes gunicorn **PID 1**, so it receives `SIGTERM` on `docker stop`. `CMD gunicorn app:app` (shell) wraps it in `/bin/sh -c`, which may not forward signals → 10-second forced kill.

**Build context & `.dockerignore`:** `docker build .` sends the folder `.` to the daemon. `.dockerignore` excludes junk (`.git`, `venv`, `.env`) → faster builds and no secrets leaking into images.

## 4. Real-world usage
Every containerized service has a Dockerfile in its repo; CI builds it on every commit (see Repo 4 of this learning series).

---

## 5. Hands-on (run from the `app/` folder)

### Step 1 – Build the naive image
```bash
cd app
docker build -f Dockerfile.basic -t docker-poc:basic .
```
### Step 2 – Build the optimized image
```bash
docker build -t docker-poc:1.0 .
```
### Step 3 – Compare sizes
```bash
docker images docker-poc
```
**Expected** (approximate):
```
REPOSITORY   TAG     SIZE
docker-poc   1.0     ~190MB
docker-poc   basic   ~1.6GB
```

### Step 4 – Inspect the layers
```bash
docker history docker-poc:1.0
docker inspect docker-poc:1.0 --format '{{json .Config}}'
```
`history` lists each layer, the instruction that created it and its size.

### Step 5 – Watch the build cache work
1. Edit `app.py` – e.g. change `"Hello from Docker!"` to `"Hello from Docker v1.1!"`.
2. Rebuild both images and compare:
```bash
docker build -t docker-poc:1.0 .                  # pip layer shows CACHED -> seconds
docker build -f Dockerfile.basic -t docker-poc:basic .   # pip install runs AGAIN
```
This is the single most important Dockerfile optimization. Revert your change afterwards.

### Step 6 – Run and verify the image
```bash
docker run -d --name web -p 5000:5000 docker-poc:1.0
curl http://localhost:5000/
docker exec web whoami          # -> appuser   (not root)
docker ps                       # STATUS shows "(healthy)" after ~15 s
docker rm -f web
```
> Windows PowerShell: use `curl.exe` (plain `curl` is an alias for `Invoke-WebRequest`) or open the URL in a browser.

---

## 6. Verification checklist
- [ ] Optimized image is much smaller than the basic one.
- [ ] Rebuilding after a code change reuses the cached pip layer.
- [ ] `docker exec web whoami` prints `appuser`.

## 7. Common errors
| Error | Cause | Fix |
|---|---|---|
| `COPY failed: file not found in build context` | Wrong folder or file excluded by `.dockerignore` | Run `docker build` from `app/`; check `.dockerignore` |
| `ModuleNotFoundError: No module named 'flask'` | requirements not installed / wrong WORKDIR | Check `COPY requirements.txt` + `RUN pip install` order |
| Image huge | Full base image, caches left behind | Use `-slim`, `pip --no-cache-dir`, `.dockerignore` |
| Container exits immediately | `CMD` finished or crashed | `docker logs <name>` |
| `exec format error` | Image built for another CPU arch (arm64 vs amd64) | `docker build --platform linux/amd64 ...` |

➡️ Next: [Lab 03 – Container Lifecycle](../03-container-lifecycle/README.md)
