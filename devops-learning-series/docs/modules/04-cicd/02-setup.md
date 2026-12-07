# Module 02 – Setup: Connect This Repo to Jenkins

**Level:** Intermediate · **Time:** ~30 min · **Prerequisite:** Jenkins from `03-jenkins-poc` (monorepo) is running ([Repo 3 Quick start / Module 01](https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series/03-jenkins-poc#quick-start))

**Part A (default)** uses a local bare Git repository — the same pattern as Repo 3. **Part B (optional)** uses GitHub + webhook/smee + `github-pat`.

## Step 1 – Start the local container registry
```bash
git clone https://github.com/Sunil994923/devops-cloud-labs.git
# Prefer a lab copy (do not git-init inside the monorepo for labs):
cp -r devops-cloud-labs/devops-learning-series/04-cicd-poc /c/Sunil/devops-labs/
cd /c/Sunil/devops-labs/04-cicd-poc
cp .env.example .env
docker compose -f infra/docker-compose.registry.yml up -d
curl.exe http://localhost:5000/v2/_catalog          # {"repositories":[]}
```

## Step 2 – Part A: local Git server (recommended)

From this project folder (Git Bash), with Jenkins already up:

```bash
bash scripts/create-local-repo.sh cicd-poc
# Creates ../git-server/cicd-poc.git with a post-receive hook that calls
# http://localhost:8080/git/notifyCommit?url=file:///git/cicd-poc.git

git remote add local ../git-server/cicd-poc.git
git push -u local main
```

Inside the Jenkins container the bare repo is visible as `file:///git/cicd-poc.git` (Repo 3 compose mounts the git-server directory).

## Step 3 – Create the pipeline job
Jenkins → **New Item** → `cicd-poc` (or `end-to-end-cicd`) → **Pipeline** → OK

### Part A fields (local Git)

| Field | Value |
|---|---|
| Definition | Pipeline script from SCM |
| SCM / Repository URL | Git · `file:///git/cicd-poc.git` |
| Credentials | *(none)* |
| Branch Specifier | `*/main` |
| Script Path | `Jenkinsfile` |
| Build Triggers | **Poll SCM**, schedule left **empty** (the post-receive hook triggers polling) |

**Save → Build Now.** Later builds: **Build with Parameters**.

### Part B fields (optional GitHub)

| Field | Value |
|---|---|
| Triggers | GitHub hook trigger for GITScm polling |
| Repository URL | `https://github.com/Sunil994923/devops-cloud-labs.git` |
| Credentials | `github-pat` (create in Repo 3 Module 04 if needed) |
| Branch Specifier | `*/main` |
| Script Path | `devops-learning-series/04-cicd-poc/Jenkinsfile` (monorepo checkout) **or** `Jenkinsfile` (lab copy) |

Extend the fine-grained PAT to the monorepo, then add a webhook using the same smee URL as Repo 3 (Module 05). Prefer Multibranch? Same as Repo 3 Module 06 — the Jenkinsfile skips deploy for PRs/feature branches. If Script Path is `devops-learning-series/04-cicd-poc/Jenkinsfile`, wrap pipeline work with `dir('devops-learning-series/04-cicd-poc')` or use a lab copy so Script Path stays `Jenkinsfile`.

## Step 4 – Optional credentials
| When | Credential to add (Manage Jenkins → Credentials → Global) |
|---|---|
| `REGISTRY=docker.io/<user>` | **Username with password**, ID `registry-credentials`: Docker Hub username + **access token** |
| `DEPLOY_TARGET=kubernetes` | **Secret file**, ID `kubeconfig` – see Step 5 |

## Step 5 – Kubernetes access for Jenkins (only for `DEPLOY_TARGET=kubernetes`)
1. Enable a local cluster: Docker Desktop → Settings → Kubernetes → *Enable Kubernetes* (or kind – see [Module 05](05-deployment-docker-and-kubernetes.md)).
2. Export a kubeconfig that contains **only** that cluster:
   ```bash
   kubectl config use-context docker-desktop
   kubectl config view --minify --flatten > docker-desktop.kubeconfig     # *.kubeconfig is git-ignored
   ```
   The server address is `https://kubernetes.docker.internal:6443`. Repo 3 compose maps that name to the Docker host (`extra_hosts`).
3. Upload `docker-desktop.kubeconfig` as **Secret file** with ID `kubeconfig`, then delete the local copy.
4. Check from Jenkins:
   ```bash
   docker cp docker-desktop.kubeconfig jenkins:/tmp/kc && \
   docker exec jenkins kubectl --kubeconfig /tmp/kc get nodes && docker exec jenkins rm /tmp/kc
   ```

## Step 6 – First run
**Build with Parameters** → defaults → **Build**. Expected end of the console:
```
    PASS running version = 1.0.0-2-3fce1da
==> HEALTHY
```
```bash
curl.exe http://localhost:8000/
curl.exe http://localhost:5000/v2/cicd-demo-app/tags/list
```

Also exercise:
- `SIMULATE_BAD_RELEASE=true` → automatic rollback
- `ROLLBACK_TO_TAG=<previous tag>` → manual rollback

## Common setup errors
| Error | Fix |
|---|---|
| `Could not find credentials entry with ID 'kubeconfig'` | Only needed for `kubernetes`; add the Secret file or choose `docker` |
| `dial tcp: lookup kubernetes.docker.internal: no such host` | Update Repo 3 and `docker compose up -d` so `extra_hosts` exists |
| `Get "http://localhost:5000/v2/": connection refused` on push | Registry not running → Step 1 |
| `No such DSL method 'recordCoverage'` / `'recordIssues'` | Rebuild Repo 3 image from current `plugins.txt` |
| post-receive warning / job never starts | Job must use Poll SCM (empty schedule) and the exact `file:///git/cicd-poc.git` URL |

➡️ Next: [Module 03 – The 12 Pipeline Stages](03-pipeline-stages.md)
