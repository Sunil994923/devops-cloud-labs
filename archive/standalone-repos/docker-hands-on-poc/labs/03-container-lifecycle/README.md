# Lab 03 – Container Lifecycle & Management

**Level:** Beginner · **Time:** ~40 min · **Uses image:** `docker-poc:1.0` from Lab 02

## Learning objectives
- Move a container through every lifecycle state.
- Inspect, debug, limit and clean up containers.
- Understand restart policies and graceful shutdown.

---

## 1. What is the container lifecycle?
```mermaid
stateDiagram-v2
    [*] --> Created: docker create
    Created --> Running: docker start
    [*] --> Running: docker run (= create + start)
    Running --> Paused: docker pause
    Paused --> Running: docker unpause
    Running --> Exited: docker stop / process ends / crash
    Exited --> Running: docker start / restart policy
    Exited --> [*]: docker rm
    Running --> [*]: docker rm -f
```

## 2. Why does it matter?
Operating containers in production = knowing **why** a container stopped (exit code), **how** to debug it (logs, exec, inspect), and **how** it comes back (restart policies, orchestration).

## 3. How it works internally
- A container is just a **process** on the host, started inside namespaces/cgroups. When that main process (PID 1) exits, the container exits.
- `docker stop` sends **SIGTERM**, waits 10 s (`-t` to change), then sends **SIGKILL**.
- Exit codes: `0` success, `1` app error, `137` killed (SIGKILL / out-of-memory), `143` terminated by SIGTERM.
- The writable layer survives `stop`/`start` but is deleted by `rm` → never store important data there (Lab 04).

## 4. Real-world usage
`docker logs`, `docker exec` and `docker inspect` are the daily tools for debugging containers on a server – the same ideas map to `kubectl logs/exec/describe` in Kubernetes (DevOps repo).

---

## 5. Hands-on

### Step 1 – Create vs start
```bash
docker create --name web -p 5000:5000 docker-poc:1.0
docker ps -a --filter name=web        # STATUS: Created
docker start web
docker ps                              # STATUS: Up X seconds (health: starting)
```

### Step 2 – Logs, exec, inspect, stats
```bash
curl http://localhost:5000/info
docker logs web                 # gunicorn access log lines
docker logs -f --tail 20 web    # follow (Ctrl+C to stop following)
docker exec -it web sh          # shell inside the running container
  ls /app ; env | grep APP ; exit
docker inspect web --format '{{.State.Status}} {{.State.Health.Status}} {{.NetworkSettings.IPAddress}}'
docker stats --no-stream web    # CPU / memory usage
docker top web                  # processes in the container
```

### Step 3 – Pause, stop, start, restart
```bash
docker pause web     ; curl -m 3 http://localhost:5000/    # times out (processes frozen)
docker unpause web   ; curl http://localhost:5000/
docker stop web      ; docker ps -a --filter name=web        # Exited (0)
docker start web
docker restart web
```

### Step 4 – The writable layer is temporary
```bash
docker exec web sh -c "echo temp > /tmp/hello.txt"
docker restart web && docker exec web cat /tmp/hello.txt     # still there
docker rm -f web
docker run -d --name web -p 5000:5000 docker-poc:1.0
docker exec web cat /tmp/hello.txt                           # No such file -> gone
```

### Step 5 – Environment variables & overriding the command
```bash
docker rm -f web
docker run -d --name web -p 5000:5000 -e APP_ENV=lab03 -e APP_VERSION=1.0.3 docker-poc:1.0
curl http://localhost:5000/info          # environment: lab03, version: 1.0.3
docker run --rm docker-poc:1.0 python -c "print('CMD overridden')"
```

### Step 6 – Resource limits and restart policies
```bash
docker rm -f web
docker run -d --name web -p 5000:5000 --memory 128m --cpus 0.5 \
  --restart unless-stopped docker-poc:1.0
docker inspect web --format 'Mem={{.HostConfig.Memory}} Restart={{.HostConfig.RestartPolicy.Name}}'

# Simulate a crash: kill PID 1 inside the container
docker exec web kill 1
docker ps --filter name=web      # restarted automatically ("Up 2 seconds")
```
| Restart policy | Behaviour |
|---|---|
| `no` (default) | Never restart |
| `on-failure[:N]` | Restart only on non-zero exit code |
| `always` | Always restart, also after daemon restart |
| `unless-stopped` | Like `always`, but not if you stopped it manually |

### Step 7 – Clean up
```bash
docker rm -f web
docker container prune -f
docker image prune -f        # removes dangling (untagged) images
docker system df             # disk usage of images/containers/volumes
```

---

## 6. Verification checklist
- [ ] You can explain the difference between `stop` and `rm`, and `create` and `run`.
- [ ] You saw the container restart itself after `kill 1`.
- [ ] You can find a container's IP, health and exit code with `docker inspect`.

## 7. Common errors
| Symptom | Diagnose | Fix |
|---|---|---|
| `Conflict. The container name "/web" is already in use` | `docker ps -a` | `docker rm -f web` or choose another name |
| Container status `Exited (137)` | `docker inspect web --format '{{.State.OOMKilled}}'` | Raise `--memory` or fix the memory leak |
| `unhealthy` status | `docker inspect web --format '{{json .State.Health}}'` | Check app logs; check the HEALTHCHECK command |
| `docker exec` → `container is not running` | `docker ps -a` | `docker start` it or read `docker logs` for the crash reason |

➡️ Next: [Lab 04 – Volumes & Persistent Storage](../04-volumes-and-storage/README.md)
