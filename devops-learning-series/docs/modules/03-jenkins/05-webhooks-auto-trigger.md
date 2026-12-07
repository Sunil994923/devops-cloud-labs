# Module 05 – GitHub Webhooks: Jenkins Builds Automatically on Every Push (Part B · optional)

> **Part A (default):** `scripts/create-local-repo.sh` installs a `post-receive` hook that calls Jenkins `git/notifyCommit`. Job 01 uses **Poll SCM** with an empty schedule — no smee or GitHub required.
>
> **This module is Part B** for real GitHub webhooks into local Jenkins.

**Level:** Intermediate · **Time:** ~40 min · **Prerequisite:** Modules 01 and 04 (Part B job exists)

## Learning objectives
- Explain push-based (webhook) vs pull-based (polling) triggering.
- Expose a local Jenkins to GitHub safely with a free relay (optional).
- Demonstrate: `git push` → GitHub → webhook → Jenkins pipeline → deployed app.

---

## 1. What is a webhook?
An **HTTP callback**: when an event happens (push, pull request…), GitHub sends an HTTP `POST` with a JSON payload to a URL you configure. Jenkins' GitHub plugin listens at **`/github-webhook/`**, reads the repository URL from the payload and triggers every job configured for that repository.

## 2. Why webhooks instead of polling?
| | Polling (`pollSCM`) | Webhook |
|---|---|---|
| Latency | Up to the poll interval (minutes) | Seconds |
| Load | Jenkins asks Git every N minutes for every job | GitHub calls only when something changed |
| Network | Jenkins → GitHub (outbound only) | GitHub → Jenkins (Jenkins must be reachable) |

## 3. How it works here – the local-network problem
GitHub cannot reach `http://localhost:8080`. A free relay solves it without opening your router or firewall:

```mermaid
sequenceDiagram
    autonumber
    actor Dev as Developer
    participant GH as GitHub
    participant Smee as smee.io channel (public relay)
    participant SC as smee-client (container)
    participant J as Jenkins /github-webhook/
    participant P as Pipeline
    Dev->>GH: git push origin main
    GH->>Smee: POST webhook (push event, JSON)
    SC->>Smee: holds a long-lived connection (outbound)
    Smee-->>SC: forwards event
    SC->>J: POST http://jenkins:8080/github-webhook/
    J->>J: GitHub plugin matches repo URL → job with "GitHub hook trigger"
    J->>P: Build #N "Started by GitHub push by Sunil994923"
    P->>GH: git clone (github-pat)
    P->>P: Lint → Test → Build image → Deploy → Verify
```
- The `smee` service in [`docker-compose.yml`](../../../03-jenkins-poc/docker-compose.yml) runs the official `smee-client` and only makes **outbound** connections.
- ⚠️ **Privacy:** anyone who knows your random smee URL can read the webhook payloads (repo name, commit messages, author). Don't share the URL; for sensitive code use **polling** (fully local) or a private tunnel. Add a **webhook secret** (step 3) so Jenkins rejects forged requests.

## 4. Real-world usage
Production Jenkins is reachable by GitHub directly (public HTTPS endpoint, IP allow-list for GitHub's hook ranges, or a GitHub App), so the relay is not needed there – the job configuration is identical.

---

## 5. Hands-on

### Step 1 – Create a relay channel
Open https://smee.io/new → copy the URL (e.g. `https://smee.io/AbC123xyz`) into `.env`:
```
SMEE_URL=https://smee.io/AbC123xyz
```
```bash
docker compose --profile webhook up -d
docker compose logs smee        # "Forwarding https://smee.io/AbC123xyz to http://jenkins:8080/github-webhook/"
```

### Step 2 – Add the webhook on GitHub
Repository → **Settings → Webhooks → Add webhook**

| Field | Value |
|---|---|
| Payload URL | your smee URL |
| Content type | `application/json` |
| Secret | a random string (generate: `python -c "import secrets; print(secrets.token_hex(20))"`) |
| Which events? | **Let me select individual events** → ✅ Pushes ✅ Pull requests |
| Active | ✅ |

GitHub sends a `ping` event; the webhook page shows a green ✔ under **Recent Deliveries**.

### Step 3 – Tell Jenkins to verify the secret
1. **Manage Jenkins → Credentials → Global → Add** → Kind **Secret text** → Secret = the same webhook secret → ID `github-webhook-secret`.
2. **Manage Jenkins → System → GitHub → Advanced… → Shared secrets → Add** → choose `github-webhook-secret` → **Save**.
Jenkins now checks the `X-Hub-Signature-256` HMAC header and rejects payloads that aren't signed with your secret.

### Step 4 – Enable the trigger on the job
Job `jenkins-github-integration-poc` → **Configure → Triggers** → ✅ **GitHub hook trigger for GITScm polling** → **Save**.
(Equivalent in code: `triggers { githubPush() }` inside `pipeline { }`.)

### Step 5 – Demonstrate the full flow 🎬
```bash
# change the message in app/app.py:  message="Deployed by Jenkins!"  ->  "Deployed by Jenkins via webhook!"
git commit -am "feat: webhook demo"
git push origin main
```
Within seconds:
1. GitHub → Settings → Webhooks → **Recent Deliveries**: a `push` delivery with response **200**.
2. `docker compose logs smee` → `POST http://jenkins:8080/github-webhook/ - 200`.
3. Jenkins: a new build appears – cause **"Started by GitHub push by Sunil994923"**.
4. After the pipeline finishes:
```bash
curl http://localhost:5001/
# {"git_commit":"<your new sha>","jenkins_build":"<N>","message":"Deployed by Jenkins via webhook!",...}
```
The `git_commit` in the response equals `git rev-parse --short HEAD` – proof that the code you pushed is running.

### Alternative without any external service: polling
Job → Configure → Triggers → ✅ **Poll SCM** → schedule `H/2 * * * *`. Jenkins checks GitHub every ~2 minutes; the build cause is *"Started by an SCM change"*.

## 6. Verification
- [ ] Webhook delivery shows HTTP 200 on GitHub.
- [ ] Build cause is "Started by GitHub push".
- [ ] `curl localhost:5001/` shows the commit you just pushed.

## 7. Common errors
| Symptom | Cause / fix |
|---|---|
| Delivery OK on GitHub, no build | Trigger checkbox not enabled, or job's repo URL differs from the pushed repo (`.git` suffix, http vs https) |
| Jenkins log: `Received POST from ... but no job matched` | Same as above; job must have run once manually so Jenkins knows its SCM |
| GitHub delivery error `failed to connect` | smee URL wrong in GitHub; or the channel isn't running |
| `smee-relay` keeps restarting / logs show a usage or URL error | `SMEE_URL` is empty or wrong in `.env` → set it, then `docker compose --profile webhook up -d` |
| Jenkins rejects payload (`signature mismatch` / 4xx) | Webhook secret on GitHub ≠ Jenkins shared secret |
| Build triggered twice | Both Poll SCM and webhook enabled – keep only one |

➡️ Next: [Module 06 – Pull Request Builds](06-pull-request-builds.md)
