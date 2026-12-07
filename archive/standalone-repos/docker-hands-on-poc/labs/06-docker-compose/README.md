# Lab 06 – Docker Compose & Multi-Container Applications

**Level:** Intermediate · **Time:** ~45 min · **Files:** [`compose/docker-compose.yml`](../../compose/docker-compose.yml), [`compose/nginx/nginx.conf`](../../compose/nginx/nginx.conf)

## Learning objectives
- Describe a whole application (services, networks, volumes) in one YAML file.
- Start, scale, inspect and tear down a multi-container app.
- Use healthchecks, `depends_on` and `.env` files.

---

## 1. What is Docker Compose?
A tool (`docker compose`, built into the Docker CLI) that reads a **declarative YAML file** and creates all the containers, networks and volumes it describes. Everything from Labs 02–05 – in one file.

## 2. Why?
Typing five long `docker run` commands in the right order is error-prone. Compose makes the setup **reproducible, version-controlled and one command**: `docker compose up`.

## 3. How it works internally
- Compose is a **client**: it translates the YAML into ordinary Docker API calls.
- It prefixes resources with the **project name** (`name: docker-poc`) → `docker-poc-web-1`, `docker-poc_backend`.
- Each service name becomes a **DNS name** on the project's networks.
- It is **declarative/idempotent**: running `up` again only changes what differs from the file.

### Architecture of this lab
```mermaid
flowchart LR
    U["Browser / curl<br/>localhost:8080"] --> N["nginx<br/>reverse proxy"]
    subgraph frontend["network: frontend"]
        N
        W1["web #1"]
        W2["web #2"]
        W3["web #3"]
    end
    subgraph backend["network: backend"]
        R["redis"]
    end
    N --> W1 & W2 & W3
    W1 & W2 & W3 --> R
    R --- V1[("volume: redis-data")]
    W1 & W2 & W3 --- V2[("volume: notes-data")]
```
`web` is attached to both networks; `nginx` cannot reach `redis` (isolation by design).

## 4. Real-world usage
- Local development environments ("clone repo → `docker compose up` → coding in 2 minutes").
- Integration tests in CI (spin up DB + app, run tests, tear down).
- Small single-server deployments.
For multi-server production, the same concepts move to Kubernetes (DevOps repo).

---

## 5. Hands-on (from the `compose/` folder)

### Step 1 – Configure and start
```bash
cd compose
cp ../.env.example .env          # optional – defaults work without it
docker compose config            # validates the file and prints the final merged config
docker compose up -d --build
```
**Expected:**
```
 ✔ Network docker-poc_frontend  Created
 ✔ Network docker-poc_backend   Created
 ✔ Volume "docker-poc_redis-data" Created
 ✔ Container docker-poc-redis-1  Healthy
 ✔ Container docker-poc-web-1    Started
 ✔ Container docker-poc-nginx-1  Started
```

### Step 2 – Verify
```bash
docker compose ps                     # all services "running"/"healthy"
curl http://localhost:8080/           # through nginx
curl http://localhost:8080/visits     # {"visits":1,...}
curl http://localhost:8080/visits     # {"visits":2,...}
docker compose logs -f web            # Ctrl+C to stop following
```

### Step 3 – Scale the web tier
```bash
docker compose up -d --scale web=3
for i in 1 2 3 4 5 6; do curl -s http://localhost:8080/ ; echo; done
```
The `hostname` field changes → nginx load-balances across 3 containers, while the visit counter stays consistent because all replicas share **one** Redis.

### Step 4 – Persistence across restarts
```bash
docker compose down              # containers + networks removed, volumes KEPT
docker compose up -d
curl http://localhost:8080/visits     # counter continues where it stopped
```

### Step 5 – Debugging tools
```bash
docker compose exec web sh -c "env | grep REDIS"
docker compose exec redis redis-cli get visits
docker compose top
docker compose restart web
```

### Step 6 – Tear down
```bash
docker compose down -v           # -v also deletes the named volumes (data loss!)
```

### Compose file walkthrough
| Key | Meaning |
|---|---|
| `build.context` / `dockerfile` | Where/how to build the image |
| `image` | Name to tag the built image with |
| `environment` | Env vars; `${VAR:-default}` reads from `.env` or the shell |
| `depends_on.condition: service_healthy` | Start `web` only after Redis' healthcheck passes |
| `healthcheck` | Same as Dockerfile `HEALTHCHECK`, defined per service |
| `restart: unless-stopped` | Restart policy (Lab 03) |
| `networks` / `volumes` (top level) | Declares resources; Compose creates them |
| `./nginx/nginx.conf:...:ro` | Bind mount, read-only |

---

## 6. Verification checklist
- [ ] Three `web` replicas answered behind nginx.
- [ ] The visit counter survived `docker compose down` / `up`.
- [ ] You can explain why `web` has no `ports:` section.

## 7. Common errors
| Error | Cause | Fix |
|---|---|---|
| `502 Bad Gateway` from nginx | `web` not ready or crashed | `docker compose logs web`; wait for healthcheck |
| `dependency failed to start: container docker-poc-redis-1 is unhealthy` | Redis healthcheck failing | `docker compose logs redis` |
| `yaml: line N: did not find expected key` | Indentation error (tabs!) | Use spaces; run `docker compose config` |
| Changes to code not visible | Image not rebuilt | `docker compose up -d --build` |
| `Bind for 0.0.0.0:8080 failed` | Port in use | Set `NGINX_PORT=8081` in `.env` |

➡️ Next: [Lab 07 – Docker Hub & Registries](../07-registry-and-publishing/README.md)
