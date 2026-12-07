# Module 04 – GitHub Repository Integration, Credentials & Secure Configuration

**Level:** Intermediate · **Time:** ~30 min

## Learning objectives
- Create a least-privilege GitHub token for Jenkins.
- Store it in Jenkins Credentials and understand how Jenkins protects it.
- Connect Jenkins to this **private** repository.

---

## 1. What & why
This repository is **private**, so Jenkins must authenticate to clone it and to report build status back to GitHub. Credentials must **never** be written into Jenkinsfiles, scripts, `.env` files or job descriptions.

| Option | Pros | Cons |
|---|---|---|
| **Fine-grained Personal Access Token (PAT)** *(used here)* | Simple, limited to one repo, expiry date | Tied to your user |
| Classic PAT | Simple | Broad scopes – avoid |
| GitHub App | Best for teams: higher API limits, not tied to a person, short-lived tokens | More setup |
| SSH deploy key | Repo-scoped, read-only possible | Can't report commit statuses |

## 2. How Jenkins stores credentials
- Encrypted with AES using a master key in `JENKINS_HOME/secrets/` (so a backup of `jenkins_home` = secrets → protect backups).
- Referenced in pipelines **by ID only** (`credentials('github-pat')`).
- **Masked** in console output (`****`) when bound with `credentials()` / `withCredentials`.
- Scopes: **System** (Jenkins itself) and **Global** (jobs). Folder-level stores limit which jobs can use a secret.

```mermaid
flowchart LR
    T["GitHub fine-grained PAT"] -->|"pasted once in UI"| CS[("Jenkins Credentials<br/>ID: github-pat<br/>encrypted at rest")]
    CS -->|"git clone (private repo)"| GH[("GitHub")]
    CS -->|"commit status API ✔/✖"| GH
    JF["Jenkinsfile"] -. "refers to ID only" .-> CS
```

---

## 3. Hands-on

### Step 1 – Create a fine-grained token on GitHub
GitHub → **Settings → Developer settings → Personal access tokens → Fine-grained tokens → Generate new token**

| Field | Value |
|---|---|
| Name | `jenkins-local-lab` |
| Expiration | 30–90 days |
| Repository access | **Only select repositories** → `devops-learning-series` |
| Repository permissions | **Contents: Read-only** · **Metadata: Read-only** (automatic) · **Commit statuses: Read and write** · **Pull requests: Read-only** |

Copy the token (`github_pat_...`) – it is shown only once. **Don't paste it anywhere except Jenkins.**

### Step 2 – Store it in Jenkins
**Manage Jenkins → Credentials → System → Global credentials (unrestricted) → Add Credentials**

| Field | Value |
|---|---|
| Kind | **Username with password** |
| Username | your GitHub username (`Sunil994923`) |
| Password | the token |
| ID | `github-pat` ← pipelines reference this |
| Description | GitHub fine-grained PAT for local lab |

(For [`pipelines/05-credentials.groovy`](../../../03-jenkins-poc/pipelines/05-credentials.groovy) also add a **Secret text** with ID `demo-api-token`.)

### Step 3 – Test access with a Pipeline job
**New Item** → `jenkins-github-integration-poc` → **Pipeline** →
- **Definition:** *Pipeline script from SCM* · **SCM:** Git
- **Repository URL:** `https://github.com/Sunil994923/devops-cloud-labs.git`
- **Credentials:** `github-pat`
- **Branch Specifier:** `*/main` · **Script Path:** `devops-learning-series/03-jenkins-poc/Jenkinsfile` (monorepo) or `Jenkinsfile` (lab copy under `devops-labs`)
- **Save → Build Now**

**Expected:** the console shows `Cloning repository https://github.com/...` → `Commit a1b2c3d by ...` and all stages turn green. (If the URL field shows a red error right after you select credentials, the token or permissions are wrong.)

### Step 4 – Run the credentials demo
Create job `05-credentials` from [`pipelines/05-credentials.groovy`](../../../03-jenkins-poc/pipelines/05-credentials.groovy) and run it. In the console:
```
GitHub user is Sunil994923
Token is ****
GitHub API: HTTP 200
Calling an API with token ****
```

## 4. Security checklist
- [ ] Token is fine-grained, limited to the needed repos, has an expiry date.
- [ ] Token exists **only** in Jenkins Credentials (not in `.env`, not in Git).
- [ ] Pipelines use single-quoted `sh '... $VAR ...'` with credentials (no Groovy interpolation of secrets).
- [ ] `jenkins_home` backups are treated as secret.
- [ ] Rotate: when the token expires, edit the `github-pat` credential – no job changes needed.

## 5. Common errors
| Error | Cause / fix |
|---|---|
| `remote: Repository not found` / `Authentication failed` | Token lacks access to this repo, expired, or wrong username |
| `HTTP 403` from GitHub API | Missing *Commit statuses* or *Pull requests* permission |
| `ERROR: Couldn't find any revision to build` | Branch specifier wrong (`*/main`) |
| `Warning: A secret was passed to "sh" using Groovy String interpolation` | Use single quotes: `sh 'cmd $SECRET'` |

➡️ Next: [Module 05 – Webhooks: Automatic Builds on Push](05-webhooks-auto-trigger.md)
