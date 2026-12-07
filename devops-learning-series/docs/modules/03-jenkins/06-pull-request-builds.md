# Module 06 – Pull Request–Based Build Triggers (Multibranch Pipeline)

**Level:** Intermediate · **Time:** ~40 min · **Prerequisite:** Modules 04 and 05 (credentials + webhook)

## Learning objectives
- Build every branch and pull request automatically with a Multibranch Pipeline.
- Report build results back to the PR as a GitHub status check.
- Keep deployment restricted to `main`.

---

## 1. What & why
A **Multibranch Pipeline** scans the repository and creates one sub-job for **each branch** and **each pull request** that contains a `Jenkinsfile`. Reviewers then see **"Jenkins: ✔ This commit looks good"** on the PR *before* merging – broken code never reaches `main`.

## 2. How it works
```mermaid
sequenceDiagram
    actor Dev
    participant GH as GitHub
    participant J as Jenkins (Multibranch)
    participant PR as Job "PR-7"
    Dev->>GH: push branch feature/x, open PR #7
    GH->>J: webhook pull_request (opened)
    J->>J: branch source scan → create/update job PR-7
    J->>PR: build (merges PR head with main by default)
    PR->>GH: commit status "pending"
    PR->>PR: Lint → Test → Build image (Deploy skipped: CHANGE_ID set)
    PR->>GH: commit status "success" ✔ / "failure" ✖
    Dev->>GH: Merge (after green check + review)
    GH->>J: webhook push (main) → job "main" builds and deploys
```
Environment variables Jenkins sets in Multibranch builds:
| Variable | Branch build | PR build |
|---|---|---|
| `BRANCH_NAME` | `main`, `feature/x` | `PR-7` |
| `CHANGE_ID` | – | `7` |
| `CHANGE_TARGET` | – | `main` |
| `CHANGE_AUTHOR`, `CHANGE_TITLE`, `CHANGE_URL` | – | PR metadata |

The [`Jenkinsfile`](../../../03-jenkins-poc/Jenkinsfile) uses `isDeployable()` → `BRANCH_NAME == 'main' && !CHANGE_ID`, so **PRs and feature branches build and test, but only `main` deploys.**

---

## 3. Hands-on

### Step 1 – Create the Multibranch job
**New Item** → `jenkins-github-integration-poc-multibranch` → **Multibranch Pipeline** → OK

| Section | Setting |
|---|---|
| Branch Sources → Add source → **GitHub** | Credentials: `github-pat` · Repository HTTPS URL: `https://github.com/Sunil994923/devops-cloud-labs/tree/main/devops-learning-series` → **Validate** ("Credentials ok. Connected to …") |
| Behaviours | *Discover branches*: All branches · *Discover pull requests from origin*: **Merging the pull request with the current target branch revision** · (Fork PRs: "From users with Admin or Write permission" – safety: never build untrusted fork code with secrets) |
| Build Configuration | Mode: by Jenkinsfile · Script Path: `devops-learning-series/03-jenkins-poc/Jenkinsfile` |
| Scan Repository Triggers | ✅ Periodically if not otherwise run: 1 hour (safety net if a webhook is missed) |
| Orphaned Item Strategy | Discard old items: days to keep 7 |

**Save** → Jenkins scans the repo → a job `main` appears and builds.

> To avoid double builds, disable the trigger on the single-branch job from Module 05 (or delete that job) – both would react to the same webhook.

### Step 2 – Open a pull request
```bash
git switch -c feature/multiply
```
Add a multiply endpoint to `app/app.py`:
```python
@app.get("/api/multiply")
def api_multiply():
    nums = _numbers()
    if nums is None:
        return jsonify(error="query parameters a and b must be numbers"), 400
    return jsonify(result=nums[0] * nums[1])
```
and a test to `app/tests/test_app.py`:
```python
def test_api_multiply(client):
    assert client.get("/api/multiply?a=3&b=4").get_json() == {"result": 12.0}
```
```bash
git commit -am "feat: add multiply endpoint"
git push -u origin feature/multiply
gh pr create --fill          # or open the PR in the GitHub UI
```

### Step 3 – Watch
- Jenkins: new jobs **`feature/multiply`** and **`PR-1`** (numbers vary). In `PR-1` the console shows `Branch: PR-1 | PR: 1` and stages **Deploy** and **Verify** are **skipped**.
- GitHub PR page → **Checks**: `continuous-integration/jenkins/pr-merge — This commit looks good` ✔.

### Step 4 – Red build blocks the PR
Push a commit that breaks a test (e.g. expect `13.0`). The PR status turns ✖ and the **Test Result** page in Jenkins shows exactly which assertion failed. Fix and push again → ✔.

### Step 5 – Merge → deploy
Merge the PR on GitHub. The webhook triggers the `main` job, which **deploys**:
```bash
curl "http://localhost:5001/api/multiply?a=6&b=7"        # {"result": 42.0}
```
The PR job is removed automatically after the PR closes (orphaned item strategy).

> 🔒 **Optional "required check":** on a team you'd make the Jenkins status *required* in a branch protection rule so nobody can merge red PRs. Branch protection for **private** repos needs a paid GitHub plan – on the free plan, apply the rule by convention.

## 4. Verification
- [ ] `PR-N` job built without deploying.
- [ ] The PR shows a Jenkins status check that changed from ✖ to ✔.
- [ ] Merging deployed the new endpoint via the `main` job.

## 5. Common errors
| Symptom | Fix |
|---|---|
| Scan log: `Could not find any GitHub repository` / 401 | `github-pat` invalid or lacks access to the repo |
| PR job never appears | PR discovery behaviour missing; webhook lacks *Pull requests* event; run **Scan Repository Now** |
| No status on the PR | Token lacks **Commit statuses: Read and write** |
| `GitHub API rate limit` messages | Fine-grained PAT has 5,000 req/h; reduce scan frequency; GitHub App raises limits |
| PR build uses old code | It builds the *merge* of PR + target branch; rebase/merge `main` into the branch if needed |

➡️ Next: [Module 07 – The Jenkinsfile Explained](07-jenkinsfile-explained.md)
