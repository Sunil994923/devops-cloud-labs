# Module 09 – Build History, Logs & Troubleshooting

**Level:** Intermediate · **Time:** ~30 min

## 1. Where to look
| Need | Location |
|---|---|
| All builds of a job, status, trend | Job page → **Build History** (left) and **Stage View** |
| Why a build started | Build page → top: *Started by GitHub push by …* / *Started by timer* / *Branch indexing* |
| What failed | Build → **Console Output** (search for the first `ERROR` / `exit code`), or **Pipeline Overview** → red stage → its log only |
| Test failures | Build → **Test Result**, job → **Test Result Trend** |
| Changes included in a build | Build → **Changes** (commits since the previous build) |
| Webhook activity | Manage Jenkins → System Log; GitHub repo → Settings → Webhooks → *Recent Deliveries* (request + response, **Redeliver** button) |
| Jenkins itself | `docker compose logs -f jenkins`, Manage Jenkins → **System Log** |
| Multibranch scans | Multibranch job → **Scan Repository Log** |
| Files on disk | `docker compose exec jenkins ls /var/jenkins_home/jobs/<job>/builds/<n>/` (`log`, `build.xml`) |

Useful URLs (append to a job/build URL): `/lastBuild/consoleText`, `/lastSuccessfulBuild/`, `/api/json?pretty=true`.

## 2. A troubleshooting flow
```mermaid
flowchart TD
    A["Build didn't start?"] -->|yes| W{"Webhook delivered (GitHub: 200)?"}
    W -- no --> W1["Check smee relay / webhook URL / events"]
    W -- yes --> W2["Job trigger enabled? repo URL matches? job ran once manually?"]
    A -->|no, it failed| S["Open the FIRST red stage log"]
    S --> C{"Error type"}
    C -- "git / auth" --> G["Credentials (Module 04)"]
    C -- "command not found" --> T["Tool missing on that agent: python3/docker"]
    C -- "permission denied docker.sock" --> D["DOCKER_GID (Module 01)"]
    C -- "test/lint failure" --> F["Fix code; reproduce locally with the same command"]
    C -- "stuck / waiting for executor" --> E["Label/agent offline; executors busy"]
```
**Golden rule:** reproduce the failing command locally (`cd app && python -m pytest -v`) – a pipeline is just commands run by a machine.

## 3. Common problems
| Symptom | Cause | Fix |
|---|---|---|
| `python3: not found` | Stage ran on a node without Python | Use the provided images, or `agent { label 'python' }` |
| `permission denied while trying to connect to the Docker daemon socket` | `jenkins` user not in the socket's group | Set `DOCKER_GID` in `.env`, `docker compose up -d` |
| `fatal: detected dubious ownership in repository` | Repo owned by another user (bind mounts) | `git config --global --add safe.directory '*'` inside the container |
| `ERROR: Couldn't find any revision to build` | Wrong branch specifier | `*/main` |
| `Waiting for next available executor` | No free executor / no node with the label | Start the agent, increase executors, check labels |
| `No such DSL method 'xyz'` | Plugin providing the step not installed | Add it to `plugins.txt`, rebuild image |
| `java.io.NotSerializableException` | Non-serializable Groovy object across steps (CPS) | Keep logic in `@NonCPS` methods or in shell scripts |
| `Scripts not permitted to use method` | Groovy sandbox | Approve in *In-process Script Approval* only if trusted |
| `Health check UNHEALTHY` | App didn't start | `docker logs jenkins-demo-app` |
| `Bind for 0.0.0.0:5001 failed` | Port used by something else | Free the port or set `APP_PORT` in the Jenkinsfile |
| Build hangs at `input` | Waiting for approval | Click *Proceed/Abort* on the build page |
| Disk full | Too many builds/images | `buildDiscarder`, `docker image prune`, `cleanWs()` |
| Jenkins slow / OutOfMemory | Heap too small | Raise `-Xmx` in `JAVA_OPTS` (docker-compose.yml) |

## 4. Housekeeping
- Keep builds bounded: `buildDiscarder(logRotator(numToKeepStr: '20'))` (in the Jenkinsfile).
- **Manage Jenkins → Plugins → Updates** monthly; rebuild the image to pick up new LTS versions.
- Back up `jenkins_home` (Module 01, Step 6) before upgrades.
- Rotate the GitHub token before it expires (Module 04).

➡️ Finished! Review the [interview questions](interview-questions.md), then go to **Repo 4 – `end-to-end-cicd-pipeline-poc`**.
