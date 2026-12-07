from guide_render import *

POC = "01-docker-poc"
KICKER = "DEVOPS LEARNING SERIES · POC 1 OF 4 · LOCAL HANDS-ON GUIDE"
TITLE = "POC 1 · Docker from fundamentals to deployment"
SUBTITLE = ("Containerize a Python application step by step: images, layers, lifecycle, volumes, networking, "
            "Compose, registries, multi-stage builds and a deployment with automatic rollback.")
META = [
    ("Working folder", "`C:\\Sunil\\devops-labs\\01-docker-poc`"),
    ("Prerequisites", "Windows 10/11 with Docker Desktop (WSL 2) and Git for Windows; no prior Docker knowledge"),
    ("Mode", "Fully local. No cloud account. Docker Hub is optional (free) in one exercise"),
    ("Time", "About 5–6 hours (theory 1.5 h, build 1.5 h, exercises 2–3 h)"),
    ("Status", "Written 2026-11-24. Every file in this guide was built and run on Docker 29.9 / Python 3.12 images"),
]
HEADER = "Local hands-on guide · POC 1"
FOOTER = "devops-learning-series · Docker"

BLOCKS = [
    # =====================================================================================
    H1("1. Introduction and objectives"),
    H2("1.1 What this POC is about"),
    P("Software that works on one computer often fails on another: a different Python version, a missing library, "
      "a different operating system. **Docker** solves this by packaging an application together with everything it "
      "needs (runtime, libraries, configuration) into an **image**, and running that image as an isolated process "
      "called a **container**. The same image runs identically on your laptop, a test server and production."),
    P("In this POC you containerize a small Python web application and grow it step by step until it is a "
      "multi-container system with a reverse proxy, a cache, persistent storage, a private registry and a deployment "
      "script that detects a broken release and rolls back automatically."),
    H2("1.2 What you will build"),
    T(["Stage", "What you build", "Docker concept practised"],
      [["1", "A Flask web API (`app.py`) with unit tests", "The application you will containerize"],
       ["2", "A naive and an optimized Dockerfile", "Images, layers, build cache, image size, non-root user"],
       ["3", "Containers started, stopped, inspected, limited", "Container lifecycle and management"],
       ["4", "A notes feature that survives container deletion", "Volumes, bind mounts, tmpfs, backups"],
       ["5", "The app talking to Redis by name", "User-defined networks, DNS, port publishing"],
       ["6", "nginx → 3 app replicas → Redis, in one YAML file", "Docker Compose, multi-container apps, scaling"],
       ["7", "Images pushed to a local registry (and Docker Hub)", "Registries, tagging strategy, digests"],
       ["8", "A tested multi-stage image deployed with health check and rollback", "Multi-stage builds, deployment"]],
      [0.08, 0.47, 0.45]),
    H2("1.3 Final demonstration"),
    P("At the end you can run `docker compose up` and watch requests being load-balanced across three containers "
      "while a shared Redis counter keeps counting; deploy version 2.0.0 of the app with one command; then deploy a "
      "deliberately broken image and watch the script detect the failed health check and restore version 2.0.0 "
      "automatically, without losing the data stored in a volume."),
    H2("1.4 Learning objectives"),
    N(["Explain what a container is, how it differs from a virtual machine, and which Linux kernel features make it "
       "possible (namespaces, cgroups).",
       "Describe Docker's architecture: client, daemon, containerd, runc, images, registries.",
       "Write optimized and secure Dockerfiles and explain every instruction, image layers and the build cache.",
       "Run, inspect, debug, limit, restart and clean up containers.",
       "Persist data with volumes and connect services with user-defined networks.",
       "Describe a whole multi-container application in a Compose file and operate it.",
       "Tag and publish images, and explain the difference between a tag and a digest.",
       "Build with multi-stage Dockerfiles and deploy with health checks and automatic rollback."]),
    H2("1.5 How to use this guide"),
    B(["Sections 2–4 are theory and design. Read them once; come back to them when a step surprises you.",
       "Section 5 creates every file. Type or copy them **exactly**; each file is shown with its path.",
       "Section 6 runs eight exercises. Each one has commands, the expected output and a CHECK box.",
       "Commands are written for **Git Bash** on Windows (installed with Git). Where PowerShell differs, it is noted.",
       "Boxes: **NOTE** = background, **WATCH OUT** = common mistake, **CHECK** = how to confirm a step worked."]),
    NOTE("This is POC 1 of a four-part series: Docker → DevOps practices → Jenkins & Git integration → end-to-end "
         "CI/CD. Later POCs reuse the Dockerfile patterns, tagging strategy and deploy-with-rollback idea you build "
         "here."),

    # =====================================================================================
    H1("2. Theoretical concepts"),
    H2("2.1 Containers versus virtual machines"),
    P("A **virtual machine (VM)** emulates hardware: a hypervisor runs complete guest operating systems, each with "
      "its own kernel. A **container** virtualizes the operating system instead: it is an ordinary process on the "
      "host that the Linux kernel isolates so that it *sees* its own filesystem, process list, network and hostname. "
      "All containers share the host kernel, which is why they start in milliseconds and use megabytes instead of "
      "gigabytes."),
    DIAG([("vmapp1", "App A\n+ libraries", 0, 0, 1, 1, "box"), ("vmapp2", "App B\n+ libraries", 1, 0, 1, 1, "box"),
          ("guest1", "Guest OS\nfull kernel", 0, 1, 1, 1, "muted"), ("guest2", "Guest OS\nfull kernel", 1, 1, 1, 1, "muted"),
          ("hv", "Hypervisor", 0, 2, 2, 1, "store"), ("hw1", "Host hardware", 0, 3, 2, 1, "navy"),
          ("ctapp1", "App A\n+ libraries", 3, 0, 1, 1, "box"), ("ctapp2", "App B\n+ libraries", 4, 0, 1, 1, "box"),
          ("ctapp3", "App C\n+ libraries", 5, 0, 1, 1, "box"),
          ("engine", "Docker Engine (containerd + runc)", 3, 1, 3, 1, "accent"),
          ("kernel", "Shared host OS kernel\nnamespaces + cgroups", 3, 2, 3, 1, "store"),
          ("hw2", "Host hardware", 3, 3, 3, 1, "navy")],
         [], [("Virtual machines", 0, 0, 1, 3), ("Containers", 3, 0, 5, 3)], cols=6, rows=4, height=78,
         caption="Figure 1. VMs virtualize hardware and carry a full OS each; containers share one kernel."),
    T(["Aspect", "Virtual machine", "Container"],
      [["Isolation unit", "Whole OS with its own kernel", "Process with its own namespaces"],
       ["Size", "Gigabytes", "Megabytes"],
       ["Start time", "Minutes", "Milliseconds to seconds"],
       ["Isolation strength", "Strong (hardware level)", "Good, weaker than VMs (shared kernel)"],
       ["Typical use", "Different OSes, strong multi-tenant isolation", "Packaging and running applications"]],
      [0.22, 0.39, 0.39]),
    H2("2.2 Kernel features that make containers possible"),
    T(["Feature", "What it does", "Example in a container"],
      [["PID namespace", "Own process tree", "`ps aux` shows only the app; it is PID 1"],
       ["NET namespace", "Own network interfaces, IP, ports, routing", "Container listens on port 5000 without clashing"],
       ["MNT namespace", "Own view of the filesystem", "`/` is the image's filesystem, not your disk"],
       ["UTS namespace", "Own hostname", "`hostname` prints the container ID"],
       ["IPC / USER namespaces", "Own shared memory / user ID mapping", "root in a container can map to a normal user"],
       ["cgroups", "Limits and accounting for CPU, memory, I/O", "`--memory 128m` kills the process above 128 MB"],
       ["Union filesystem (overlay2)", "Stacks read-only layers + one writable layer", "Many containers share one image"]],
      [0.24, 0.40, 0.36]),
    H2("2.3 Docker architecture"),
    P("Docker is a client–server system. The `docker` command you type is only a **client**: it sends REST API "
      "requests to the **Docker daemon** (`dockerd`). The daemon manages images, containers, networks and volumes. "
      "To actually start a container it delegates to **containerd** (a container supervisor), which uses **runc** to "
      "ask the Linux kernel for namespaces and cgroups. Images come from a **registry** such as Docker Hub."),
    DIAG([("cli", "Docker client\ndocker CLI", 0, 1, 1, 1, "actor"),
          ("dockerd", "Docker daemon\ndockerd", 2, 1, 1, 1, "navy"),
          ("store", "Local storage\nimages · volumes · networks", 2, 2, 1, 1, "store"),
          ("containerd", "containerd\nsupervisor", 3, 1, 1, 1, "accent"),
          ("runc", "runc\ncreates namespaces", 4, 1, 1, 1, "accent"),
          ("c1", "Container A", 5, 0, 1, 1, "good"), ("c2", "Container B", 5, 2, 1, 1, "good"),
          ("reg", "Registry\nDocker Hub / private", 2, 0, 1, 1, "store")],
         [("cli", "dockerd", "REST API\nsocket / pipe"), ("dockerd", "containerd"), ("containerd", "runc"),
          ("runc", "c1"), ("runc", "c2"), ("dockerd", "store"), ("dockerd", "reg", "pull / push", "dashed")],
         [("Docker host (on Windows: the Linux VM inside Docker Desktop / WSL 2)", 2, 0, 5, 2)],
         cols=6, rows=3, height=66,
         caption="Figure 2. The client talks to the daemon over a REST API; containerd and runc create containers "
                 "with kernel features; the daemon pulls and pushes images from a registry."),
    NOTE("On Windows, containers need a Linux kernel, so Docker Desktop runs a small Linux VM using **WSL 2**. The "
         "`docker` command in Windows talks to the daemon inside that VM through a named pipe "
         "(`npipe:////./pipe/dockerDesktopLinuxEngine`). Paths such as `/var/run/docker.sock` refer to that VM."),
    H2("2.4 Images, layers and the build cache"),
    P("An **image** is a read-only template: a stack of filesystem **layers** plus metadata (default command, "
      "environment variables, exposed ports, labels). Each Dockerfile instruction that changes files (`FROM`, `RUN`, "
      "`COPY`, `ADD`) creates a layer, which is stored once and shared by every image and container that uses it. "
      "A running container adds one thin **writable layer** on top; it disappears when the container is removed."),
    DIAG([("l1", "Layer 1 · FROM python:3.12-slim  (Debian + Python, ~130 MB)", 0, 4, 6, 1, "muted"),
          ("l2", "Layer 2 · COPY requirements.txt", 0, 3, 6, 1, "box"),
          ("l3", "Layer 3 · RUN pip install -r requirements.txt", 0, 2, 6, 1, "box"),
          ("l4", "Layer 4 · RUN useradd appuser · COPY app.py", 0, 1, 6, 1, "box"),
          ("w", "Container writable layer (deleted with the container)", 0, 0, 6, 1, "actor")],
         [], [], cols=6, rows=5, height=58,
         caption="Figure 3. Read-only image layers with a writable container layer on top."),
    P("**Build cache rule:** when you rebuild, Docker reuses a cached layer if the instruction and everything before "
      "it are unchanged (for `COPY`, the checksums of the copied files must also match). The first changed layer and "
      "**all layers after it** are rebuilt. Therefore: put things that change rarely (dependencies) **before** things "
      "that change often (source code). This single rule makes rebuilds take seconds instead of minutes."),
    H3("Dockerfile instructions you will use"),
    T(["Instruction", "Purpose", "Remember"],
      [["`FROM image:tag`", "Base image", "Pin a version tag; never rely on `latest`"],
       ["`WORKDIR /app`", "Working directory (created if missing)", "Avoid `cd` in `RUN`"],
       ["`COPY src dest`", "Copy files from the build context", "Prefer over `ADD` (which also unpacks/downloads)"],
       ["`RUN cmd`", "Execute at **build** time → new layer", "Combine related commands, clean caches in the same `RUN`"],
       ["`ENV KEY=value`", "Variable at build and run time", "Visible in `docker inspect`: no secrets"],
       ["`ARG NAME=default`", "Build-time variable (`--build-arg`)", "Not present in the running container"],
       ["`EXPOSE 5000`", "Documents the listening port", "Does **not** publish it; `-p` does"],
       ["`USER appuser`", "Run as a non-root user", "Limits damage if the app is compromised"],
       ["`HEALTHCHECK`", "Command Docker runs to judge health", "Status shows as healthy / unhealthy"],
       ["`CMD [...]`", "Default command (overridable)", "Exec form makes your app PID 1 → gets SIGTERM"],
       ["`ENTRYPOINT [...]`", "Fixed executable; `CMD` gives default args", "Override with `--entrypoint`"]],
      [0.22, 0.40, 0.38]),
    P("**Build context and `.dockerignore`:** `docker build .` sends the folder `.` to the daemon. A `.dockerignore` "
      "file excludes `.git`, virtual environments and `.env` files, which makes builds faster and keeps secrets out "
      "of images."),
    H2("2.5 Containers and their lifecycle"),
    P("A container is created from an image, started, possibly paused, stopped and finally removed. When the main "
      "process (PID 1) exits, the container stops. `docker stop` sends **SIGTERM**, waits 10 seconds, then sends "
      "**SIGKILL**. The exit code tells you why a container stopped."),
    DIAG([("img", "Image", 0, 1, 1, 1, "store"), ("created", "Created", 2, 1, 1, 1, "box"),
          ("running", "Running", 4, 1, 1, 1, "good"), ("paused", "Paused", 4, 0, 1, 1, "muted"),
          ("exited", "Exited\n(stopped)", 6, 1, 1, 1, "actor"), ("removed", "Removed", 6, 2, 1, 1, "bad")],
         [("img", "created", "create"), ("created", "running", "start"), ("running", "paused", "pause"),
          ("running", "exited", "stop / exit"), ("exited", "removed", "rm"),
          ],
         [], cols=7, rows=3, height=80,
         caption="Figure 4. Container states and the commands that move between them. docker run = create + start."),
    T(["Exit code", "Meaning"],
      [["0", "Process finished successfully"], ["1", "Application error"],
       ["125 / 126 / 127", "Docker error / command not executable / command not found"],
       ["137", "Killed by SIGKILL, often out of memory (`OOMKilled: true`)"],
       ["143", "Terminated by SIGTERM, the normal result of `docker stop`"]], [0.2, 0.8]),
    H2("2.6 Storage: volumes, bind mounts and tmpfs"),
    T(["Type", "Syntax", "Data lives in", "Use for"],
      [["Named volume", "`-v notes:/data`", "Docker-managed area of the VM", "Databases, app data (production)"],
       ["Bind mount", "`-v C:/path:/data`", "A folder you choose on the host", "Live code reload, config files"],
       ["tmpfs", "`--tmpfs /cache`", "Memory only", "Temporary or sensitive data"]],
      [0.17, 0.22, 0.3, 0.31]),
    P("A new, empty named volume is pre-filled with whatever the image contains at that path (including file "
      "ownership). A bind mount is not: it hides the image's content at that path. Writes to a volume bypass the "
      "layered filesystem, so they are fast and survive `docker rm`."),
    H2("2.7 Networking"),
    T(["Driver", "Behaviour", "When"],
      [["bridge (default)", "Private virtual network; containers get internal IPs", "Single host"],
       ["user-defined bridge", "Same, **plus DNS by container/service name** and isolation", "Always prefer this"],
       ["host", "Container shares the host network stack", "Maximum performance (Linux)"],
       ["none", "No network", "Offline batch jobs"],
       ["overlay", "Spans several hosts", "Docker Swarm"]], [0.22, 0.53, 0.25]),
    P("Docker creates a virtual switch (bridge) and connects each container through a **veth pair**. `-p 8080:80` "
      "adds a NAT rule so traffic to host port 8080 reaches container port 80. On user-defined networks an embedded "
      "**DNS server at 127.0.0.11** resolves names, so the app can reach Redis at `redis:6379` regardless of IPs."),
    H2("2.8 Docker Compose"),
    P("Compose reads a declarative YAML file and creates all the containers, networks and volumes it describes, "
      "with one command. It is a client of the same Docker API. Resources are prefixed with the **project name**, "
      "each service name becomes a DNS name, and running `up` again only changes what differs (idempotent)."),
    H2("2.9 Registries, tags and digests"),
    CODE("docker.io / sunil994923 / docker-poc : 1.0.0\n"
         "└registry┘  └─namespace─┘ └repository┘ └tag─┘"),
    P("A **registry** stores images; a **repository** holds the versions of one image. An image is a **manifest** "
      "(JSON list of layers) plus layer blobs, each identified by a SHA-256 **digest**. A **tag** is a movable "
      "pointer to a manifest; a **digest** never changes. Push uploads only the layers the registry is missing."),
    T(["Tag", "Example", "Purpose"],
      [["Semantic version", "`1.2.0`", "Human-readable releases"], ["Git commit", "`a1b2c3d`", "Traceability to code"],
       ["Build number", "`build-42`", "Traceability to the CI run"],
       ["`latest`", "`latest`", "Convenience only; never deploy it to production"]], [0.25, 0.25, 0.5]),
    H2("2.10 Multi-stage builds"),
    P("A Dockerfile can contain several `FROM` stages. Earlier stages install build or test tools; the last stage "
      "starts again from a clean base and copies only what is needed (`COPY --from=test`). Only the last stage "
      "becomes the image. If a `RUN pytest` step fails in an earlier stage, the build fails, so a broken image can "
      "never be produced: a **quality gate** inside the build."),
    H2("2.11 Terminology"),
    T(["Term", "Meaning"],
      [["Image", "Read-only template made of layers + metadata"], ["Container", "Running (or stopped) instance of an image"],
       ["Layer", "Filesystem diff created by one Dockerfile instruction"],
       ["Build context", "Files sent to the daemon for `docker build`"],
       ["Volume", "Docker-managed persistent storage outside the container's layers"],
       ["Registry / repository", "Image server / collection of tags of one image"],
       ["Tag / digest", "Movable name / immutable content hash of an image"],
       ["Health check", "Command that decides whether a container is healthy"],
       ["Restart policy", "Whether Docker restarts a stopped container (`no`, `on-failure`, `always`, `unless-stopped`)"],
       ["Compose project", "Group of services, networks and volumes managed together"]], [0.25, 0.75]),

    # =====================================================================================
    H1("3. Prerequisites and environment setup"),
    H2("3.1 Hardware"),
    T(["Resource", "Minimum", "Recommended", "Notes"],
      [["CPU", "2 cores, virtualization enabled", "4 cores", "Task Manager → Performance → CPU → Virtualization: Enabled"],
       ["RAM", "8 GB", "16 GB", "Docker Desktop's VM uses about 2–4 GB"],
       ["Free disk", "15 GB", "30 GB", "Images in this POC: about 2.5 GB (the naive image alone is ~1.6 GB)"]],
      [0.14, 0.24, 0.16, 0.46]),
    H2("3.2 Software"),
    T(["Tool", "Version", "Purpose", "Install"],
      [["Docker Desktop", "4.x (Engine 24+, Compose v2)", "Docker daemon, CLI, Compose", "docs.docker.com/desktop"],
       ["WSL 2", "latest", "Linux kernel for Docker Desktop", "`wsl --install` in an admin PowerShell"],
       ["Git for Windows", "2.40+", "Git Bash shell to run `.sh` scripts", "git-scm.com"],
       ["Python", "3.11–3.13 (optional)", "Run unit tests outside Docker", "python.org"],
       ["curl", "built in", "Call the API (`curl.exe` in PowerShell)", "included in Windows 10+"],
       ["VS Code (optional)", "latest", "Editor with Docker extension", "code.visualstudio.com"]],
      [0.2, 0.22, 0.32, 0.26]),
    H2("3.3 Install and verify"),
    N(["Enable WSL 2: open **PowerShell as administrator**, run `wsl --install`, reboot.",
       "Install **Docker Desktop**; in Settings → General keep *Use the WSL 2 based engine* ticked. Start it and wait "
       "for *Engine running*.",
       "Install **Git for Windows** with the default options (it installs Git Bash).",
       "Open **Git Bash** and verify:"]),
    CODE("""docker version
docker compose version
git --version
python --version        # optional"""),
    P("**Expected:** `docker version` prints a **Client** and a **Server** section. If the Server part shows an "
      "error, Docker Desktop is not running yet."),
    CODE("""Client:
 Version:           29.x.x
 ...
Server: Docker Desktop
 Engine:
  Version:          29.x.x""", "expected output"),
    H2("3.4 Create the working folder"),
    CODE("""export MSYS_NO_PATHCONV=1        # see WATCH OUT below
mkdir -p /c/Sunil/devops-labs/01-docker-poc
cd /c/Sunil/devops-labs/01-docker-poc
mkdir -p app/tests compose/nginx scripts""", "Git Bash"),
    WARN("**Git Bash path conversion:** Git Bash rewrites arguments that start with `/` into Windows "
         "paths (`/data` becomes `C:/Program Files/Git/data`), which breaks commands such as "
         "`docker exec web cat /tmp/x`. Run `export MSYS_NO_PATHCONV=1` in every new Git Bash window "
         "(or add that line to `~/.bashrc`), and use `$(pwd -W)` instead of `$PWD` in volume mounts."),
    H2("3.5 Cost and licensing"),
    T(["Item", "Cost", "Notes"],
      [["Docker Engine, CLI, Compose", "Free, open source", "-"],
       ["Docker Desktop", "Free for personal use, education, non-commercial open source and small businesses",
        "A company laptop of a large organization (250+ employees or $10M+ revenue) needs a paid subscription. "
        "Free alternatives: Rancher Desktop, Podman Desktop, or Docker Engine inside WSL 2 Ubuntu"],
       ["Docker Hub account (exercise 6.7 part B)", "Free plan, optional", "Not needed for the local registry part"],
       ["Cloud resources", "None", "Everything runs locally"]], [0.28, 0.3, 0.42]),

    # =====================================================================================
    H1("4. Architecture and workflow"),
    H2("4.1 Target architecture (exercise 6.6)"),
    P("The finished system is a classic three-tier layout: a reverse proxy receives all traffic, several identical "
      "application containers process it, and a cache stores shared state. Two networks separate the tiers so that "
      "nginx can never talk to Redis directly (least privilege)."),
    DIAG([("user", "Browser / curl\nlocalhost:8080", 0, 1, 1, 1, "actor"),
          ("nginx", "nginx\nreverse proxy :80", 1, 1, 1, 1, "navy"),
          ("w1", "web #1\nFlask + gunicorn", 3, 0, 1, 1, "box"), ("w2", "web #2\nFlask + gunicorn", 3, 1, 1, 1, "box"),
          ("w3", "web #3\nFlask + gunicorn", 3, 2, 1, 1, "box"),
          ("redis", "redis\nvisit counter", 5, 1, 1, 1, "accent"),
          ("rv", "volume\nredis-data", 5, 2, 1, 1, "store"), ("nv", "volume\nnotes-data", 4, 2, 1, 1, "store")],
         [("user", "nginx", ":8080"), ("nginx", "w1"), ("nginx", "w2"), ("nginx", "w3"), ("w2", "redis", "redis:6379"),
          ("redis", "rv"), ("w3", "nv")],
         [("network: frontend", 1, 0, 3, 2), ("network: backend", 4, 0, 5, 1)], cols=6, rows=3, height=72,
         caption="Figure 5. Compose topology: two networks, three replicas, two named volumes."),
    H2("4.2 The build → ship → run workflow"),
    DIAG([("code", "Source code\napp.py + tests", 0, 0, 1, 1, "actor"),
          ("dockerfile", "Dockerfile\nrecipe", 1, 0, 1, 1, "box"),
          ("build", "docker build\nlayers + tests", 2, 0, 1, 1, "accent"),
          ("image", "Image\ndocker-poc:2.0.0", 3, 0, 1, 1, "store"),
          ("registry", "Registry\nlocalhost:5050", 4, 0, 1, 1, "store"),
          ("run", "docker run /\ndeploy.sh", 5, 0, 1, 1, "navy"),
          ("container", "Container\nhealth-checked", 5, 1, 1, 1, "good")],
         [("code", "dockerfile"), ("dockerfile", "build"), ("build", "image"), ("image", "registry", "push"),
          ("registry", "run", "pull"), ("run", "container")],
         [], cols=6, rows=2, height=40,
         caption="Figure 6. Build once, store the immutable image in a registry, run it anywhere."),
    H2("4.3 Deployment with automatic rollback (exercise 6.8)"),
    DIAG([("start", "deploy.sh new-image", 0, 0, 1, 1, "actor"),
          ("remember", "Remember running\nimage (previous)", 1, 0, 1, 1, "box"),
          ("replace", "Replace container\nkeep volume app-data", 2, 0, 1, 1, "box"),
          ("health", "Poll /health\nup to N seconds", 3, 0, 1, 1, "accent"),
          ("ok", "Deployment\nsucceeded", 5, 0, 1, 1, "good"),
          ("rollback", "Restart previous\nimage", 3, 1, 1, 1, "bad"),
          ("verify", "Verify previous\nis healthy", 5, 1, 1, 1, "good")],
         [("start", "remember"), ("remember", "replace"), ("replace", "health"), ("health", "ok", "200 OK"),
          ("health", "rollback", "no 200", "fail"), ("rollback", "verify")],
         [], cols=6, rows=2, height=40,
         caption="Figure 7. scripts/deploy.sh: a failed health check restores the previous image automatically."),
    H2("4.4 Project folder structure"),
    CODE("""01-docker-poc/
├── app/                        # the application and its container recipes
│   ├── app.py                  # Flask API
│   ├── requirements.txt        # runtime dependencies (pinned)
│   ├── requirements-dev.txt    # + pytest
│   ├── pytest.ini
│   ├── tests/test_app.py       # 6 unit tests
│   ├── Dockerfile.basic        # exercise 6.2: naive version
│   ├── Dockerfile              # exercise 6.2+: optimized, used by Compose
│   ├── Dockerfile.multistage   # exercise 6.8: tests run inside the build
│   └── .dockerignore
├── compose/
│   ├── docker-compose.yml      # exercise 6.6: nginx + web + redis
│   └── nginx/nginx.conf
├── scripts/deploy.sh           # exercise 6.8: deploy + health check + rollback
├── .env.example                # template for compose/.env
├── .gitignore
└── .gitattributes              # keeps LF line endings for scripts""", "folder structure"),
    H2("4.5 Application endpoints"),
    T(["Endpoint", "Used in", "Shows"],
      [["`GET /`", "all exercises", "Greeting + container **hostname** (which replica answered) + version"],
       ["`GET /health`", "6.2, 6.6, 6.8", "Liveness for `HEALTHCHECK` and deployment checks"],
       ["`GET /info`", "6.3, 6.8", "Configuration received through environment variables"],
       ["`POST /notes`, `GET /notes`", "6.4", "Data written to `DATA_DIR=/data` (volumes)"],
       ["`GET /visits`", "6.5, 6.6", "Counter stored in Redis (container networking)"]], [0.27, 0.18, 0.55]),

    # =====================================================================================
    H1("5. Step-by-step hands-on implementation"),
    P("Create every file below inside `C:\\Sunil\\devops-labs\\01-docker-poc`. The path above each block is relative "
      "to that folder."),
    WARN("Save shell scripts, Dockerfiles and YAML files with **LF** line endings (VS Code: click *CRLF* in the "
         "status bar → *LF*). Windows CRLF endings make scripts fail inside Linux containers with "
         "`$'\\r': command not found`. The `.gitattributes` file in step 5.7 enforces this once you use Git."),
    H2("5.1 The application"),
    P("A small Flask API. All configuration comes from environment variables (12-factor style), exactly how "
      "containers are configured in real projects. Redis is imported lazily so the app also runs without it."),
    FILE(POC, "app/app.py"),
    FILE(POC, "app/requirements.txt"),
    FILE(POC, "app/requirements-dev.txt"),
    FILE(POC, "app/pytest.ini"),
    H3("Unit tests"),
    P("The tests replace Redis with a fake object and redirect `DATA_DIR` to a temporary folder, so they run "
      "anywhere without Docker."),
    FILE(POC, "app/tests/test_app.py"),
    H3("Run the tests locally (optional, needs Python)"),
    CODE("""cd app
python -m venv .venv
source .venv/Scripts/activate        # PowerShell: .venv\\Scripts\\Activate.ps1
pip install -r requirements-dev.txt
python -m pytest -v
deactivate
cd ..""", "Git Bash"),
    CHECK("pytest reports `6 passed`."),
    H2("5.2 The naive Dockerfile"),
    P("This version works but has four problems you will measure in exercise 6.2: a huge base image, a cache-unfriendly "
      "instruction order, running as root, and the development server."),
    FILE(POC, "app/Dockerfile.basic"),
    H2("5.3 The optimized Dockerfile"),
    P("Read the numbered comments: each one fixes one problem of the naive version. This file is also used by "
      "Compose."),
    FILE(POC, "app/Dockerfile"),
    T(["Line", "Why"],
      [["`FROM python:3.12-slim`", "~130 MB instead of ~1 GB; pinned version = reproducible builds"],
       ["`PYTHONUNBUFFERED=1`", "Logs appear immediately in `docker logs`"],
       ["`COPY requirements.txt` before `COPY app.py`", "Dependency layer stays cached when only code changes"],
       ["`pip install --no-cache-dir`", "Pip's download cache is not stored in the image"],
       ["`useradd` + `USER appuser`", "The process does not run as root"],
       ["`HEALTHCHECK ... urlopen(.../health)`", "`urlopen` raises on errors → non-zero exit → unhealthy"],
       ["`CMD [\"gunicorn\", ...]` (exec form)", "Production WSGI server; it is PID 1 and receives SIGTERM"]],
      [0.42, 0.58]),
    FILE(POC, "app/.dockerignore"),
    H2("5.4 The multi-stage Dockerfile"),
    P("Stage `test` installs pytest and runs the tests; stage `runtime` starts clean and copies only `app.py` from the "
      "tested stage. A failing test stops the build."),
    FILE(POC, "app/Dockerfile.multistage"),
    H2("5.5 Docker Compose and nginx"),
    FILE(POC, "compose/docker-compose.yml"),
    T(["Key", "Meaning"],
      [["`build.context` / `dockerfile`", "Where and how to build the `web` image"],
       ["`environment` with `${APP_ENV:-compose}`", "Value from `compose/.env` or the shell, with a default"],
       ["`REDIS_HOST: redis`", "The service name is the DNS name on the shared network"],
       ["`depends_on.condition: service_healthy`", "Start `web` only after Redis passes its health check"],
       ["`networks: [frontend, backend]`", "`web` joins both; nginx only frontend; Redis only backend"],
       ["no `ports:` on `web`", "Replicas are reachable only through nginx, so they can scale freely"],
       ["`./nginx/nginx.conf:...:ro`", "Read-only bind mount of the proxy configuration"]], [0.42, 0.58]),
    FILE(POC, "compose/nginx/nginx.conf"),
    NOTE("`resolver 127.0.0.11 valid=5s` plus a variable in `proxy_pass` makes nginx re-resolve `web` every 5 "
         "seconds, so replicas added with `--scale web=3` start receiving traffic automatically."),
    H2("5.6 The deployment script"),
    FILE(POC, "scripts/deploy.sh"),
    H2("5.7 Configuration and repository hygiene files"),
    FILE(POC, ".env.example"),
    FILE(POC, ".gitignore"),
    FILE(POC, ".gitattributes"),
    H3("Optional: put the project under local version control"),
    CODE("""git init -b main
git add -A
git commit -m "Docker POC: app, Dockerfiles, Compose, deploy script\"""", "Git Bash (local only, nothing is pushed)"),
    CHECK("Your folder matches the structure in section 4.4 (`find . -type f -not -path './.git/*' | sort`)."),

    # =====================================================================================
    H1("6. Execution and validation"),
    P("Run the exercises in order. Every command is run from `C:\\Sunil\\devops-labs\\01-docker-poc` in Git Bash "
      "unless stated otherwise."),
    WARN("In **PowerShell**, `curl` is an alias for `Invoke-WebRequest`; type `curl.exe` instead. In Git Bash, "
         "`curl` works as shown."),
    H2("6.1 Exercise 1: Docker fundamentals"),
    CODE("""docker version                 # client AND server
docker info --format '{{.ServerVersion}} {{.OperatingSystem}} {{.Driver}}'
docker run hello-world
docker ps          # running containers -> none
docker ps -a       # all containers     -> hello-world, STATUS Exited (0)
docker images      # local images       -> hello-world"""),
    P("Read the text printed by `hello-world`: the client contacted the daemon, the daemon **pulled** the image, "
      "**created** a container, **started** it and streamed its output back."),
    H3("See the isolation"),
    CODE("""docker run --rm -it alpine:3.20 sh
# inside the container:
hostname               # random id      (UTS namespace)
ps aux                 # only 1-2 procs  (PID namespace)
cat /etc/os-release    # Alpine Linux    (own filesystem)
exit"""),
    CHECK("`ps aux` inside the container lists only `sh` (PID 1) and `ps`. `--rm` removed the container on exit."),
    H2("6.2 Exercise 2: images, layers and the build cache"),
    CODE("""cd app
docker build -f Dockerfile.basic -t docker-poc:basic .
docker build -t docker-poc:1.0 .
docker images docker-poc"""),
    CODE("""IMAGE              ID             DISK USAGE   CONTENT SIZE
docker-poc:1.0     efd540660201        191MB         46.2MB
docker-poc:basic   622dd6a80bd7       1.63GB          420MB""",
         "expected output (Docker 29; older versions show a single SIZE column)"),
    CODE("""docker history docker-poc:1.0                 # one line per layer with its size
docker inspect docker-poc:1.0 --format '{{json .Config.Cmd}} user={{.Config.User}}'"""),
    H3("Watch the cache"),
    P("Change the greeting in `app.py` (`Hello from Docker!` → `Hello from Docker v1.1!`) and rebuild both images:"),
    CODE("""docker build -t docker-poc:1.0 .                   # pip layer: CACHED  -> a few seconds
docker build -f Dockerfile.basic -t docker-poc:basic .   # pip install runs again"""),
    P("Revert the change and rebuild `docker-poc:1.0`. Then run it:"),
    CODE("""docker run -d --name web -p 5000:5000 docker-poc:1.0
curl http://localhost:5000/
docker exec web whoami            # appuser
sleep 20; docker ps               # STATUS ... (healthy)
docker rm -f web
cd .."""),
    CHECK("The optimized image is about 8x smaller, rebuilding after a code change reuses the pip layer, and the "
          "container runs as `appuser` and becomes `(healthy)`."),
    H2("6.3 Exercise 3: container lifecycle and management"),
    CODE("""docker create --name web -p 5000:5000 docker-poc:1.0
docker ps -a --filter name=web                  # Created
docker start web
curl http://localhost:5000/info
docker logs web                                  # gunicorn access log
docker exec -it web sh -c "ls /app; env | grep APP"
docker inspect web --format '{{.State.Status}} {{.State.Health.Status}}'
docker stats --no-stream web
docker pause web; curl -m 3 http://localhost:5000/ ; docker unpause web
docker stop web; docker ps -a --filter name=web  # Exited (0)
docker rm web"""),
    H3("Environment variables, limits and restart policies"),
    CODE("""docker run -d --name web -p 5000:5000 -e APP_ENV=lab -e APP_VERSION=1.0.3 \\
  --memory 128m --cpus 0.5 --restart unless-stopped docker-poc:1.0
curl http://localhost:5000/info      # "environment":"lab","version":"1.0.3"
docker exec web sh -c 'kill 1'      # simulate a crash of PID 1 (kill is a shell built-in)
sleep 3; docker ps --filter name=web # restarted: "Up 2 seconds"
docker rm -f web"""),
    H3("The writable layer is temporary"),
    CODE("""docker run -d --name web docker-poc:1.0
docker exec web sh -c "echo temp > /tmp/x"; docker restart web; docker exec web cat /tmp/x   # still there
docker rm -f web; docker run -d --name web docker-poc:1.0
docker exec web cat /tmp/x           # No such file: a new container has a new writable layer
docker rm -f web"""),
    CHECK("You saw the states Created → Running → Paused → Exited, a crash recovered by the restart policy, and data "
          "lost with the container's writable layer."),
    H2("6.4 Exercise 4: volumes and persistent storage"),
    CODE("""# 1. without a volume the data dies with the container
docker run -d --name web -p 5000:5000 docker-poc:1.0
curl -X POST localhost:5000/notes -H "Content-Type: application/json" -d '{"text":"note 1"}'
docker rm -f web; docker run -d --name web -p 5000:5000 docker-poc:1.0
curl localhost:5000/notes                                    # {"notes":[]}
docker rm -f web

# 2. named volume: data survives an "upgrade"
docker volume create notes
docker run -d --name web -p 5000:5000 -v notes:/data docker-poc:1.0
curl -X POST localhost:5000/notes -H "Content-Type: application/json" -d '{"text":"survives!"}'
docker rm -f web
docker run -d --name web -p 5000:5000 -v notes:/data -e APP_VERSION=1.1.0 docker-poc:1.0
curl localhost:5000/notes                                    # note "survives!" is still there
docker run --rm -v notes:/data alpine:3.20 cat /data/notes.txt   # another container reads it"""),
    NOTE("PowerShell JSON quoting: `curl.exe -X POST localhost:5000/notes -H \"Content-Type: application/json\" "
         "-d '{\\\"text\\\":\\\"note 1\\\"}'`"),
    H3("Bind mount, read-only root filesystem and backup"),
    CODE("""docker rm -f web
docker run -d --name web -p 5000:5000 -v "$(pwd -W)/app:/app" docker-poc:1.0 \\
  python -m flask --app app run --host 0.0.0.0 --port 5000 --debug
# edit the greeting in app/app.py, save, then:
curl localhost:5000/                  # change visible without a rebuild
docker rm -f web

docker run -d --name web -p 5000:5000 --read-only --tmpfs /tmp -v notes:/data docker-poc:1.0
docker exec web touch /app/x          # Read-only file system
docker exec web touch /data/x         # works: the volume is writable
docker rm -f web

mkdir -p lab-data
docker run --rm -v notes:/data -v "$(pwd -W)/lab-data:/backup" alpine:3.20 tar czf /backup/notes.tgz -C /data .
ls -l lab-data/notes.tgz
docker volume rm notes"""),
    WARN("If a path inside the container turns into `C:/Program Files/Git/...`, you forgot "
         "`export MSYS_NO_PATHCONV=1` in this Git Bash window (section 3.4)."),
    CHECK("Notes survived container replacement only with the volume; the bind mount showed code changes live; the "
          "read-only container could write only to the volume; `lab-data/notes.tgz` exists."),
    H2("6.5 Exercise 5: networking"),
    CODE("""docker network ls                                    # bridge host none
docker run -d --name redis-default redis:7.4-alpine
docker run --rm alpine:3.20 ping -c 1 redis-default  # bad address: no DNS on the default bridge
docker rm -f redis-default

docker network create appnet
docker run -d --name redis --network appnet redis:7.4-alpine
docker run -d --name web --network appnet -p 5000:5000 -e REDIS_HOST=redis docker-poc:1.0
curl localhost:5000/visits; curl localhost:5000/visits     # 1, then 2
docker exec web python -c "import socket; print(socket.gethostbyname('redis'))"

docker network create othernet
docker run --rm --network othernet alpine:3.20 ping -c 1 -W 2 redis   # fails: isolated network
docker rm -f web redis; docker network rm appnet othernet"""),
    CHECK("`web` reached `redis` by name on `appnet`; Redis was never published to the host; containers on another "
          "network could not reach it."),
    H2("6.6 Exercise 6: Docker Compose and a multi-container application"),
    CODE("""cd compose
cp ../.env.example .env          # optional; defaults work without it
docker compose config            # validate and print the final configuration
docker compose up -d --build
docker compose ps
curl localhost:8080/visits; echo; curl localhost:8080/visits"""),
    CODE("""{"served_by":"14aebeb559ab","visits":1}
{"served_by":"14aebeb559ab","visits":2}""", "expected output (ids differ)"),
    CODE("""docker compose up -d --scale web=3
sleep 8
for i in 1 2 3 4 5 6; do curl -s localhost:8080/ ; echo; done"""),
    CODE("""{"hostname":"206a2fecb988","message":"Hello from Docker!","version":"1.0.0"}
{"hostname":"14aebeb559ab","message":"Hello from Docker!","version":"1.0.0"}
{"hostname":"bd6b0a524394","message":"Hello from Docker!","version":"1.0.0"}
...""", "expected output: several different hostnames = load balancing"),
    CODE("""docker compose down          # containers + networks removed, volumes kept
docker compose up -d
curl localhost:8080/visits     # the counter continues
docker compose exec redis redis-cli get visits
docker compose down -v         # also delete the volumes
cd .."""),
    CHECK("Three `web` replicas answered behind nginx, the visit counter stayed consistent across replicas and "
          "survived `down`/`up`, and `docker compose ps` showed all services `healthy`."),
    H2("6.7 Exercise 7: registries, tagging and publishing"),
    H3("Part A: local registry (no account)"),
    CODE("""docker run -d --name registry -p 5050:5000 -v registry-data:/var/lib/registry registry:2
docker tag docker-poc:1.0 localhost:5050/docker-poc:1.0.0
docker tag docker-poc:1.0 localhost:5050/docker-poc:latest
docker push localhost:5050/docker-poc:1.0.0
docker push localhost:5050/docker-poc:latest       # "Layer already exists"
curl localhost:5050/v2/_catalog                     # {"repositories":["docker-poc"]}
curl localhost:5050/v2/docker-poc/tags/list         # {"name":"docker-poc","tags":["1.0.0","latest"]}
docker rmi localhost:5050/docker-poc:1.0.0
docker pull localhost:5050/docker-poc:1.0.0
docker images --digests localhost:5050/docker-poc"""),
    H3("Part B: Docker Hub (optional, free account)"),
    N(["Create a free account at hub.docker.com and an **access token** (Account settings → Personal access tokens → "
       "Read & Write). Use the token, never your password.",
       "Log in and push (the token is typed at the prompt, so it never lands in your shell history):"]),
    CODE("""export DOCKERHUB_USERNAME=your-username
docker login -u "$DOCKERHUB_USERNAME"
docker tag docker-poc:1.0 $DOCKERHUB_USERNAME/docker-poc:1.0.0
docker push $DOCKERHUB_USERNAME/docker-poc:1.0.0
docker logout"""),
    NOTE("New Docker Hub repositories are **public** by default; make it private on hub.docker.com if you prefer. "
         "Part B is optional: everything else in the series uses local registries."),
    H3("Part C: move an image without a registry"),
    CODE("""docker save docker-poc:1.0 -o docker-poc.tar   # *.tar is git-ignored
docker load -i docker-poc.tar
rm docker-poc.tar
docker rm -f registry && docker volume rm registry-data"""),
    CHECK("The tag list showed `1.0.0` and `latest`; the second push reused all layers; you can explain tag versus "
          "digest."),
    H2("6.8 Exercise 8: multi-stage build, deployment and automatic rollback"),
    CODE("""cd app
docker build -f Dockerfile.multistage -t docker-poc:2.0.0 --build-arg APP_VERSION=2.0.0 .
cd ..
docker run --rm docker-poc:2.0.0 sh -c "pip list 2>/dev/null | grep -i pytest || echo 'no pytest in runtime image'\""""),
    P("Watch the build output for `RUN python -m pytest -q` → `6 passed`. Now break a test on purpose (in "
      "`tests/test_app.py` change `\"ok\"` to `\"broken\"` in `test_health`), rebuild, and see the build fail with "
      "`exit code: 1`. **Revert the change.**"),
    H3("Deploy, upgrade and roll back"),
    CODE("""bash scripts/deploy.sh docker-poc:1.0
bash scripts/deploy.sh docker-poc:2.0.0
curl localhost:5000/info                     # "version":"2.0.0"

docker pull alpine:3.20 && docker tag alpine:3.20 docker-poc:bad   # an image that serves nothing
HEALTH_RETRIES=5 bash scripts/deploy.sh docker-poc:bad
curl localhost:5000/info                     # still "version":"2.0.0\""""),
    CODE("""==> Deploying docker-poc:2.0.0 (previous: docker-poc:1.0)
==> Waiting for http://localhost:5000/health ...
==> Healthy after 2 attempt(s).
==> Deployment of docker-poc:2.0.0 succeeded.
==> Deploying docker-poc:bad (previous: docker-poc:2.0.0)
==> Waiting for http://localhost:5000/health ...
==> Health check FAILED for docker-poc:bad
==> Rolling back to docker-poc:2.0.0
==> Waiting for http://localhost:5000/health ...
==> Healthy after 2 attempt(s).
==> Rollback complete.""", "expected output (recorded while validating this guide)"),
    CODE("""docker rm -f docker-poc-app; docker volume rm app-data; docker rmi docker-poc:bad"""),
    CHECK("A failing test prevented the image build; the runtime image contains no pytest; the broken release was "
          "detected and version 2.0.0 restored without manual action."),
    H2("6.9 Final validation checklist"),
    T(["#", "Check", "Command / evidence"],
      [["1", "Daemon reachable", "`docker version` shows a Server section"],
       ["2", "Optimized image small and healthy", "`docker images docker-poc` ≈ 191 MB; `(healthy)` in `docker ps`"],
       ["3", "Cache works", "Rebuild after code change prints `CACHED` for the pip layer"],
       ["4", "Data persists", "Notes survive `docker rm` with `-v notes:/data`"],
       ["5", "Name resolution", "`/visits` works with `REDIS_HOST=redis` on a user-defined network"],
       ["6", "Compose stack", "3 hostnames behind nginx; counter survives `down`/`up`"],
       ["7", "Registry", "`/v2/docker-poc/tags/list` lists your tags"],
       ["8", "Quality gate + rollback", "Broken test fails the build; bad image rolled back by `deploy.sh`"]],
      [0.05, 0.35, 0.60]),
    H3("Clean up everything from this POC"),
    CODE("""docker rm -f web redis registry docker-poc-app 2>/dev/null
(cd compose && docker compose down -v)
docker volume rm notes app-data registry-data 2>/dev/null
docker rmi docker-poc:basic docker-poc:1.0 docker-poc:2.0.0 docker-poc-web:compose 2>/dev/null
docker system df                         # what is still using disk"""),

    # =====================================================================================
    H1("7. Troubleshooting"),
    H2("7.1 A systematic approach"),
    DIAG([("q1", "Daemon up?\ndocker version", 0, 0, 1, 1, "box"),
          ("q2", "Container running?\ndocker ps -a", 1, 0, 1, 1, "box"),
          ("q3", "Works inside?\ndocker exec ... curl", 2, 0, 1, 1, "box"),
          ("q4", "Reachable from host?\ndocker port", 3, 0, 1, 1, "box"),
          ("q5", "Reaches others?\ndocker network inspect", 4, 0, 1, 1, "box"),
          ("ok", "Application\nbug: read logs", 5, 0, 1, 1, "good"),
          ("a1", "Start Docker\nDesktop", 0, 1, 1, 1, "bad"), ("a2", "docker logs\nexit code / OOM", 1, 1, 1, 1, "bad"),
          ("a3", "Bind 0.0.0.0\nright port?", 2, 1, 1, 1, "bad"), ("a4", "Check -p, port\nin use, firewall", 3, 1, 1, 1, "bad"),
          ("a5", "Same user-defined\nnetwork?", 4, 1, 1, 1, "bad")],
         [("q1", "q2", "yes"), ("q2", "q3", "yes"), ("q3", "q4", "yes"), ("q4", "q5", "yes"), ("q5", "ok", "yes"),
          ("q1", "a1", "no", "fail"), ("q2", "a2", "no", "fail"), ("q3", "a3", "no", "fail"),
          ("q4", "a4", "no", "fail"), ("q5", "a5", "no", "fail")],
         [], cols=6, rows=2, height=46,
         caption="Figure 8. Work from the daemon up to the application: solid arrow = yes, go to the next question; "
                 "red dashed arrow = no, apply the fix below."),
    H2("7.2 Common errors, causes and fixes"),
    T(["Symptom", "Root cause", "Solution"],
      [["`failed to connect to the docker API at npipe:...`", "Docker Desktop not running",
        "Start it; wait for *Engine running*"],
       ["`port is already allocated`", "Another container/process uses the host port",
        "`docker ps`; stop it or use `-p 5001:5000`; Windows: `netstat -ano | findstr :5000`"],
       ["`COPY failed: file not found in build context`", "Wrong folder, or file excluded by `.dockerignore`",
        "Run `docker build` inside `app/`; check `.dockerignore`"],
       ["`ModuleNotFoundError: No module named 'flask'`", "Dependencies not installed in the image",
        "Check `COPY requirements.txt` + `RUN pip install` order"],
       ["Container exits immediately", "Main process finished or crashed", "`docker logs <name>`; check `CMD`"],
       ["Exit code 137, `OOMKilled: true`", "Memory limit exceeded", "Raise `--memory` or fix the leak"],
       ["`(unhealthy)`", "Health endpoint failing or wrong port",
        "`docker inspect <name> --format '{{json .State.Health}}'`"],
       ["`$'\\r': command not found`", "CRLF line endings in a script", "Convert to LF; use `.gitattributes`"],
       ["`exec format error`", "Image built for another CPU architecture", "`docker build --platform linux/amd64`"],
       ["`Name or service not known` for `redis`", "Containers not on the same user-defined network",
        "`docker network connect` or use Compose"],
       ["`502 Bad Gateway` from nginx", "`web` not ready or crashed", "`docker compose logs web`"],
       ["`PermissionError` writing `/data`", "Bind-mounted host folder owned by another UID", "Use a named volume"],
       ["`denied: requested access to the resource is denied`", "Not logged in / wrong namespace",
        "`docker login`; tag as `<user>/docker-poc`"],
       ["`toomanyrequests` when pulling", "Docker Hub anonymous rate limit", "`docker login` (free) or wait"],
       ["`no space left on device`", "Images and volumes filled the VM disk", "`docker system prune` (careful)"],
       ["Git Bash turns `/app` into `C:/Program Files/Git/app`", "MSYS path conversion",
        "`export MSYS_NO_PATHCONV=1` (section 3.4)"],
       ["`exec: \"kill\": executable file not found`", "Slim images have no `kill` binary",
        "`docker exec web sh -c 'kill 1'`"]],
      [0.33, 0.30, 0.37]),
    H2("7.3 Essential diagnostic commands"),
    CODE("""docker logs --tail 100 -f <name>                                     # application output
docker inspect <name> --format '{{.State.ExitCode}} OOM={{.State.OOMKilled}}'
docker exec -it <name> sh                                            # shell inside
docker run -it --entrypoint sh <image>                               # debug an image that crashes
docker port <name>                                                   # published ports
docker events --since 10m                                            # start / die / oom events
docker system df                                                     # disk usage"""),

    # =====================================================================================
    H1("8. Real-world use cases"),
    T(["Scenario", "How the concepts from this POC are used"],
      [["Developer onboarding", "A new developer runs `docker compose up` and has the app, database and cache "
        "running in minutes, identical for the whole team (exercise 6.6)"],
       ["CI pipelines", "Jenkins / GitHub Actions build the image with a multi-stage Dockerfile; tests run inside "
        "the build as a quality gate (exercise 6.8, POC 4)"],
       ["Release management", "Images are tagged with version and git SHA, pushed to a registry (ECR, ACR, GHCR, "
        "Harbor) and promoted unchanged from test to production (exercise 6.7)"],
       ["Production on a single server", "Small services run with Compose, restart policies and health checks "
        "(exercises 6.3, 6.6)"],
       ["Kubernetes platforms", "The same image, health endpoints and immutable tags are what Kubernetes "
        "Deployments use (POC 2)"],
       ["Databases in containers", "Named volumes keep data across upgrades; backups via helper containers (6.4)"],
       ["Security hardening", "Slim base images, non-root users, read-only filesystems and no secrets in images"],
       ["Safe deployments", "Health-checked deploys with automatic rollback reduce downtime from bad releases (6.8)"]],
      [0.27, 0.73]),

    # =====================================================================================
    H1("9. Learning outcomes"),
    P("After completing this POC you should be able to:"),
    B(["Explain containers versus VMs and the kernel features behind them (namespaces, cgroups, union filesystems).",
       "Draw Docker's architecture and explain what happens on `docker run`.",
       "Write a production-style Dockerfile and justify every line: slim pinned base, cache-friendly order, "
       "`.dockerignore`, non-root user, health check, exec-form `CMD`.",
       "Operate containers: logs, exec, inspect, stats, limits, restart policies, exit codes.",
       "Choose between volumes, bind mounts and tmpfs, and back up a volume.",
       "Design container networks with DNS-based service discovery and isolation.",
       "Run and scale a multi-container application with Compose.",
       "Apply a tagging strategy, publish to a registry and explain tags versus digests.",
       "Use multi-stage builds as a quality gate and deploy with automatic rollback.",
       "Troubleshoot systematically from the daemon up to the application."]),
    H2("9.1 Interview questions this POC prepares you for"),
    B(["**Container vs VM?** A VM virtualizes hardware with a full guest OS; a container is an isolated process "
       "sharing the host kernel (namespaces isolate, cgroups limit).",
       "**How does the build cache work?** A layer is reused while its instruction and all previous layers are "
       "unchanged; copy dependency files and install them before copying source code.",
       "**CMD vs ENTRYPOINT?** ENTRYPOINT is the fixed executable, CMD the default arguments; `docker run image args` "
       "replaces CMD only.",
       "**ARG vs ENV?** ARG exists only at build time; ENV is also present in the running container.",
       "**Why non-root?** A compromised process has fewer privileges, especially with mounts or kernel bugs.",
       "**What does exit code 137 mean?** SIGKILL, typically out of memory.",
       "**Volume vs bind mount?** Docker-managed and portable vs a specific host path (development).",
       "**Default bridge vs user-defined network?** Only user-defined networks resolve container names via DNS.",
       "**Does `depends_on` wait for readiness?** Only with `condition: service_healthy` and a health check.",
       "**Tag vs digest, and why not deploy `latest`?** Tags move, digests do not; `latest` is ambiguous and makes "
       "rollback impossible.",
       "**What is a multi-stage build for?** Small runtime images and running tests as a build gate.",
       "**How would you deploy with minimal risk?** Immutable tags, health check after deploy, keep the previous "
       "version and roll back automatically (exercise 6.8)."]),
    CHECK("**Done when:** all eight exercises behave as described in section 6 and every row of the checklist in "
          "6.9 is ticked. Continue with POC 2 (DevOps practices)."),
]
