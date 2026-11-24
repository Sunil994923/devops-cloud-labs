# Module 03 – Jobs, Agents, Build Triggers & Pipelines

**Level:** Beginner→Intermediate · **Time:** ~60 min · **Files:** [`pipelines/`](../../../03-jenkins-poc/pipelines), [`freestyle-jobs/`](../../../03-jenkins-poc/freestyle-jobs), [`scripts/create-local-repo.sh`](../../../03-jenkins-poc/scripts/create-local-repo.sh)

## Learning objectives
- Create Freestyle and Pipeline jobs and compare them.
- Wire a **local Git push** (post-receive → `notifyCommit` + Poll SCM) to a Freestyle job chain.
- Connect an agent and route stages to it with labels.
- Use every common trigger: manual, cron, poll SCM, upstream, webhook (webhook = Part B).

---

## 0. Freestyle job chain (Part A — matches the guide PDF)

Shell scripts live in [`freestyle-jobs/`](../../../03-jenkins-poc/freestyle-jobs) — copy each into **Execute shell**:

| Job | Script | Post-build |
|---|---|---|
| `01-Validate-and-Lint` | `01-validate-and-lint.sh` | Build other projects → `02-UnitTesting` |
| `02-UnitTesting` | `02-unit-testing.sh` | Publish JUnit `app/reports/junit.xml` → trigger `03-CodeCoverage` |
| `03-CodeCoverage` | `03-code-coverage.sh` | Cobertura / coverage report → trigger `04-Documentation` |
| `04-Documentation` | `04-documentation.sh` | Archive docs → trigger `05-BuildImage` |
| `05-BuildImage` | `05-build-image.sh` | Trigger `06-DeployAndVerify` |
| `06-DeployAndVerify` | `06-deploy-and-verify.sh` | App on `:5001` |

Job **01** only: **Source Code Management** → Git → `file:///git/jenkins-poc.git`, **Build Triggers** → Poll SCM with **empty** schedule. Create the bare repo with `bash scripts/create-local-repo.sh jenkins-poc` (see README Part A). Exact UI fields and screenshots: guide + runbook PDFs in `docs/`.

---

## 1. Hands-on: your first jobs

### Step 1 – Freestyle job (to see why pipelines replaced it)
1. **New Item** → name `00-freestyle` → **Freestyle project** → OK.
2. **Build Steps → Add build step → Execute shell**:
   ```bash
   echo "Hello from a freestyle job on $NODE_NAME"
   python3 --version
   ```
3. **Save → Build Now** → click `#1` → **Console Output**.

Notice: the configuration lives only in Jenkins' UI – not versioned, not reviewable. Pipelines fix that.

### Step 2 – Pipeline jobs from the examples
For each file in [`pipelines/`](../../../03-jenkins-poc/pipelines): **New Item** → name it like the file → **Pipeline** → *Definition: Pipeline script* → paste the file → **Save → Build Now**.

| File | Teaches |
|---|---|
| [`01-hello-world.groovy`](../../../03-jenkins-poc/pipelines/01-hello-world.groovy) | Structure, `echo` vs `sh`, built-in env vars |
| [`02-parameters-and-environment.groovy`](../../../03-jenkins-poc/pipelines/02-parameters-and-environment.groovy) | Parameters, environment, `when`, quoting rules |
| [`03-agents-and-labels.groovy`](../../../03-jenkins-poc/pipelines/03-agents-and-labels.groovy) | Per-stage agents, labels, `stash`/`unstash`, artifacts *(needs Step 3)* |
| [`04-parallel-retry-post.groovy`](../../../03-jenkins-poc/pipelines/04-parallel-retry-post.groovy) | `parallel`, `retry`, `timeout`, `post` conditions |
| [`05-credentials.groovy`](../../../03-jenkins-poc/pipelines/05-credentials.groovy) | Credentials & masking *(needs Module 04)* |
| [`06-manual-approval.groovy`](../../../03-jenkins-poc/pipelines/06-manual-approval.groovy) | `input` approval gate |

Open each build with **Pipeline Overview** (pipeline-graph-view plugin) or **Stage View** to see stages, durations and logs per stage.

> 💡 **Pipeline Syntax** link (left menu of any Pipeline job) generates snippets for every step. **Replay** lets you edit and re-run a pipeline without committing.

### Step 3 – Add an agent
Why: the controller should orchestrate, not build. Agents isolate builds, provide different tools/OSes and scale out.

1. **Manage Jenkins → Nodes → New Node** → name `agent-1` → **Permanent Agent** → Create.
2. Configure:
   | Field | Value |
   |---|---|
   | Number of executors | 1 |
   | Remote root directory | `/home/jenkins/agent` |
   | Labels | `python linux` |
   | Usage | *Only build jobs with label expressions matching this node* |
   | Launch method | **Launch agent by connecting it to the controller** → tick **Use WebSocket** |
3. **Save** → open `agent-1` → copy the long **secret** from the command shown.
4. Put it into `.env`: `JENKINS_AGENT_SECRET=<secret>` and start the agent:
   ```bash
   docker compose --profile agent up -d --build
   docker compose logs agent | tail -3        # INFO: Connected
   ```
5. Nodes page: `agent-1` is online. Run job `03-agents-and-labels` → the first stage logs `Running on agent-1`.

```mermaid
sequenceDiagram
    participant A as jenkins-agent
    participant C as Controller
    A->>C: WebSocket connect (agent name + secret)
    C-->>A: Accepted - agent-1 online
    C->>A: Run stage 'Build on the agent' (label python)
    A-->>C: Logs streamed live, stash uploaded
```

---

## 2. Build triggers
| Trigger | How | When to use |
|---|---|---|
| Manual | **Build Now** / **Build with Parameters** | Ad hoc, releases |
| **Webhook** (push) | GitHub calls `/github-webhook/` → `githubPush()` | ✅ Best: instant, no load (Module 05) |
| Poll SCM | `triggers { pollSCM('H/5 * * * *') }` – Jenkins asks Git "anything new?" | When GitHub can't reach Jenkins (firewall). Wasteful at scale |
| Cron | `triggers { cron('H 2 * * *') }` | Nightly builds, scheduled scans |
| Upstream | `triggers { upstream(upstreamProjects: 'build-job', threshold: hudson.model.Result.SUCCESS) }` | Chain jobs |
| Remote API | `curl -X POST -u user:apiToken http://localhost:8080/job/NAME/build` | Trigger from scripts/other tools |

**Cron syntax:** `MINUTE HOUR DOM MONTH DOW`. `H` = a hash-based spread value so not all jobs start at the same second (e.g. `H/15 * * * *` = every 15 min at a job-specific offset).

### Hands-on: scheduled and polling triggers
Add to `01-hello-world` (inside `pipeline { }`) and run it once so Jenkins registers the trigger:
```groovy
triggers { cron('H/5 * * * *') }
```
Within 5 minutes a build starts with cause *"Started by timer"*. Remove the trigger afterwards (and run once more) to stop it.

## 3. Verification
- [ ] You can explain why Pipeline jobs are better than Freestyle jobs.
- [ ] `agent-1` is online and ran a stage selected by label.
- [ ] A build was started by a timer.

## 4. Common errors
| Problem | Fix |
|---|---|
| Build stuck "Waiting for next available executor on 'python'" | No online node has that label – start the agent or fix labels |
| Agent log: `SEVERE: The server rejected the connection: None of the protocols were accepted` | Tick **Use WebSocket** on the node, or `JENKINS_WEB_SOCKET=true` |
| Agent log: `Unauthorized` / `403` | Wrong `JENKINS_AGENT_SECRET` or `JENKINS_AGENT_NAME` |
| `Scripts not permitted to use method ...` | Groovy sandbox; approve at Manage Jenkins → In-process Script Approval (only if you trust the code) |
| Parameters not shown on first run | Expected: the first run registers them; use **Build with Parameters** next time |

➡️ Next: [Module 04 – GitHub Credentials & Secure Configuration](04-github-credentials.md)
