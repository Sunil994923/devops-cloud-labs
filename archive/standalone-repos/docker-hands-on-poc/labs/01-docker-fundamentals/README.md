# Lab 01 – Docker Architecture & Fundamentals

**Level:** Beginner · **Time:** ~30 min · **Prerequisite:** Docker installed ([requirements](../../docs/requirements.md))

## Learning objectives
- Explain what a container is and how it differs from a virtual machine.
- Name the parts of Docker: **Client**, **Daemon (dockerd)**, **containerd/runc**, **Images**, **Registry**.
- Trace what happens when you type `docker run hello-world`.

---

## 1. What is Docker?
Docker is a platform that **packages an application together with everything it needs to run** (runtime, libraries, config) into a portable unit called an **image**, and runs that image as an isolated process called a **container**.

## 2. Why is it required?
| Problem without Docker | How Docker solves it |
|---|---|
| "Works on my machine" – different Python/OS versions on dev, QA, prod | The image carries its own runtime → identical everywhere |
| Installing dependencies on every server by hand | `docker run` – dependencies are already inside the image |
| VMs are heavy (full OS, GBs, minutes to boot) | Containers share the host kernel → MBs, start in seconds |
| Conflicts between apps on one server (two Python versions) | Each container has its own isolated filesystem |

## 3. How it works internally

```mermaid
flowchart LR
    subgraph Host["Your machine (Docker host)"]
        CLI["Docker Client<br/>(docker CLI)"] -- "REST API over<br/>unix socket / named pipe" --> D["Docker Daemon<br/>(dockerd)"]
        D --> CD["containerd<br/>(container supervisor)"]
        CD --> R["runc<br/>(creates namespaces + cgroups)"]
        R --> C1["Container A"]
        R --> C2["Container B"]
        D --> IMG[("Local image store")]
    end
    D -- "pull / push" --> REG[("Registry<br/>Docker Hub")]
```

- **Docker Client (`docker`)** – the CLI you type into. It does no work itself; it sends API requests to the daemon.
- **Docker Daemon (`dockerd`)** – the background service that builds images, manages containers, networks and volumes.
- **containerd + runc** – lower-level runtimes. `runc` asks the **Linux kernel** to create:
  - **Namespaces** → isolation (own process tree `pid`, own network stack `net`, own filesystem view `mnt`, own hostname `uts`).
  - **cgroups** → resource limits (CPU, memory).
- **Image** – read-only template made of stacked layers (Lab 02).
- **Container** – a running (or stopped) instance of an image plus a thin writable layer.
- **Registry** – server that stores images (Docker Hub, GHCR, a private registry).

> **On Windows/macOS:** containers need a Linux kernel, so Docker Desktop runs a small Linux VM (WSL 2 on Windows). The `docker` CLI on Windows talks to the daemon inside that VM.

### Container vs Virtual Machine
```mermaid
flowchart TB
    subgraph VM["Virtual Machines"]
        direction TB
        A1[App A] --> G1[Guest OS] --> HV[Hypervisor]
        A2[App B] --> G2[Guest OS] --> HV
        HV --> HOS1[Host OS / Hardware]
    end
    subgraph CT["Containers"]
        direction TB
        B1[App A] --> E[Docker Engine]
        B2[App B] --> E
        E --> K[Shared Host Kernel / Hardware]
    end
```

## 4. Real-world usage
- Developers run databases locally (`docker run postgres`) instead of installing them.
- CI servers (Jenkins, GitHub Actions) build and test code inside containers.
- Production platforms (Kubernetes, AWS ECS, Azure Container Apps) run containers.

---

## 5. Hands-on

### Step 1 – Check that the client and the daemon are both running
```bash
docker version
```
**Expected output** – two sections. If you only see `Client:` and an error, the daemon is not running.
```
Client:
 Version:           2x.x.x
 ...
Server: Docker Desktop
 Engine:
  Version:          2x.x.x
```

```bash
docker info          # daemon-wide details: storage driver, number of containers/images, OS
```

### Step 2 – Run your first container
```bash
docker run hello-world
```
What happened (read the output – Docker explains it too):
1. The client sent "run hello-world" to the daemon.
2. The daemon did not find the image locally → **pulled** it from Docker Hub.
3. The daemon **created** a container from the image and **started** it.
4. The container printed text to stdout, which was streamed back to your terminal, then **exited**.

### Step 3 – See that the container still exists (stopped)
```bash
docker ps        # running containers only  -> empty
docker ps -a     # all containers           -> hello-world with STATUS "Exited (0)"
docker images    # local images             -> hello-world
```

### Step 4 – Prove the isolation
```bash
docker run --rm -it alpine:3.20 sh
# inside the container:
hostname          # random ID, not your laptop's name   (UTS namespace)
ps aux            # only 1-2 processes, PID 1 is "sh"   (PID namespace)
cat /etc/os-release   # Alpine Linux, whatever your host is (own filesystem)
exit
```
`--rm` deletes the container when it exits, `-it` gives an interactive terminal.

### Step 5 – Run the lab application without building anything
```bash
docker run --rm -p 5000:5000 -v "$PWD/app:/app" -w /app python:3.12-slim \
  sh -c "pip install -q -r requirements.txt && python app.py"
```
Open http://localhost:5000 → `{"message":"Hello from Docker!", ...}`. Press `Ctrl+C`.
You just ran Python 3.12 without installing it on your machine. Lab 02 turns this into a proper image.

> PowerShell: replace `"$PWD/app:/app"` with `"${PWD}/app:/app"` and put the command on one line (remove the `\`).

---

## 6. Verification checklist
- [ ] `docker version` shows both Client and Server.
- [ ] `docker ps -a` lists the exited `hello-world` container.
- [ ] You can explain Client → Daemon → containerd → runc → kernel.

## 7. Common errors
| Error | Cause | Fix |
|---|---|---|
| `Cannot connect to the Docker daemon` / `failed to connect to the docker API at npipe:...` | Daemon/Docker Desktop not running | Start Docker Desktop; wait for "Engine running" |
| `permission denied while trying to connect to the Docker daemon socket` (Linux) | User not in `docker` group | `sudo usermod -aG docker $USER`, log out/in |
| `toomanyrequests: You have reached your pull rate limit` | Anonymous Docker Hub pull limit | `docker login` (free account has a higher limit) or wait |
| `port is already allocated` | Something already uses port 5000 | Use `-p 5001:5000` |

## 8. Clean up
```bash
docker container prune -f      # removes all stopped containers
```

➡️ Next: [Lab 02 – Images, Dockerfiles & Layers](../02-images-and-dockerfiles/README.md)
