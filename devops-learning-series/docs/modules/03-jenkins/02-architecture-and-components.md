# Module 02 – Jenkins Architecture & Components

**Level:** Beginner · **Time:** ~20 min (concepts – referenced by every later module)

## 1. Controller / agent architecture
```mermaid
flowchart TB
    subgraph CTRL["Jenkins Controller (container: jenkins)"]
        UI["Web UI & REST API"]
        Q["Build Queue"]
        SCH["Scheduler<br/>(matches queue items to executors by label)"]
        CRED[("Credentials store<br/>(encrypted)")]
        PLUG["Plugins"]
        HOME[("JENKINS_HOME<br/>jobs, build history, logs")]
        EX0["Built-in node executors"]
    end
    subgraph AG["Agent (container: jenkins-agent)"]
        EX1["Executor 1"]
        WS[("Workspace")]
    end
    GH[("GitHub")] -- "webhook POST /github-webhook/" --> UI
    UI --> Q --> SCH
    SCH --> EX0
    SCH -- "WebSocket / remoting" --> EX1
    EX1 -- "git clone" --> GH
    CTRL -- "commit status ✔/✖" --> GH
```

| Component | What it is | In this lab |
|---|---|---|
| **Controller** (formerly "master") | Brain: UI, configuration, scheduling, storing results | `jenkins` container |
| **Agent** (formerly "slave") | Machine/container that runs build steps | Built-in node + optional `jenkins-agent` (Module 03) |
| **Node** | Any machine that can run builds (controller's built-in node or an agent) | Manage Jenkins → Nodes |
| **Executor** | A build slot on a node; N executors = N parallel builds | 2 on built-in, 1 on agent |
| **Label** | Tag on a node used to choose where a stage runs | `python`, `built-in` |
| **Workspace** | Directory where a build checks out and works on code | `/var/jenkins_home/workspace/<job>` |
| **Job / Project** | A configured task: Freestyle, Pipeline, Multibranch Pipeline… | Module 03 |
| **Build** | One run of a job, numbered #1, #2… with logs, artifacts, test results | Module 09 |
| **Pipeline** | Job defined as code (`Jenkinsfile`, Groovy DSL) | [`Jenkinsfile`](../../../03-jenkins-poc/Jenkinsfile) |
| **Plugin** | Extension adding features (Git, GitHub, JUnit…) | [`plugins.txt`](../../../03-jenkins-poc/jenkins/plugins.txt) |
| **Credentials** | Encrypted secrets usable by jobs without exposing them | Module 04 |
| **Trigger** | What starts a build: manual, webhook, poll SCM, cron, upstream job | Module 03, 05 |

## 2. Pipeline execution internals
- The **Jenkinsfile is Groovy**, executed by the controller in a sandboxed **CPS (continuation-passing style)** engine – that's why pipelines **survive a controller restart** and why some plain Groovy (e.g. non-serializable objects) is restricted.
- **Steps** like `sh`, `junit` or `docker build` are sent to the **executor** chosen by `agent`; the controller orchestrates, the agent does the heavy work.
- **Declarative** (`pipeline { ... }`, used here) vs **Scripted** (`node { ... }`): Declarative is structured, validated before running and easier to read; Scripted is plain Groovy, more flexible. Declarative allows `script { }` blocks for small bits of Groovy.

## 3. Job types
| Type | Configured in | Use |
|---|---|---|
| Freestyle | UI forms | Simple legacy jobs (avoid for new work) |
| **Pipeline** | Jenkinsfile (inline or from SCM) | One branch, one pipeline – Module 05 |
| **Multibranch Pipeline** | Jenkinsfile in each branch | Automatically creates a job per branch **and per pull request** – Module 06 |
| Organization Folder | GitHub org scan | Every repo with a Jenkinsfile becomes a Multibranch job |

## 4. How the four repos relate
```mermaid
flowchart LR
    R1["Repo 1 Docker<br/>Dockerfile patterns"] --> R2["Repo 2 DevOps<br/>environments, k8s, monitoring"] --> R3["<b>Repo 3 Jenkins + GitHub</b><br/>this Jenkins instance"] --> R4["Repo 4 End-to-end CI/CD<br/>runs ON this Jenkins"]
    style R3 fill:#d33833,color:#fff
```
The Jenkins you build here (with Docker CLI and kubectl pre-installed) is **reused by Repo 4**.

➡️ Next: [Module 03 – Jobs, Agents, Triggers & Pipelines](03-jobs-agents-triggers.md)
