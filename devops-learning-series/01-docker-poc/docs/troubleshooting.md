# Docker Troubleshooting Guide

## A systematic approach
When something does not work, go through these questions in order:

```mermaid
flowchart TD
    A[Problem] --> B{"Is the daemon up?<br/>docker version"}
    B -- no --> B1["Start Docker Desktop / systemctl start docker"]
    B -- yes --> C{"Is the container running?<br/>docker ps -a"}
    C -- "Exited" --> C1["docker logs NAME<br/>docker inspect NAME (exit code, OOMKilled)"]
    C -- "Up (unhealthy)" --> C2["docker inspect NAME (State.Health log)"]
    C -- "Up" --> D{"Reachable from inside?<br/>docker exec NAME curl localhost:PORT"}
    D -- no --> D1["App bound to wrong port/interface; check app logs"]
    D -- yes --> E{"Reachable from host?"}
    E -- no --> E1["Check -p mapping: docker port NAME<br/>Firewall / port in use"]
    E -- yes --> F{"Can it reach other containers?"}
    F -- no --> F1["Same user-defined network? docker network inspect"]
```

## Essential commands
| Goal | Command |
|---|---|
| Why did it stop? | `docker logs --tail 100 <name>` · `docker inspect <name> --format '{{.State.ExitCode}} {{.State.Error}} OOM={{.State.OOMKilled}}'` |
| Get a shell | `docker exec -it <name> sh` |
| Debug a container that crashes on start | `docker run -it --entrypoint sh <image>` |
| Which ports are published? | `docker port <name>` |
| Which network/IP? | `docker inspect <name> --format '{{json .NetworkSettings.Networks}}'` |
| Resource usage | `docker stats` |
| Daemon events (start/die/oom) | `docker events --since 10m` |
| Disk usage | `docker system df` |
| Compose config after variable substitution | `docker compose config` |

## Common problems
| Symptom | Likely cause | Fix |
|---|---|---|
| `Cannot connect to the Docker daemon` / `npipe ... dockerDesktopLinuxEngine` | Docker Desktop not running | Start it, wait for "Engine running" |
| `port is already allocated` | Port used by another container/process | `docker ps` → stop it, or use another host port. Windows: `netstat -ano \| findstr :5000` |
| `no space left on device` | Images/volumes filled the VM disk | `docker system prune` (and `-a --volumes` if you're sure) |
| Exit code `137` | Killed – out of memory or `docker kill` | Increase memory limit / Docker Desktop resources |
| Exit code `143` | Graceful SIGTERM | Normal after `docker stop` |
| Exit code `127` | Command not found in image | Check `CMD`/`ENTRYPOINT` spelling and that the binary is installed |
| `exec format error` | Wrong CPU architecture | `--platform linux/amd64` |
| `$'\r': command not found` | CRLF line endings in a shell script | `.gitattributes` (`*.sh eol=lf`), `dos2unix` |
| Build very slow | Large build context, poor layer order | `.dockerignore`; copy `requirements.txt` before code |
| `pull access denied` / `repository does not exist` | Typo in image name, private repo, not logged in | Check name; `docker login` |
| `toomanyrequests` | Docker Hub pull rate limit | `docker login` with a free account |
| Changes in code not reflected | Old image used | `docker build` again / `docker compose up --build` |
| App reachable in container but not from host | App bound to `127.0.0.1` | Bind to `0.0.0.0` |
| Container can't resolve other container names | Default bridge network | Use a user-defined network or Compose |
| Volume data owned by root → `Permission denied` | Bind-mounted host directory | Named volume, or match UID (`--user`) |

## Windows-specific tips
- Use **Git Bash** to run `.sh` scripts, or WSL 2 Ubuntu.
- PowerShell's `curl` is an alias for `Invoke-WebRequest` – use `curl.exe`.
- Path in volume mounts: PowerShell `"${PWD}/app:/app"`, Git Bash `"$PWD/app:/app"`. If Git Bash mangles paths, prefix with `MSYS_NO_PATHCONV=1`.
- If WSL integration breaks: `wsl --shutdown`, then restart Docker Desktop.
