# Module 02 – Setup: Connect This Repo to Jenkins

**Level:** Intermediate · **Time:** ~30 min · **Prerequisite:** Jenkins from `jenkins-github-integration-poc` is running and the `github-pat` credential exists (Repo 3, Modules 01 + 04)

## Step 1 – Start the local container registry
```bash
git clone https://github.com/Sunil994923/end-to-end-cicd-pipeline-poc.git
cd end-to-end-cicd-pipeline-poc
docker compose -f infra/docker-compose.registry.yml up -d
curl http://localhost:5000/v2/_catalog          # {"repositories":[]}
```

## Step 2 – Give the GitHub token access to this repo
GitHub → Settings → Developer settings → Fine-grained tokens → `jenkins-local-lab` → **Repository access** → add `end-to-end-cicd-pipeline-poc` (same permissions as in Repo 3). No Jenkins change is needed – the credential ID stays `github-pat`.

## Step 3 – Create the pipeline job
Jenkins → **New Item** → `end-to-end-cicd` → **Pipeline** → OK

| Field | Value |
|---|---|
| Triggers | ✅ GitHub hook trigger for GITScm polling |
| Definition | Pipeline script from SCM |
| SCM / Repository URL | Git · `https://github.com/Sunil994923/end-to-end-cicd-pipeline-poc.git` |
| Credentials | `github-pat` |
| Branch Specifier | `*/main` |
| Script Path | `Jenkinsfile` |

**Save → Build Now.** The first build uses the parameter defaults (`docker`, `localhost:5000`). From the second build on, use **Build with Parameters**.
*(Prefer PR builds? Create a **Multibranch Pipeline** exactly as in Repo 3 Module 06 – the Jenkinsfile already skips tagging, pushing and deployment for PRs and feature branches.)*

## Step 4 – Webhook (automatic builds on push)
Repo → **Settings → Webhooks → Add webhook** → Payload URL = the **same smee URL** used for Repo 3, content type `application/json`, same secret, events *Pushes* + *Pull requests*. Jenkins matches the payload to jobs by repository URL, so one relay serves both repos.

## Step 5 – Optional credentials
| When | Credential to add (Manage Jenkins → Credentials → Global) |
|---|---|
| `REGISTRY=docker.io/<user>` | **Username with password**, ID `registry-credentials`: Docker Hub username + **access token** (Account settings → Personal access tokens → Read & Write) |
| `DEPLOY_TARGET=kubernetes` | **Secret file**, ID `kubeconfig` – see Step 6 |

## Step 6 – Kubernetes access for Jenkins (only for `DEPLOY_TARGET=kubernetes`)
1. Enable a local cluster: Docker Desktop → Settings → Kubernetes → *Enable Kubernetes* (or kind – see [Module 05](05-deployment-docker-and-kubernetes.md)).
2. Export a kubeconfig that contains **only** that cluster:
   ```bash
   kubectl config use-context docker-desktop
   kubectl config view --minify --flatten > docker-desktop.kubeconfig     # *.kubeconfig is git-ignored
   ```
   The server address is `https://kubernetes.docker.internal:6443`. The Jenkins compose file in Repo 3 maps that name to the Docker host (`extra_hosts`), so the same file works inside the Jenkins container.
3. Upload `docker-desktop.kubeconfig` as **Secret file** with ID `kubeconfig`, then delete the local copy.
4. Check from Jenkins:
   ```bash
   docker cp docker-desktop.kubeconfig jenkins:/tmp/kc && \
   docker exec jenkins kubectl --kubeconfig /tmp/kc get nodes && docker exec jenkins rm /tmp/kc
   ```
   **Expected:** `docker-desktop   Ready   control-plane ...`

## Step 7 – First run
**Build with Parameters** → defaults → **Build**. Expected end of the console:
```
    PASS running version = 1.0.0-2-3fce1da
==> HEALTHY
✅ Deployed localhost:5000/cicd-demo-app:1.0.0-2-3fce1da to docker and verified it.
```
```bash
curl http://localhost:8000/
# {"build":"2","environment":"docker","git_commit":"3fce1da","service":"cicd-demo-app","version":"1.0.0-2-3fce1da"}
curl http://localhost:5000/v2/cicd-demo-app/tags/list
# {"name":"cicd-demo-app","tags":["latest","1.0.0-2-3fce1da","sha-3fce1da"]}
```

## Common setup errors
| Error | Fix |
|---|---|
| `Could not find credentials entry with ID 'kubeconfig'` | Only needed for `kubernetes`; add the Secret file or choose `docker` |
| `dial tcp: lookup kubernetes.docker.internal: no such host` | Update Repo 3 (`git pull`) and `docker compose up -d` so the `extra_hosts` entry exists |
| `Get "http://localhost:5000/v2/": connection refused` on push | Registry not running → Step 1 |
| `No such DSL method 'recordCoverage'` / `'recordIssues'` | The Jenkins image is older than Repo 3's `plugins.txt` → `docker compose build --pull && docker compose up -d` in Repo 3 |

➡️ Next: [Module 03 – The 12 Pipeline Stages](03-pipeline-stages.md)
