# Bring your own application

Layers 1–3 (Azure infrastructure, VM host, reverse proxy) and the `ops/` scripts do not depend on the sample app. To host another containerised application, replace layer 4.

## The contract your app must meet

| Requirement | Why | Sample app example |
|-------------|-----|--------------------|
| A compose file defining your services | `ops/compose.sh` merges it with the platform layer | `sample-app/compose.app.yaml` |
| One HTTP service on a Docker network named **`edge`**, with a port the proxy can reach | The proxy finds it by `UPSTREAM=<service>:<port>` | `web` on `edge`, `expose: ["8000"]` |
| **No `ports:`** on your services | Only the proxy is exposed; the NSG + proxy control access | — |
| A health endpoint, used in a compose `healthcheck` | `up --wait` and the smoke test rely on it | `/ready` |
| Configuration via environment variables in `.env` | One place for settings and secrets; never in the image | `DATABASE_URL`, `PUBLIC_BASE_URL` |
| A public-base-URL setting if the app generates links | Links must use the public address | `PUBLIC_BASE_URL` |
| Data in **named volumes** | Survives redeploys; `backup.sh` pattern applies | `db_data`, `uploads` |
| Images that build on `linux/amd64` (and `arm64` if you use ARM sizes) | Built on the VM | `python:3.12-slim` |
| Listen on `0.0.0.0` inside the container | `127.0.0.1` is unreachable from the proxy container | gunicorn `bind 0.0.0.0:8000` |

## Steps

1. Create a folder next to `sample-app/`, e.g. `my-app/`, with your source, `Dockerfile` and `compose.app.yaml`. Build contexts in the compose file are relative to the **POC root** (`context: ./my-app`).
2. Join the right networks:

   ```yaml
   services:
     api:
       build: { context: ./my-app }
       expose: ["3000"]
       healthcheck:
         test: ["CMD", "wget", "-qO-", "http://127.0.0.1:3000/health"]
       networks: [edge, backend]
     # ... your database / workers on "backend" only
   networks:
     edge: {}
     backend: { internal: true }
   ```

3. Point the proxy and the scripts at it in `.env`:

   ```bash
   UPSTREAM=api:3000
   MAX_BODY_SIZE=25MB            # your largest upload + overhead
   ```

   And when running the scripts:

   ```bash
   export APP_COMPOSE=my-app/compose.app.yaml
   ./ops/compose.sh config -q     # merged config valid?
   ./ops/deploy.sh
   ```

4. **Smoke test:** `ops/smoke-test.sh` exercises the sample app's API. Write an equivalent for your app (at least: health URL through the proxy, one real read, one real write), or call `curl -fsS http://127.0.0.1:8080/health` as a minimum.
5. **Backups:** adapt `ops/backup.sh` (database dump command and volume names). The pattern stays the same.
6. **Timeouts:** if your app has slow synchronous requests, raise `read_timeout` in `platform/caddy/common.caddy` above the slowest one, and read the [case study](case-study-multi-container-app.md) lessons 1–3 first.
7. **Firewall:** if you change the public port, update `APP_PORT` in `vars.env` and re-run `03-nsg.sh`.

Nothing in `infra/`, `host/` or the runbook phases A–F changes.

## Apps that don't fit the pattern

| Situation | What to do |
|-----------|------------|
| Several public apps on one VM | Add site blocks in the Caddyfile per hostname (`app1.example.com`, `app2.example.com`), each with its own upstream; HTTPS mode handles certificates per name |
| WebSockets / Server-Sent Events | Work through Caddy by default; raise timeouts for long-lived connections |
| Needs a GPU / lots of RAM | Different VM size (doc 03); same layers |
| Uses managed Azure services (DB, storage) | Keep those services out of compose; pass connection strings via `.env`; later POCs add private endpoints + managed identity |
| Windows containers | Not covered: needs a Windows Server VM |
