from guide_render import *

POC = "01-docker-poc"
KICKER = "DEVOPS LEARNING SERIES · POC 1 OF 4 · HANDS-ON RUNBOOK"
TITLE = "POC 1 · Docker hands-on runbook"
SUBTITLE = ("Step-by-step execution with the real commands, real terminal output and browser screenshots, "
            "from the first container to a deployment with automatic rollback.")
META = [
    ("Machine", "Your Windows laptop: Docker Desktop (WSL 2) + Git Bash. No cloud VM, no firewall rules"),
    ("Working folder", "`C:\\Sunil\\devops-labs\\01-docker-poc`"),
    ("Companion guide", "`POC-1-Docker-Fundamentals-to-Deployment.pdf` (theory, every file explained)"),
    ("Evidence", "Every terminal window below is real output captured on 2026-11-24 (Docker 29.9.3). "
                 "IDs, hashes and times will differ on your machine"),
]
HEADER = "Hands-on runbook · POC 1"
FOOTER = "devops-learning-series · Docker runbook"

BLOCKS = [
    H1("Project scope"),
    N(["Docker Engine + Docker Desktop (container runtime)", "Git Bash (shell for all commands)",
       "Python 3.12 / Flask / gunicorn (sample application)", "Dockerfile (basic → optimized → multi-stage)",
       "Docker volumes and networks", "Docker Compose (nginx + 3 app replicas + Redis)",
       "Docker Registry `registry:2` (local, free)", "Deploy script with health check and automatic rollback"]),
    T(["Port", "Used by"],
      [["5000", "The app container (`docker run -p 5000:5000`)"], ["8080", "nginx in the Compose stack"],
       ["5050", "Local registry"]], [0.2, 0.8]),
    NOTE("The reference POC runs on a cloud VM and opens ports with a firewall rule. Here everything runs on "
         "`localhost`, so no VM, no firewall rule and no cost."),
    DIAG([("user", "Browser / curl\nlocalhost:8080", 0, 1, 1, 1, "actor"),
          ("nginx", "nginx\nreverse proxy", 1, 1, 1, 1, "navy"),
          ("w1", "web #1", 3, 0, 1, 1, "box"), ("w2", "web #2", 3, 1, 1, 1, "box"), ("w3", "web #3", 3, 2, 1, 1, "box"),
          ("redis", "redis\nvisit counter", 5, 1, 1, 1, "accent")],
         [("user", "nginx"), ("nginx", "w1"), ("nginx", "w2"), ("nginx", "w3"), ("w2", "redis")],
         [], cols=6, rows=3, height=58, caption="What you will have running at step 9."),

    H1("Step 1 · Verify Docker and Git"),
    B(["Start **Docker Desktop** and wait for *Engine running*.",
       "Open **Git Bash** and keep it for all steps. First, stop Git Bash from rewriting `/paths`:"]),
    CODE("export MSYS_NO_PATHCONV=1"),
    B(["Check the versions:"]),
    TERM("p1_versions"),
    CHECK("Both **Client** and **Server** versions are printed. A missing Server means Docker Desktop is not running."),

    H1("Step 2 · Run your first containers"),
    B(["Run `hello-world`. Docker pulls the image, creates a container, runs it and prints the explanation:"]),
    TERM("p1_hello", max_lines=24),
    B(["Look inside an Alpine container: its own hostname, its own process list, its own operating system:"]),
    TERM("p1_isolation"),

    H1("Step 3 · Create the project"),
    B(["Create the folder and copy the project files. Either type them from the companion guide (section 5) or "
       "copy the validated copy that comes with these PDFs:"]),
    CODE("""mkdir -p /c/Sunil/devops-labs
cp -r /c/Sunil/my_github/devops-learning-series/01-docker-poc /c/Sunil/devops-labs/
cd /c/Sunil/devops-labs/01-docker-poc"""),
    TERM("p1_tree"),
    B(["The key file: the optimized Dockerfile:"]),
    FILE(POC, "app/Dockerfile"),

    H1("Step 4 · Build the images"),
    B(["Build the naive image first (`Dockerfile.basic`):"]),
    CODE("cd app\ndocker build -f Dockerfile.basic -t docker-poc:basic ."),
    TERM("p1_build_basic"),
    B(["Build the optimized image and compare the sizes:"]),
    TERM("p1_build_opt"),
    CHECK("The optimized image is **191 MB** against **1.63 GB**: slim base image, no pip cache, `.dockerignore`."),
    B(["Inspect the layers: one line per Dockerfile instruction with its size:"]),
    TERM("p1_history"),
    B(["Change the greeting in `app.py` and rebuild: the dependency layers come from the cache, only the last "
       "`COPY` runs again. Change it back afterwards."]),
    TERM("p1_cache"),

    H1("Step 5 · Run the container"),
    TERM("p1_run"),
    B(["Open the same URLs in your browser:"]),
    SHOT("p1_browser_root", "http://localhost:5000/", width=0.62),
    SHOT("p1_browser_info", "http://localhost:5000/info", width=0.62),
    CHECK("STATUS shows **(healthy)** (the Dockerfile `HEALTHCHECK`) and `whoami` prints **appuser** (not root)."),

    H1("Step 6 · Manage the container lifecycle"),
    B(["Logs, inspect, stats, pause, stop and remove:"]),
    TERM("p1_lifecycle"),
    B(["Environment variables, resource limits and a restart policy. Then crash PID 1 and watch Docker restart "
       "the container:"]),
    TERM("p1_restart"),
    CHECK("`restarts=1`: the `unless-stopped` policy restarted the crashed container; memory limit = 128 MiB."),

    H1("Step 7 · Persist data with a volume"),
    B(["Without a volume the note disappears with the container; with the named volume `notes` it survives a "
       "new container (and a new version), and another container can read it:"]),
    TERM("p1_volumes"),

    H1("Step 8 · Connect containers with a network"),
    B(["On the user-defined network `appnet`, the app finds Redis by its name. A container on another network "
       "cannot:"]),
    TERM("p1_network"),

    H1("Step 9 · Multi-container application with Docker Compose"),
    FILE(POC, "compose/docker-compose.yml"),
    CODE("cd /c/Sunil/devops-labs/01-docker-poc/compose"),
    TERM("p1_compose"),
    SHOT("p1_browser_visits", "http://localhost:8080/visits", width=0.62),
    B(["Scale the web tier to 3 replicas: the hostname changes between requests (nginx load-balances) while the "
       "Redis counter keeps counting, also after `down` / `up`:"]),
    TERM("p1_scale"),
    CODE("docker compose down -v        # stop and delete everything of the stack, including volumes", "clean up"),

    H1("Step 10 · Tag and publish to a registry"),
    B(["Run a local registry, tag the image twice and push. The second push reuses all layers. Both tags point to "
       "the same digest:"]),
    TERM("p1_registry"),
    SHOT("p1_browser_tags", "http://localhost:5050/v2/docker-poc/tags/list", width=0.62),
    NOTE("Docker Hub works the same way: `docker login`, tag as `<your-user>/docker-poc:1.0.0`, `docker push`. "
         "Use an access token, never your password."),

    H1("Step 11 · Multi-stage build: tests inside the build"),
    TERM("p1_multistage"),
    CHECK("With a broken test the build **fails** (`1 failed, 5 passed`), so no image is produced; the good image "
          "contains no pytest."),

    H1("Step 12 · Deploy, upgrade and automatic rollback"),
    FILE(POC, "scripts/deploy.sh"),
    CODE("cd /c/Sunil/devops-labs/01-docker-poc"),
    TERM("p1_deploy"),
    B(["Now deploy a broken image (`alpine` serves nothing on port 5000):"]),
    TERM("p1_rollback"),
    CHECK("The broken release was detected and **2.0.0** restored automatically: `/info` still shows "
          "`\"version\":\"2.0.0\"`."),

    H1("Clean up and troubleshooting"),
    CODE("""docker rm -f docker-poc-app web redis registry 2>/dev/null
docker volume rm app-data notes registry-data 2>/dev/null
docker rmi docker-poc:basic docker-poc:1.0 docker-poc:2.0.0 docker-poc:bad docker-poc-web:compose 2>/dev/null"""),
    T(["Problem", "Fix"],
      [["`failed to connect to the docker API`", "Start Docker Desktop"],
       ["`port is already allocated`", "Something else uses the port: `docker ps`, stop it or change `-p`"],
       ["A container path became `C:/Program Files/Git/...`", "`export MSYS_NO_PATHCONV=1` (step 1)"],
       ["`exec: \"kill\": executable file not found`", "Use `docker exec web sh -c 'kill 1'`"],
       ["`(unhealthy)`", "`docker logs web`; `docker inspect web --format '{{json .State.Health}}'`"],
       ["`502 Bad Gateway` from nginx", "`docker compose logs web`"]], [0.45, 0.55]),
    CHECK("**Done when:** steps 1–12 produced the same results as the windows above. Next: POC 2 runbook."),
]
