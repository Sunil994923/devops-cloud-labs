# Lab 08 – Multi-Stage Builds & Deploying the Application

**Level:** Intermediate · **Time:** ~45 min · **Files:** [`app/Dockerfile.multistage`](../../app/Dockerfile.multistage), [`scripts/deploy.sh`](../../scripts/deploy.sh)

## Learning objectives
- Use a **multi-stage** build so that tests run during the build and the final image stays small.
- Deploy a new version with zero manual steps and verify it with a health check.
- Roll back to the previous version.

---

## 1. What is a multi-stage build?
A Dockerfile with several `FROM` instructions. Each stage can copy files from earlier stages (`COPY --from=test`). Only the **last** stage becomes the final image.

## 2. Why?
- **Quality gate:** the `test` stage runs `pytest`; if a test fails, `docker build` fails → a broken image can never be produced.
- **Smaller & safer runtime image:** compilers, test tools and test files are left behind in earlier stages.

## 3. How it works internally
```mermaid
flowchart LR
    subgraph S1["Stage 'test'"]
        A["python:3.12-slim"] --> B["pip install requirements-dev.txt"] --> C["COPY source"] --> D["RUN pytest ✔"]
    end
    subgraph S2["Stage 'runtime' (final image)"]
        E["python:3.12-slim"] --> F["pip install requirements.txt"] --> G["COPY --from=test app.py"]
    end
    D -. "only app.py is copied" .-> G
```
BuildKit (the default builder) builds stages in parallel where possible and skips stages the final stage doesn't need. `--target test` builds only up to a stage.

## 4. Real-world usage
This is the standard pattern for Go, Java (build with Maven, run with a JRE image), Node (build with npm, serve with nginx) and Python services. The CI/CD repo's pipeline builds images exactly like this.

---

## 5. Hands-on

### Step 1 – Build with tests inside the build
```bash
cd app
docker build -f Dockerfile.multistage -t docker-poc:2.0.0 --build-arg APP_VERSION=2.0.0 .
```
Watch the output for `RUN python -m pytest -q` → `6 passed`.

### Step 2 – See the quality gate fail
Temporarily break a test (in `tests/test_app.py` change `"ok"` to `"broken"` in `test_health`) and rebuild:
```bash
docker build -f Dockerfile.multistage -t docker-poc:broken .
# => ERROR: failed to solve: process "/bin/sh -c python -m pytest -q" did not complete successfully: exit code: 1
```
No image is produced. **Revert the change.**

### Step 3 – Compare images
```bash
docker images docker-poc
docker run --rm docker-poc:2.0.0 sh -c "ls /app; pip list 2>/dev/null | grep -i pytest || echo 'pytest not in runtime image'"
```

### Step 4 – Deploy with the script
[`scripts/deploy.sh`](../../scripts/deploy.sh) does what a real deployment does:
1. Remembers the image currently running (for rollback).
2. Replaces the container with the new image (data volume is kept).
3. Polls `/health` until it answers, or gives up after a timeout.
4. If the health check fails → **automatically rolls back** to the previous image.

From the repository root (Git Bash / Linux / macOS):
```bash
./scripts/deploy.sh docker-poc:1.0       # first deployment
curl http://localhost:5000/info          # version 1.0.0
./scripts/deploy.sh docker-poc:2.0.0     # upgrade
curl http://localhost:5000/info          # version 2.0.0
curl http://localhost:5000/notes         # notes kept (named volume "app-data")
```
**Expected output:**
```
==> Deploying docker-poc:2.0.0 (previous: docker-poc:1.0)
==> Waiting for http://localhost:5000/health ...
==> Healthy after 2 attempt(s). Deployment of docker-poc:2.0.0 succeeded.
```

### Step 5 – Simulate a bad release → automatic rollback
```bash
# An "image" whose command starts nothing on port 5000 = a broken release
docker tag alpine:3.20 docker-poc:bad
HEALTH_RETRIES=5 ./scripts/deploy.sh docker-poc:bad
```
**Expected:**
```
==> Health check FAILED for docker-poc:bad
==> Rolling back to docker-poc:2.0.0
==> Rollback complete.
```
```bash
curl http://localhost:5000/info          # still version 2.0.0
docker rmi docker-poc:bad
```

### Step 6 – Manual rollback
```bash
./scripts/deploy.sh docker-poc:1.0       # "rollback" = deploy the previous known-good tag
```

### Clean up
```bash
docker rm -f docker-poc-app
docker volume rm app-data
```

---

## 6. Verification checklist
- [ ] A failing test made the image build fail.
- [ ] The runtime image contains no pytest.
- [ ] A broken release was rolled back automatically and the app stayed available.

## 7. Common errors
| Error | Cause | Fix |
|---|---|---|
| `permission denied: ./scripts/deploy.sh` | Script not executable | `chmod +x scripts/deploy.sh` or run `bash scripts/deploy.sh` |
| `$'\r': command not found` | Windows line endings in the script | `.gitattributes` enforces LF; re-checkout or `dos2unix scripts/deploy.sh` |
| Health check never passes | App crashes on start | `docker logs docker-poc-app` |
| `--build-arg` ignored | `ARG` declared before `FROM` but not re-declared in the stage | Declare `ARG` inside the stage that uses it |

🎓 **Repository complete.** Continue with the interview questions in [docs/interview-questions.md](../../docs/interview-questions.md), then move on to POC 2 – `02-devops-poc` in the monorepo.
