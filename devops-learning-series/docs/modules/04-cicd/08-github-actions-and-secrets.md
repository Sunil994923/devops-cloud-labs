# Module 08 (optional) – GitHub Secrets & the Same Flow on GitHub Actions

**Level:** Intermediate · **Time:** ~15 min · **File:** [`.github/workflows/publish-dockerhub.yml`](../../../04-cicd-poc/.github/workflows/publish-dockerhub.yml)

## 1. Why include this?
Jenkins is this repo's CI/CD engine, but many teams use GitHub Actions. Knowing both – and how each stores credentials – is a common interview topic.

| | Jenkins (this repo) | GitHub Actions |
|---|---|---|
| Where secrets live | Jenkins Credentials (encrypted in `JENKINS_HOME`) | **GitHub Secrets** (encrypted by GitHub, per repo/org/environment) |
| How a job gets them | `withCredentials([...])` / `credentials('id')` | `${{ secrets.NAME }}` |
| Masking in logs | ✅ `****` | ✅ `***` |
| Runs on | your machine | GitHub-hosted runner (free minutes) or self-hosted |

## 2. Set up GitHub Secrets
Repository → **Settings → Secrets and variables → Actions → New repository secret**
| Name | Value |
|---|---|
| `DOCKERHUB_USERNAME` | your Docker Hub username |
| `DOCKERHUB_TOKEN` | Docker Hub access token (Read & Write) – **not** your password |

Secrets can't be read back in the UI and aren't passed to workflows triggered from forks.

## 3. Run it
**Actions → "Optional - test & publish to Docker Hub" → Run workflow.** The job runs tests and quality gates, logs in with the secrets, and pushes `cicd-demo-app:gha-<run>` to Docker Hub.

> 💰 The workflow only runs when you start it manually (`workflow_dispatch`), so it never uses Actions minutes on its own. One run takes ~2 min of the 2,000 free minutes/month for private repos.

## 4. Errors
| Error | Fix |
|---|---|
| `Add DOCKERHUB_USERNAME and DOCKERHUB_TOKEN ...` | Secrets missing or misspelled |
| `denied: requested access to the resource is denied` | Token lacks *Write*, or wrong username |
| Workflow not listed | It's on a branch other than the default branch; merge to `main` |
