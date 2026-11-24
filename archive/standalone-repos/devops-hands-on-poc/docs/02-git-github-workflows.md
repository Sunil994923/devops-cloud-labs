# Module 02 – Git, GitHub Workflows, Source Code Management & Branching

**Level:** Beginner→Intermediate · **Time:** ~60 min

> **Part A (PDFs / local path):** use a bare repository under `../git-server/` as the remote and the pre-push CI hook from Module 03. **Part B (optional):** push to GitHub and open pull requests there — same Git commands, different remote URL.

## Learning objectives
- Use the everyday Git commands confidently and explain what they do internally.
- Compare branching strategies (GitHub Flow, Git Flow, trunk-based).
- Run a complete feature-branch → review → merge → release-tag cycle (local remote or GitHub).
- Resolve a merge conflict and undo mistakes safely.

---

## 1. What is source code management (SCM)?
A system that records **every change** to files, **who** made it, **when** and **why**, and lets many people work in parallel. **Git** is the distributed SCM tool; **GitHub** hosts Git repositories and adds collaboration (pull requests, reviews, Actions, Issues).

## 2. Why?
- History & accountability (`git log`, `git blame`).
- Safe parallel work (branches).
- Code review before changes reach `main` (pull requests).
- Single source of truth for **everything**: code, Dockerfiles, Kubernetes YAML, pipelines, docs (GitOps).

## 3. How Git works internally
```mermaid
flowchart LR
    WD["Working directory<br/>(your files)"] -- "git add" --> IDX["Staging area<br/>(index)"]
    IDX -- "git commit" --> LOCAL[("Local repository<br/>.git/")]
    LOCAL -- "git push" --> REMOTE[("Remote<br/>GitHub")]
    REMOTE -- "git fetch / pull" --> LOCAL
    LOCAL -- "git switch / restore" --> WD
```
- A **commit** is a snapshot of the project plus metadata (author, message, parent commit), identified by a SHA-1 hash.
- A **branch** is just a **movable pointer** to a commit (a 41-byte file in `.git/refs/heads/`) – which is why branching is instant.
- `HEAD` points to the branch you are on.
- **Merge** creates a commit with two parents; **rebase** replays your commits on top of another branch (linear history, rewrites hashes – never rebase shared branches).

## 4. Branching strategies
| Strategy | How | Best for |
|---|---|---|
| **GitHub Flow** *(used in this repo)* | `main` always deployable; short-lived `feature/*` branches → PR → merge → deploy | Most teams, continuous delivery |
| **Git Flow** | `main` (releases), `develop` (integration), `feature/*`, `release/*`, `hotfix/*` | Versioned products with scheduled releases |
| **Trunk-based** | Everyone commits to `main` (or branches < 1 day) behind **feature flags** | High-performing teams with strong CI |

```mermaid
gitGraph
    commit id: "v1.0.0"
    branch feature/add-task-limit
    checkout feature/add-task-limit
    commit id: "feat: limit"
    commit id: "test: limit"
    checkout main
    merge feature/add-task-limit id: "PR #1"
    branch hotfix/fix-limit
    commit id: "fix: off-by-one"
    checkout main
    merge hotfix/fix-limit id: "PR #2"
    commit id: "v1.1.0" tag: "v1.1.0"
```

### Naming conventions used here
| Item | Convention | Example |
|---|---|---|
| Feature branch | `feature/<short-description>` | `feature/task-limit` |
| Bug fix | `fix/<description>` / `hotfix/<description>` | `hotfix/health-timeout` |
| Commit message | [Conventional Commits](https://www.conventionalcommits.org): `type: summary` | `feat: add MAX_TASKS limit` |
| Release tag | Semantic Versioning `vMAJOR.MINOR.PATCH` | `v1.1.0` |

**SemVer:** MAJOR = breaking change, MINOR = new feature (backwards compatible), PATCH = bug fix.

---

## 5. Hands-on

### Step 1 – Configure Git (once per machine)
```bash
git config --global user.name  "Your Name"
git config --global user.email "your-github-username@users.noreply.github.com"   # keeps your email private
git config --global init.defaultBranch main
git config --global pull.rebase false
```

### Step 2 – Feature branch workflow
```bash
git switch main && git pull
git switch -c feature/task-done-endpoint
# make a small change, e.g. add a comment in app/app.py
git status                   # red = modified, not staged
git diff                     # what changed
git add app/app.py
git status                   # green = staged
git commit -m "feat: prepare task done endpoint"
git log --oneline --graph -5
git push -u origin feature/task-done-endpoint
```
On GitHub: **Compare & pull request** → fill in the template → the **CI** workflow runs → review → **Squash and merge** → delete the branch.

```bash
git switch main && git pull
git branch -d feature/task-done-endpoint
```

### Step 3 – Create and resolve a merge conflict (practice safely)
```bash
git switch -c practice/a
sed -i 's/MAX_TASKS=1000/MAX_TASKS=2000/' environments/dev.env.example && git commit -am "chore: a"
git switch main
git switch -c practice/b
sed -i 's/MAX_TASKS=1000/MAX_TASKS=3000/' environments/dev.env.example && git commit -am "chore: b"
git merge practice/a
# CONFLICT (content): Merge conflict in environments/dev.env.example
```
Open the file – Git shows both versions:
```
<<<<<<< HEAD
MAX_TASKS=3000
=======
MAX_TASKS=2000
>>>>>>> practice/a
```
Keep the correct line, delete the markers, then:
```bash
git add environments/dev.env.example
git commit -m "merge: resolve MAX_TASKS conflict"
git switch main && git branch -D practice/a practice/b      # throw away the practice branches
```

### Step 4 – Release tagging
```bash
git tag -a v1.0.0 -m "First release"
git push origin v1.0.0
git tag -l
```
Then on GitHub: **Releases → Draft a new release** → choose the tag → **Generate release notes**.

### Step 5 – Undoing things (know which is safe)
| Situation | Command | Safe on shared branches? |
|---|---|---|
| Discard local edits to a file | `git restore <file>` | ✅ (local only) |
| Unstage a file | `git restore --staged <file>` | ✅ |
| Fix the last commit message (not pushed) | `git commit --amend` | ❌ if already pushed |
| Undo a pushed commit | `git revert <sha>` (new commit that reverses it) | ✅ **preferred** |
| Move branch back (not pushed) | `git reset --soft HEAD~1` | ❌ if pushed |
| Save work temporarily | `git stash` / `git stash pop` | ✅ |

### Step 6 – Protecting `main`
On a team, configure **Settings → Branches/Rules → protect `main`**: require a pull request, require the `CI` status check to pass, block force-pushes.
> 💰 For **private** repos, branch protection rules and rulesets need a paid GitHub plan (Pro/Team). On the free plan, follow the same rules by convention or make the repo public. Nothing in this repo requires them.

### Step 7 – `.gitignore` and secrets hygiene
```bash
cat .gitignore                       # .env, *.env, terraform state, kubeconfigs ...
git check-ignore -v environments/dev.env      # shows which rule ignores it
```
If you ever commit a secret: **revoke/rotate it immediately** – deleting it in a later commit does not remove it from history.

---

## 6. Verification
- [ ] You opened and merged a PR with a green CI check.
- [ ] You resolved a merge conflict.
- [ ] You created and pushed a SemVer tag.
- [ ] You can explain `revert` vs `reset`.

## 7. Common errors
| Error | Fix |
|---|---|
| `! [rejected] main -> main (fetch first)` | Someone pushed first: `git pull` (resolve conflicts), then push |
| `fatal: not a git repository` | `cd` into the repo folder |
| `error: Your local changes would be overwritten by checkout` | `git stash`, switch, `git stash pop` |
| `Permission denied (publickey)` / `403` | Use HTTPS + `gh auth login`, or add your SSH key to GitHub |
| Committed to `main` by mistake (not pushed) | `git switch -c feature/x` (keeps commit), then `git switch main && git reset --hard origin/main` |
| `detached HEAD` | `git switch -c new-branch` to keep work, or `git switch main` |

➡️ Next: [Module 03 – Build & Deployment Automation](03-build-and-deploy-automation.md)
