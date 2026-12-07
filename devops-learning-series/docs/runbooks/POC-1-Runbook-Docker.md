# POC 1 · Docker hands-on runbook

> Step-by-step execution with the real commands, real terminal output and browser screenshots, from the first container to a deployment with automatic rollback.

**Series:** DEVOPS LEARNING SERIES · POC 1 OF 4 · HANDS-ON RUNBOOK

- **Machine:** Your Windows laptop: Docker Desktop (WSL 2) + Git Bash. No cloud VM, no firewall rules
- **Working folder:** `C:\Sunil\devops-labs\01-docker-poc`
- **Companion guide:** [POC-1-Guide-Docker.md](../guides/POC-1-Guide-Docker.md) (theory, every file explained)
- **Evidence:** Every terminal window below is real output captured on 2026-11-24 (Docker 29.9.3). IDs, hashes and times will differ on your machine


## Related documents

- **Theory guide (same POC):** [../guides/POC-1-Guide-Docker.md](../guides/POC-1-Guide-Docker.md) · [GitHub](https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/docs/guides/POC-1-Guide-Docker.md)
- **Next: POC 2:** [../runbooks/POC-2-Runbook-DevOps.md](../runbooks/POC-2-Runbook-DevOps.md) · [GitHub](https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/docs/runbooks/POC-2-Runbook-DevOps.md)
- **Series index:** [../00-Start-Here.md](../00-Start-Here.md) · [GitHub](https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/docs/00-Start-Here.md)
- **Code folder:** [../../01-docker-poc/](../../01-docker-poc/) · [GitHub](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/01-docker-poc)

## Contents

- [Project scope](#project-scope)
- [Step 1 · Verify Docker and Git](#step-1-verify-docker-and-git)
- [Step 2 · Run your first containers](#step-2-run-your-first-containers)
- [Step 3 · Create the project](#step-3-create-the-project)
- [Step 4 · Build the images](#step-4-build-the-images)
- [Step 5 · Run the container](#step-5-run-the-container)
- [Step 6 · Manage the container lifecycle](#step-6-manage-the-container-lifecycle)
- [Step 7 · Persist data with a volume](#step-7-persist-data-with-a-volume)
- [Step 8 · Connect containers with a network](#step-8-connect-containers-with-a-network)
- [Step 9 · Multi-container application with Docker Compose](#step-9-multi-container-application-with-docker-compose)
- [Step 10 · Tag and publish to a registry](#step-10-tag-and-publish-to-a-registry)
- [Step 11 · Multi-stage build: tests inside the build](#step-11-multi-stage-build-tests-inside-the-build)
- [Step 12 · Deploy, upgrade and automatic rollback](#step-12-deploy-upgrade-and-automatic-rollback)
- [Clean up and troubleshooting](#clean-up-and-troubleshooting)


# Project scope

1. Docker Engine + Docker Desktop (container runtime)
2. Git Bash (shell for all commands)
3. Python 3.12 / Flask / gunicorn (sample application)
4. Dockerfile (basic → optimized → multi-stage)
5. Docker volumes and networks
6. Docker Compose (nginx + 3 app replicas + Redis)
7. Docker Registry `registry:2` (local, free)
8. Deploy script with health check and automatic rollback

| Port | Used by |
| --- | --- |
| 5000 | The app container (`docker run -p 5000:5000`) |
| 8080 | nginx in the Compose stack |
| 5050 | Local registry |

> **NOTE:** The reference POC runs on a cloud VM and opens ports with a firewall rule. Here everything runs on `localhost`, so no VM, no firewall rule and no cost.

```text
Diagram (nodes):
  [user] Browser / curl / localhost:8080
  [nginx] nginx / reverse proxy
  [w1] web #1
  [w2] web #2
  [w3] web #3
  [redis] redis / visit counter
Edges:
  user -> nginx
  nginx -> w1
  nginx -> w2
  nginx -> w3
  w2 -> redis
```
*What you will have running at step 9.*


# Step 1 · Verify Docker and Git

- Start **Docker Desktop** and wait for *Engine running*.
- Open **Git Bash** and keep it for all steps. First, stop Git Bash from rewriting `/paths`:

```
export MSYS_NO_PATHCONV=1
```

- Check the versions:

**Terminal — Git Bash**

```text
$ docker version --format 'Client: {{.Client.Version}}   Server: {{.Server.Version}} ({{.Server.Os}}/{{.Server.Arch}})'
Client: 29.9.3   Server: 29.9.3 (linux/amd64)
$ docker compose version
Docker Compose version v5.7.0
$ git --version
git version 2.53.0.windows.1
```

> **CHECK:** Both **Client** and **Server** versions are printed. A missing Server means Docker Desktop is not running.


# Step 2 · Run your first containers

- Run `hello-world`. Docker pulls the image, creates a container, runs it and prints the explanation:

**Terminal — Git Bash**

```text
$ docker run --rm hello-world

Hello from Docker!
This message shows that your installation appears to be working correctly.

To generate this message, Docker took the following steps:
 1. The Docker client contacted the Docker daemon.
 2. The Docker daemon pulled the "hello-world" image from the Docker Hub.
    (amd64)
 3. The Docker daemon created a new container from that image which runs the
    executable that produces the output you are currently reading.
 4. The Docker daemon streamed that output to the Docker client, which sent it
    to your terminal.

To try something more ambitious, you can run an Ubuntu container with:
 $ docker run -it ubuntu bash

Share images, automate workflows, and more with a free Docker ID:
 https://hub.docker.com/

For more examples and ideas, visit:
 https://docs.docker.com/get-started/
```

- Look inside an Alpine container: its own hostname, its own process list, its own operating system:

**Terminal — Git Bash**

```text
$ docker run --rm alpine:3.20 sh -c 'hostname; echo ---; ps aux; echo ---; head -2 /etc/os-release'
f4fb847f4d12
---
PID   USER     TIME  COMMAND
    1 root      0:00 sh -c hostname; echo ---; ps aux; echo ---; head -2 /etc/os-release
    8 root      0:00 ps aux
---
NAME="Alpine Linux"
ID=alpine
```


# Step 3 · Create the project

- Create the folder and copy the project files. Either type them from the companion guide (section 5) or copy the validated copy from this monorepo:

```
mkdir -p /c/Sunil/devops-labs
cp -r /c/Sunil/my_github/devops-learning-series/01-docker-poc /c/Sunil/devops-labs/
cd /c/Sunil/devops-labs/01-docker-poc
```

**Terminal — Git Bash**

```text
$ find . -type f | sort
./.env.example
./.gitattributes
./.gitignore
./app/.dockerignore
./app/Dockerfile
./app/Dockerfile.basic
./app/Dockerfile.multistage
./app/app.py
./app/pytest.ini
./app/requirements-dev.txt
./app/requirements.txt
./app/tests/test_app.py
./compose/docker-compose.yml
./compose/nginx/nginx.conf
./scripts/deploy.sh
```

- The key file: the optimized Dockerfile:

**01-docker-poc/app/Dockerfile  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/01-docker-poc/app/Dockerfile**

```
# =============================================================================
# Lab 02/03 - the optimized single-stage Dockerfile (used by Compose in Lab 06)
# Build:  docker build -t docker-poc:1.0 .
# Run:    docker run -d -p 5000:5000 --name web docker-poc:1.0
# =============================================================================

# 1) Small, pinned base image. Pinning the tag makes builds reproducible.
FROM python:3.12-slim

# 2) Metadata (visible with `docker inspect`). OCI standard labels.
LABEL org.opencontainers.image.title="docker-hands-on-poc" \
      org.opencontainers.image.description="Sample Flask app for Docker learning labs"

# 3) Python runtime settings:
#    PYTHONDONTWRITEBYTECODE -> no .pyc files in the image
#    PYTHONUNBUFFERED        -> logs appear immediately in `docker logs`
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_VERSION=1.0.0 \
    DATA_DIR=/data \
    PORT=5000

WORKDIR /app

# 4) Copy ONLY the dependency list first. This layer (and the pip layer below)
#    is reused from cache until requirements.txt changes -> much faster rebuilds.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5) Create an unprivileged user and the data directory it owns.
RUN useradd --create-home --uid 1000 appuser \
 && mkdir -p /data && chown appuser:appuser /data

# 6) Now copy the source code (changes often -> placed last).
COPY --chown=appuser:appuser app.py .

USER appuser

# 7) Documentation only: tells readers/tools which port the app listens on.
#    Publishing still requires `-p host:container` at run time.
EXPOSE 5000

# 8) Docker marks the container healthy/unhealthy based on this command.
HEALTHCHECK --interval=15s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request as u; u.urlopen('http://127.0.0.1:5000/health', timeout=2)"

# 9) Exec form (JSON array) -> gunicorn is PID 1 and receives SIGTERM on `docker stop`.
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--access-logfile", "-", "app:app"]
```


# Step 4 · Build the images

- Build the naive image first (`Dockerfile.basic`):

```
cd app
docker build -f Dockerfile.basic -t docker-poc:basic .
```

**Terminal — Git Bash**

```text
$ docker build -f Dockerfile.basic -t docker-poc:basic . 2>&1 | grep -E '^#[0-9]+ \[|DONE|naming' | tail -12
#3 DONE 1.3s
#4 [internal] load .dockerignore
#4 DONE 0.0s
#5 [1/4] FROM docker.io/library/python:3.12@sha256:5411fa1b302c43f510324381162b5f5d0d93b9ee2af538f09d944f0d290ee3cb
#5 DONE 0.1s
#6 [internal] load build context
#6 DONE 0.0s
#7 [3/4] COPY . .
#8 [2/4] WORKDIR /app
#9 [4/4] RUN pip install -r requirements.txt
#10 naming to docker.io/library/docker-poc:basic done
#10 DONE 13.2s
```

- Build the optimized image and compare the sizes:

**Terminal — Git Bash**

```text
$ docker build -t docker-poc:1.0 . 2>&1 | grep -E '^#[0-9]+ \[|CACHED|DONE|naming' | tail -16
#4 [internal] load build context
#4 DONE 0.1s
#5 [1/6] FROM docker.io/library/python:3.12-slim@sha256:37fc60d303cb9294d3718b5b48998a0210bb1c73611c1399ef5eb7964c0536e5
#5 DONE 0.2s
#6 [2/6] WORKDIR /app
#6 CACHED
#7 [3/6] COPY requirements.txt .
#7 CACHED
#8 [4/6] RUN pip install --no-cache-dir -r requirements.txt
#8 CACHED
#9 [5/6] RUN useradd --create-home --uid 1000 appuser  && mkdir -p /data && chown appuser:appuser /data
#9 CACHED
#10 [6/6] COPY --chown=appuser:appuser app.py .
#10 CACHED
#11 naming to docker.io/library/docker-poc:1.0 done
#11 DONE 2.3s
$ docker images docker-poc
IMAGE              ID             DISK USAGE   CONTENT SIZE   EXTRA
docker-poc:1.0     f10ae7abaa08        191MB         46.2MB        
docker-poc:basic   af1c14b74ae3       1.63GB          420MB        
```

> **CHECK:** The optimized image is **191 MB** against **1.63 GB**: slim base image, no pip cache, `.dockerignore`.

- Inspect the layers: one line per Dockerfile instruction with its size:

**Terminal — Git Bash**

```text
$ docker history docker-poc:1.0 --format 'table {{.CreatedBy}}\t{{.Size}}' | cut -c1-90 | head -14
CREATED BY                                      SIZE
CMD ["gunicorn" "--bind" "0.0.0.0:5000" "--w…   0B
HEALTHCHECK {Test:[CMD-SHELL python -c "impo…   0B
EXPOSE [5000/tcp]                               0B
USER appuser                                    0B
COPY --chown=appuser:appuser app.py . # buil…   12.3kB
RUN /bin/sh -c useradd --create-home --uid 1…   73.7kB
RUN /bin/sh -c pip install --no-cache-dir -r…   10.8MB
COPY requirements.txt . # buildkit              12.3kB
WORKDIR /app                                    8.19kB
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFER…   0B
LABEL org.opencontainers.image.title=docker-…   0B
CMD ["python3"]                                 0B
RUN /bin/sh -c set -eux;  for src in idle3 p…   16.4kB
```

- Change the greeting in `app.py` and rebuild: the dependency layers come from the cache, only the last `COPY` runs again. Change it back afterwards.

**Terminal — Git Bash**

```text
$ docker build -t docker-poc:1.0 . 2>&1 | grep -E 'CACHED|COPY|RUN pip' | head -8
#6 CACHED
#7 [3/6] COPY requirements.txt .
#7 CACHED
#8 [4/6] RUN pip install --no-cache-dir -r requirements.txt
#8 CACHED
#9 CACHED
#10 [6/6] COPY --chown=appuser:appuser app.py .
#10 CACHED
```


# Step 5 · Run the container

**Terminal — Git Bash**

```text
$ docker run -d --name web -p 5000:5000 docker-poc:1.0
e335705d5aedf412d8f1ee727cfe2cd73815f435de7c65ca24c1b5907a96d377
$ sleep 20; docker ps --filter name=web --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}'
NAMES     IMAGE            STATUS                    PORTS
web       docker-poc:1.0   Up 20 seconds (healthy)   0.0.0.0:5000->5000/tcp, [::]:5000->5000/tcp
$ curl -s localhost:5000/; echo
{"hostname":"e335705d5aed","message":"Hello from Docker!","version":"1.0.0"}

$ curl -s localhost:5000/info; echo
{"data_dir":"/data","environment":"local","python_pid":8,"redis_configured":false,"version":"1.0.0"}

$ docker exec web whoami
appuser
```

- Open the same URLs in your browser:

**Screenshot** (http://localhost:5000/)

![p1_browser_root.png](../../tools/pdf-generator/captures/p1_browser_root.png)

**Screenshot** (http://localhost:5000/info)

![p1_browser_info.png](../../tools/pdf-generator/captures/p1_browser_info.png)

> **CHECK:** STATUS shows **(healthy)** (the Dockerfile `HEALTHCHECK`) and `whoami` prints **appuser** (not root).


# Step 6 · Manage the container lifecycle

- Logs, inspect, stats, pause, stop and remove:

**Terminal — Git Bash**

```text
$ docker logs --tail 3 web
172.17.0.1 - - [24/Nov/2026:08:31:29 +0000] "GET /favicon.ico HTTP/1.1" 404 207 "http://localhost:5000/" "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) HeadlessChrome/158.0.0.0 Safari/537.36 Edg/158.0.0.0"
172.17.0.1 - - [24/Nov/2026:08:31:31 +0000] "GET /info HTTP/1.1" 200 101 "-" "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) HeadlessChrome/158.0.0.0 Safari/537.36 Edg/158.0.0.0"
172.17.0.1 - - [24/Nov/2026:08:31:31 +0000] "GET /favicon.ico HTTP/1.1" 404 207 "http://localhost:5000/info" "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) HeadlessChrome/158.0.0.0 Safari/537.36 Edg/158.0.0.0"
$ docker inspect web --format 'status={{.State.Status}} health={{.State.Health.Status}} ip={{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}'
status=running health=healthy ip=172.17.0.2
$ docker stats --no-stream --format 'table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}' web
NAME      CPU %     MEM USAGE / LIMIT
web       0.02%     54.39MiB / 7.611GiB
$ docker pause web; docker ps --filter name=web --format '{{.Names}} {{.Status}}'
web
web Up 28 seconds (Paused)
$ docker unpause web; docker stop web; docker ps -a --filter name=web --format '{{.Names}} {{.Status}}'
web
web
web Exited (0) Less than a second ago
$ docker rm web
web
```

- Environment variables, resource limits and a restart policy. Then crash PID 1 and watch Docker restart the container:

**Terminal — Git Bash**

```text
$ docker run -d --name web -p 5000:5000 -e APP_ENV=lab -e APP_VERSION=1.0.3 --memory 128m --cpus 0.5 --restart unless-stopped docker-poc:1.0 >/dev/null; sleep 3; curl -s localhost:5000/info; echo
{"data_dir":"/data","environment":"lab","python_pid":8,"redis_configured":false,"version":"1.0.3"}

$ docker exec web sh -c 'kill 1'; sleep 4; docker ps --filter name=web --format '{{.Names}} {{.Status}}'
web Up 3 seconds (health: starting)
$ docker inspect web --format 'restarts={{.RestartCount}} memory={{.HostConfig.Memory}}'
restarts=1 memory=134217728
```

> **CHECK:** `restarts=1`: the `unless-stopped` policy restarted the crashed container; memory limit = 128 MiB.


# Step 7 · Persist data with a volume

- Without a volume the note disappears with the container; with the named volume `notes` it survives a new container (and a new version), and another container can read it:

**Terminal — Git Bash**

```text
$ docker run -d --name web -p 5000:5000 docker-poc:1.0 >/dev/null; sleep 3
$ curl -s -X POST localhost:5000/notes -H 'Content-Type: application/json' -d '{"text":"note 1"}'; echo
{"saved":"note 1"}

$ docker rm -f web >/dev/null; docker run -d --name web -p 5000:5000 docker-poc:1.0 >/dev/null; sleep 3; curl -s localhost:5000/notes; echo
{"notes":[]}

$ docker rm -f web >/dev/null; docker volume create notes
notes
$ docker run -d --name web -p 5000:5000 -v notes:/data docker-poc:1.0 >/dev/null; sleep 3
$ curl -s -X POST localhost:5000/notes -H 'Content-Type: application/json' -d '{"text":"survives!"}'; echo
{"saved":"survives!"}

$ docker rm -f web >/dev/null; docker run -d --name web -p 5000:5000 -v notes:/data -e APP_VERSION=1.1.0 docker-poc:1.0 >/dev/null; sleep 3
$ curl -s localhost:5000/notes; echo
{"notes":["2026-11-24T08:32:01.015226+00:00 | f933dc869772 | survives!"]}

$ docker run --rm -v notes:/data alpine:3.20 cat /data/notes.txt
2026-11-24T08:32:01.015226+00:00 | f933dc869772 | survives!
```


# Step 8 · Connect containers with a network

- On the user-defined network `appnet`, the app finds Redis by its name. A container on another network cannot:

**Terminal — Git Bash**

```text
$ docker network create appnet
55f4269127a69262656a782e1711de75b6ef47f0e5bf79422aeb78b3d8ea1475
$ docker run -d --name redis --network appnet redis:7.4-alpine >/dev/null
$ docker run -d --name web --network appnet -p 5000:5000 -e REDIS_HOST=redis docker-poc:1.0 >/dev/null; sleep 3
$ curl -s localhost:5000/visits; echo; curl -s localhost:5000/visits; echo
{"served_by":"e30fd4308ca7","visits":1}

{"served_by":"e30fd4308ca7","visits":2}

$ docker exec web python -c "import socket; print('redis resolves to', socket.gethostbyname('redis'))"
redis resolves to 172.20.0.2
$ docker network create othernet >/dev/null; docker run --rm --network othernet alpine:3.20 ping -c 1 -W 2 redis
ping: bad address 'redis'
```


# Step 9 · Multi-container application with Docker Compose

**01-docker-poc/compose/docker-compose.yml  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/01-docker-poc/compose/docker-compose.yml**

```
# =============================================================================
# Lab 06 - multi-container application with Docker Compose
#
#   browser --> nginx (:8080) --> web (Flask, N replicas) --> redis (+ named volume)
#
#   Networks:
#     frontend : nginx <-> web
#     backend  : web   <-> redis    (nginx cannot reach redis -> least privilege)
#
# Usage (from this folder):
#   docker compose up -d --build
#   docker compose ps
#   curl http://localhost:8080/visits
#   docker compose up -d --scale web=3     # load-balanced replicas
#   docker compose down        # stop + remove containers/networks (volume kept)
#   docker compose down -v     # ... and delete the redis volume too
# =============================================================================

name: docker-poc

services:
  web:
    build:
      context: ../app          # folder sent to the Docker daemon
      dockerfile: Dockerfile
    image: docker-poc-web:compose
    environment:
      APP_ENV: ${APP_ENV:-compose}       # value from .env file, default "compose"
      APP_VERSION: ${APP_VERSION:-1.0.0}
      REDIS_HOST: redis                  # service name = DNS name on the network
      REDIS_PORT: "6379"
    volumes:
      - notes-data:/data                 # named volume for the /notes feature
    networks: [frontend, backend]
    depends_on:
      redis:
        condition: service_healthy       # wait until redis passes its healthcheck
    restart: unless-stopped
    # No "ports:" here -> web is only reachable through nginx.

  redis:
    image: redis:7.4-alpine
    command: ["redis-server", "--appendonly", "yes"]   # persist data to disk
    volumes:
      - redis-data:/data
    networks: [backend]
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 5s
      timeout: 3s
      retries: 5
    restart: unless-stopped

  nginx:
    image: nginx:1.27-alpine
    ports:
      - "${NGINX_PORT:-8080}:80"         # host:container
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/conf.d/default.conf:ro   # bind mount, read-only
    networks: [frontend]
    depends_on: [web]
    restart: unless-stopped

networks:
  frontend:
  backend:

volumes:
  redis-data:
  notes-data:
```

```
cd /c/Sunil/devops-labs/01-docker-poc/compose
```

**Terminal — Git Bash**

```text
$ docker compose up -d --build 2>&1 | grep -E 'Network|Volume|Container' 
 Network docker-poc_frontend Creating 
 Volume docker-poc_redis-data Creating 
 Volume docker-poc_redis-data Creating 
 Volume docker-poc_notes-data Creating 
 Volume docker-poc_notes-data Creating 
 Network docker-poc_frontend Creating 
 Network docker-poc_backend Creating 
 Network docker-poc_backend Creating 
 Volume docker-poc_notes-data Created 
 Volume docker-poc_notes-data Created 
 Volume docker-poc_redis-data Created 
 Volume docker-poc_redis-data Created 
 Network docker-poc_frontend Created 
 Network docker-poc_frontend Created 
 Network docker-poc_backend Created 
 Network docker-poc_backend Created 
 Container docker-poc-redis-1 Creating 
 Container docker-poc-redis-1 Created 
 Container docker-poc-web-1 Creating 
 Container docker-poc-web-1 Created 
 Container docker-poc-nginx-1 Creating 
 Container docker-poc-nginx-1 Created 
 Container docker-poc-redis-1 Starting 
 Container docker-poc-redis-1 Started 
 Container docker-poc-redis-1 Waiting 
 Container docker-poc-redis-1 Healthy 
 Container docker-poc-web-1 Starting 
 Container docker-poc-web-1 Started 
 Container docker-poc-nginx-1 Starting 
 Container docker-poc-nginx-1 Started 
$ sleep 10; docker compose ps --format 'table {{.Name}}\t{{.Status}}'
NAME                 STATUS
docker-poc-nginx-1   Up 11 seconds
docker-poc-redis-1   Up 17 seconds (healthy)
docker-poc-web-1     Up 11 seconds (healthy)
$ curl -s localhost:8080/visits; echo; curl -s localhost:8080/visits; echo
{"served_by":"0a18c80a7cc1","visits":1}

{"served_by":"0a18c80a7cc1","visits":2}
```

**Screenshot** (http://localhost:8080/visits)

![p1_browser_visits.png](../../tools/pdf-generator/captures/p1_browser_visits.png)

- Scale the web tier to 3 replicas: the hostname changes between requests (nginx load-balances) while the Redis counter keeps counting, also after `down` / `up`:

**Terminal — Git Bash**

```text
$ docker compose up -d --scale web=3 2>&1 | grep -E 'web-[0-9].*(Started|Running)'
 Container docker-poc-web-1 Running 
 Container docker-poc-web-2 Started 
 Container docker-poc-web-3 Started 
$ sleep 10; for i in 1 2 3 4 5 6; do curl -s localhost:8080/ ; echo; done
{"hostname":"0a18c80a7cc1","message":"Hello from Docker!","version":"1.0.0"}

{"hostname":"0a18c80a7cc1","message":"Hello from Docker!","version":"1.0.0"}

{"hostname":"ad414cde6545","message":"Hello from Docker!","version":"1.0.0"}

{"hostname":"72d5b420d134","message":"Hello from Docker!","version":"1.0.0"}

{"hostname":"72d5b420d134","message":"Hello from Docker!","version":"1.0.0"}

{"hostname":"72d5b420d134","message":"Hello from Docker!","version":"1.0.0"}

$ docker compose down 2>&1 | tail -3; docker compose up -d 2>&1 | tail -1; sleep 8; curl -s localhost:8080/visits; echo
 Network docker-poc_frontend Removing 
 Network docker-poc_backend Removed 
 Network docker-poc_frontend Removed 
 Container docker-poc-nginx-1 Started 
{"served_by":"c8f3bb933eda","visits":4}

$ docker compose exec redis redis-cli get visits
4
```

**clean up**

```
docker compose down -v        # stop and delete everything of the stack, including volumes
```


# Step 10 · Tag and publish to a registry

- Run a local registry, tag the image twice and push. The second push reuses all layers. Both tags point to the same digest:

**Terminal — Git Bash**

```text
$ docker run -d --name registry -p 5050:5000 -v registry-data:/var/lib/registry registry:2 >/dev/null
$ docker tag docker-poc:1.0 localhost:5050/docker-poc:1.0.0; docker tag docker-poc:1.0 localhost:5050/docker-poc:latest
$ docker push localhost:5050/docker-poc:1.0.0 2>&1 | tail -3
c65ec0ecfd3f: Pushed
9edb9c6f8af6: Pushed
1.0.0: digest: sha256:554eab3e54b9604aa61baf0327f2b8a43cb6c0f9464e0bdad5cee10b3fecf1a8 size: 856
$ docker push localhost:5050/docker-poc:latest 2>&1 | tail -3
191b535ca0ff: Layer already exists
c65ec0ecfd3f: Layer already exists
latest: digest: sha256:554eab3e54b9604aa61baf0327f2b8a43cb6c0f9464e0bdad5cee10b3fecf1a8 size: 856
$ curl -s localhost:5050/v2/_catalog; curl -s localhost:5050/v2/docker-poc/tags/list
{"repositories":["docker-poc"]}
{"name":"docker-poc","tags":["latest","1.0.0"]}
$ docker images --digests localhost:5050/docker-poc --format 'table {{.Tag}}\t{{.Digest}}' | cut -c1-90
TAG       DIGEST
1.0.0     sha256:554eab3e54b9604aa61baf0327f2b8a43cb6c0f9464e0bdad5cee10b3fecf1a8
latest    sha256:554eab3e54b9604aa61baf0327f2b8a43cb6c0f9464e0bdad5cee10b3fecf1a8
```

**Screenshot** (http://localhost:5050/v2/docker-poc/tags/list)

![p1_browser_tags.png](../../tools/pdf-generator/captures/p1_browser_tags.png)

> **NOTE:** Docker Hub works the same way: `docker login`, tag as `<your-user>/docker-poc:1.0.0`, `docker push`. Use an access token, never your password.


# Step 11 · Multi-stage build: tests inside the build

**Terminal — Git Bash**

```text
$ docker build -f Dockerfile.multistage -t docker-poc:2.0.0 --build-arg APP_VERSION=2.0.0 --progress=plain --no-cache . 2>&1 | grep -E 'pytest|passed|naming to' | tail -4
#11 5.910 Successfully installed blinker-1.9.0 click-8.5.1 flask-3.1.2 gunicorn-23.0.0 iniconfig-2.3.1 itsdangerous-2.2.0 jinja2-3.1.6 markupsafe-3.0.4 packaging-26.4 pluggy-1.7.0 pygments-2.21.0 pytest-8.4.2 redis-6.4.0 werkzeug-3.1.9
#13 [test 6/6] RUN python -m pytest -q
#13 0.639 6 passed in 0.12s
#15 naming to docker.io/library/docker-poc:2.0.0 done
$ docker build -f Dockerfile.multistage -t docker-poc:broken --progress=plain . 2>&1 | grep -E 'FAILED|failed|ERROR' | head -4
#10 0.675 FAILED tests/test_app.py::test_health - AssertionError: assert {'status': 'ok...
#10 0.675 1 failed, 5 passed in 0.18s
#10 ERROR: process "/bin/sh -c python -m pytest -q" did not complete successfully: exit code: 1
0.675 FAILED tests/test_app.py::test_health - AssertionError: assert {'status': 'ok...
$ docker run --rm docker-poc:2.0.0 sh -c "pip list 2>/dev/null | grep -i pytest || echo 'no pytest in the runtime image'"
no pytest in the runtime image
```

> **CHECK:** With a broken test the build **fails** (`1 failed, 5 passed`), so no image is produced; the good image contains no pytest.


# Step 12 · Deploy, upgrade and automatic rollback

**01-docker-poc/scripts/deploy.sh  →  https://github.com/Sunil994923/devops-cloud-labs/blob/main/devops-learning-series/01-docker-poc/scripts/deploy.sh**

```
#!/usr/bin/env bash
# =============================================================================
# deploy.sh - replace the running container with a new image, verify it with a
# health check, and roll back automatically if the new version is unhealthy.
#
# Usage:   ./scripts/deploy.sh <image:tag>
# Example: ./scripts/deploy.sh docker-poc:2.0.0
#
# Tunables (environment variables):
#   CONTAINER_NAME  default docker-poc-app
#   HOST_PORT       default 5000
#   HEALTH_RETRIES  default 15   (one attempt per second)
# =============================================================================
set -euo pipefail

IMAGE="${1:?Usage: $0 <image:tag>}"
CONTAINER_NAME="${CONTAINER_NAME:-docker-poc-app}"
HOST_PORT="${HOST_PORT:-5000}"
HEALTH_RETRIES="${HEALTH_RETRIES:-15}"
HEALTH_URL="http://localhost:${HOST_PORT}/health"
VOLUME="app-data"

log() { echo "==> $*"; }

run_container() {
  docker run -d \
    --name "$CONTAINER_NAME" \
    -p "${HOST_PORT}:5000" \
    -v "${VOLUME}:/data" \
    --restart unless-stopped \
    "$1" >/dev/null
}

health_check() {
  log "Waiting for ${HEALTH_URL} ..."
  for i in $(seq 1 "$HEALTH_RETRIES"); do
    if curl -fsS -m 2 "$HEALTH_URL" >/dev/null 2>&1; then
      log "Healthy after ${i} attempt(s)."
      return 0
    fi
    sleep 1
  done
  return 1
}

# 1. Remember what is running now (empty on first deployment)
PREVIOUS_IMAGE="$(docker inspect --format '{{.Config.Image}}' "$CONTAINER_NAME" 2>/dev/null || true)"
log "Deploying ${IMAGE} (previous: ${PREVIOUS_IMAGE:-none})"

# 2. Replace the container
docker rm -f "$CONTAINER_NAME" >/dev/null 2>&1 || true
run_container "$IMAGE"

# 3. Verify, 4. roll back on failure
if health_check; then
  log "Deployment of ${IMAGE} succeeded."
  exit 0
fi

log "Health check FAILED for ${IMAGE}"
docker logs --tail 20 "$CONTAINER_NAME" 2>&1 | sed 's/^/    | /' || true

if [[ -n "$PREVIOUS_IMAGE" ]]; then
  log "Rolling back to ${PREVIOUS_IMAGE}"
  docker rm -f "$CONTAINER_NAME" >/dev/null
  run_container "$PREVIOUS_IMAGE"
  health_check && log "Rollback complete." || log "Rollback ALSO failed - manual action needed!"
else
  log "No previous version to roll back to."
fi
exit 1
```

```
cd /c/Sunil/devops-labs/01-docker-poc
```

**Terminal — Git Bash**

```text
$ bash scripts/deploy.sh docker-poc:1.0
==> Deploying docker-poc:1.0 (previous: none)
==> Waiting for http://localhost:5000/health ...
==> Healthy after 2 attempt(s).
==> Deployment of docker-poc:1.0 succeeded.
$ bash scripts/deploy.sh docker-poc:2.0.0
==> Deploying docker-poc:2.0.0 (previous: docker-poc:1.0)
==> Waiting for http://localhost:5000/health ...
==> Healthy after 2 attempt(s).
==> Deployment of docker-poc:2.0.0 succeeded.
$ curl -s localhost:5000/info; echo
{"data_dir":"/data","environment":"local","python_pid":7,"redis_configured":false,"version":"2.0.0"}
```

- Now deploy a broken image (`alpine` serves nothing on port 5000):

**Terminal — Git Bash**

```text
$ docker tag alpine:3.20 docker-poc:bad
$ HEALTH_RETRIES=5 bash scripts/deploy.sh docker-poc:bad
==> Deploying docker-poc:bad (previous: docker-poc:2.0.0)
==> Waiting for http://localhost:5000/health ...
==> Health check FAILED for docker-poc:bad
==> Rolling back to docker-poc:2.0.0
==> Waiting for http://localhost:5000/health ...
==> Healthy after 2 attempt(s).
==> Rollback complete.
$ curl -s localhost:5000/info; echo
{"data_dir":"/data","environment":"local","python_pid":7,"redis_configured":false,"version":"2.0.0"}
```

> **CHECK:** The broken release was detected and **2.0.0** restored automatically: `/info` still shows `"version":"2.0.0"`.


# Clean up and troubleshooting

```
docker rm -f docker-poc-app web redis registry 2>/dev/null
docker volume rm app-data notes registry-data 2>/dev/null
docker rmi docker-poc:basic docker-poc:1.0 docker-poc:2.0.0 docker-poc:bad docker-poc-web:compose 2>/dev/null
```

| Problem | Fix |
| --- | --- |
| `failed to connect to the docker API` | Start Docker Desktop |
| `port is already allocated` | Something else uses the port: `docker ps`, stop it or change `-p` |
| A container path became `C:/Program Files/Git/...` | `export MSYS_NO_PATHCONV=1` (step 1) |
| `exec: "kill": executable file not found` | Use `docker exec web sh -c 'kill 1'` |
| `(unhealthy)` | `docker logs web`; `docker inspect web --format '{{json .State.Health}}'` |
| `502 Bad Gateway` from nginx | `docker compose logs web` |

> **CHECK:** **Done when:** steps 1–12 produced the same results as the windows above. Next: POC 2 runbook.
