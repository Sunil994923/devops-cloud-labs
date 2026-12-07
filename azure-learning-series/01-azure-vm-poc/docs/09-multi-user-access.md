# 09 · Real-time application access and multi-user sharing

## 1. What is it?

Several people use the application at the same time from their own browsers, and everyone sees the same data. The sample app is a **shared job board**: each user submits jobs, and everyone's jobs appear in one list that refreshes every 3 seconds.

## 2. Why does it work?

All users hit the same proxy → the same `web` containers → the **same PostgreSQL database** and **the same uploads volume**. State lives in the database, never in a single web process's memory. That property, a **stateless web tier**, is what later lets you run several web containers or several VMs (POC-2/7).

## 3. How it works

| Concern | How the sample app does it | What to watch in your own app |
|---------|----------------------------|-------------------------------|
| Shared data | Postgres is the single source of truth | No in-memory caches that diverge between processes |
| "Real time" | **Polling** `GET /api/jobs` every 3 s | WebSockets / Server-Sent Events need proxy support (Caddy handles both) and longer idle timeouts |
| Long work | `202 Accepted` + background worker + polling | Never hold an HTTP request open for minutes |
| Several web processes | gunicorn `WEB_WORKERS=2` × 4 threads, DB pool `DB_POOL_SIZE=5` per process | Pool size × processes (web + worker) must stay below Postgres `max_connections` (100 by default) |
| Which container answered | `X-Served-By` response header, "accepted by" column | Useful when you scale out |
| Correct links for everyone | `PUBLIC_BASE_URL` (not the container hostname, not `localhost`) | Links in emails and API responses must use the public address |
| Who can reach it | NSG source list (http mode) or 443 open/allow-list (https mode) | Every new user's public IP must be allowed, or you open 443 to the internet with app-level login |

Sessions and login: the sample app has no login, on purpose (it keeps the lab small). An app with logins must keep sessions in a shared store (database/Redis) or signed cookies, never in process memory. Over plain HTTP, `Secure` cookies are dropped by the browser (doc 07).

## 4. Real world

Shared state lives in managed databases and caches; real-time push uses WebSockets/SignalR; sticky sessions are avoided; access goes through an identity provider (Entra ID) rather than IP allow-lists.

## 5. Hands-on

1. Give a teammate access: add their public IP to the app rule (doc 02), or switch to HTTPS (doc 07).
2. Both open `http://<PUBLIC_IP>:8080` (or the HTTPS name) and enter different names.
3. Both submit text or files at the same time: each sees the other's jobs appear, move from `queued` → `processing` → `done`, and the queue depth rise and fall.
4. Watch the load on the VM while you do it:

```bash
# VM
./ops/compose.sh logs -f web worker      # one JSON line per request / finished job
docker stats                             # CPU and memory per container
```

5. Simulate many users from one machine (Git Bash on PC):

```bash
for i in $(seq 1 30); do
  curl -s -o /dev/null -w "%{http_code} " -F "submitted_by=load-$i" -F "text=job $i" http://<PUBLIC_IP>:8080/api/jobs &
done; wait; echo
```

30 × `202` straight away. The jobs then drain at roughly one per `WORK_SECONDS` (3 s), because there is a single worker. Scale the worker and watch the queue drain faster:

```bash
./ops/compose.sh up -d --scale worker=3 --no-recreate
```

## 6. Expected output

- Both browsers show the same rows within 3 s of each other.
- `202 202 202 ...` from the loop; queue depth on the page jumps to ~30, then falls.
- With `worker=3`, the queue drains about three times faster (all workers consume from the same Redis list).

## 7. Common errors

| Symptom | Cause | Fix |
|---------|-------|-----|
| Teammate: page never loads (timeout) | Their IP isn't in the NSG rule | Add their `/32`; their IP must be their **public** IP |
| Teammate sees `localhost` links | `PUBLIC_BASE_URL` wrong | Set it to the public URL, `up -d --wait` |
| Jobs stay `queued` | Worker down or not consuming | `./ops/compose.sh ps worker`, `logs worker` |
| `too many clients already` (Postgres) | Too many pooled connections | Lower `WEB_WORKERS` / `DB_POOL_SIZE`, or raise `max_connections` |
| Page slow with many users | B-series CPU credits exhausted, or one worker | Doc 14 (performance) |
