# Module 04 – Dev, QA & Production Environments · Environment Variables · Configuration Management

**Level:** Intermediate · **Time:** ~45 min · **Files:** [`app/config.py`](../../../02-devops-poc/app/config.py), [`environments/*.env.example`](../../../02-devops-poc/environments), [`docker-compose.yml`](../../../02-devops-poc/docker-compose.yml)

## Learning objectives
- Explain the purpose of dev, QA and production environments.
- Separate **code** from **configuration** and **secrets**.
- Use feature flags and fail-fast configuration validation.

---

## 1. What are environments?
| Environment | Who uses it | Characteristics in this repo |
|---|---|---|
| **dev** | Developers | `LOG_LEVEL=DEBUG`, debug endpoints on, new features on, port 8001 |
| **qa** (test/staging) | Testers, automated tests | Production-like, debug endpoints on for reproducing bugs, port 8002 |
| **prod** | Real users | `LOG_LEVEL=WARNING`, debug endpoints **forbidden**, feature flag off, `SECRET_KEY` **required**, port 8003 |

Changes flow **dev → qa → prod**. Each stage is a gate.

## 2. Why separate configuration from code?
The [12-Factor App](https://12factor.net/config) rule: *store config in the environment*. Then:
- The **same image** runs everywhere (no "prod build" vs "dev build").
- Changing config needs no rebuild.
- Secrets stay out of Git and out of images.

| Type | Example | Where it lives |
|---|---|---|
| Code | `app.py` | Git, baked into the image |
| Config (non-secret) | `LOG_LEVEL`, `MAX_TASKS`, feature flags | `environments/*.env` (Compose), ConfigMap (Kubernetes) |
| Secrets | `SECRET_KEY`, DB passwords, API tokens | git-ignored `.env`, Kubernetes Secret, Jenkins Credentials, GitHub Secrets, Vault |

## 3. How it works internally
```mermaid
flowchart LR
    EX["environments/prod.env.example<br/>(committed, placeholders)"] -- "cp (deploy.sh)" --> ENV["environments/prod.env<br/>(git-ignored, real values)"]
    ENV -- "docker compose --env-file / env_file" --> C["container environment<br/>APP_ENV=prod ..."]
    C --> CFG["config.py<br/>Config().validate()"]
    CFG -- valid --> RUN["app starts"]
    CFG -- invalid --> FAIL["ConfigError → container exits<br/>(fail fast)"]
```
- `docker compose --env-file environments/dev.env` fills `${HOST_PORT}`, `${APP_ENV}` **in the compose file**.
- `env_file: environments/${APP_ENV}.env` injects the variables **into the container**.
- `config.py` reads `os.environ`, converts types (`"true"` → `True`, `"100"` → `100`) and **validates**: in prod, a missing or placeholder `SECRET_KEY`, or enabled debug endpoints, stop the app at startup with a clear error.
- **Feature flags** (`FEATURE_NEW_GREETING`) turn features on per environment without redeploying code – the basis of trunk-based development and gradual rollouts.

## 4. Real-world usage
- Kubernetes ConfigMaps/Secrets (Module 08), AWS Parameter Store/Secrets Manager, Azure Key Vault, HashiCorp Vault.
- Feature-flag services (LaunchDarkly, Unleash – open source) for gradual rollouts.

---

## 5. Hands-on

### Step 1 – Compare the environments
```bash
diff environments/dev.env.example environments/prod.env.example
```

### Step 2 – Run all three environments side by side
```bash
./scripts/build.sh
./scripts/deploy.sh dev
./scripts/deploy.sh qa
./scripts/deploy.sh prod          # ⚠️ this one is EXPECTED to fail – keep reading
```

### Step 3 – Experience fail-fast configuration
```bash
docker compose -p devops-prod logs app | tail -5
```
**Expected:**
```
config.ConfigError: Invalid configuration: SECRET_KEY must be set to a real value (>= 16 chars) in prod
```
The container keeps restarting (`docker ps` shows `Restarting`) – a misconfigured prod **never serves traffic**. Fix it:
```bash
python -c "import secrets; print(secrets.token_hex(32))"
# paste the value into environments/prod.env  ->  SECRET_KEY=<value>
./scripts/deploy.sh prod
./scripts/status.sh
```
**Expected:**
```
dev   :8001  {"environment":"dev", "message":"Welcome to the NEW Task Tracker!", ...}
qa    :8002  {"environment":"qa",  "message":"Welcome to the NEW Task Tracker!", ...}
prod  :8003  {"environment":"prod","message":"Task Tracker API", ...}
```
Same image, three behaviours.

### Step 4 – Inspect configuration safely
```bash
curl http://localhost:8003/api/config        # secret_key_set: true – value never shown
curl http://localhost:8003/api/simulate/error # 404 – debug endpoints don't exist in prod
curl http://localhost:8001/api/simulate/error # 500 – exist in dev (Module 07)
docker exec devops-prod-app-1 printenv APP_ENV LOG_LEVEL
```

### Step 5 – Toggle a feature flag in prod
```bash
sed -i 's/FEATURE_NEW_GREETING=false/FEATURE_NEW_GREETING=true/' environments/prod.env
./scripts/deploy.sh prod                     # Compose recreates the container with new env
curl http://localhost:8003/                  # new greeting – no rebuild
```

### Step 6 – Clean up
```bash
for e in dev qa prod; do docker compose -p devops-$e --env-file environments/$e.env down; done
```

---

## 6. Verification
- [ ] Prod refused to start with a placeholder secret.
- [ ] `/api/config` never shows the secret value.
- [ ] The same image ID runs in all three environments.

## 7. Common errors
| Symptom | Cause | Fix |
|---|---|---|
| Variable not applied | Edited `*.env.example` instead of `*.env`, or container not recreated | Edit `environments/<env>.env`, re-run `deploy.sh` |
| `"true"` treated as text | Env vars are always strings | Convert explicitly (`_as_bool` in `config.py`) |
| Secret visible in `docker inspect` | Env vars are visible to anyone with Docker access | Acceptable locally; in prod use orchestrator secrets mounted as files / Vault |
| Wrong port | `HOST_PORT` mismatch | Check `environments/<env>.env` |

➡️ Next: [Module 05 – Infrastructure Management Fundamentals](05-infrastructure-as-code.md)
