# Lab 04 – Docker Volumes & Persistent Storage

**Level:** Beginner→Intermediate · **Time:** ~40 min · **Uses:** `/notes` endpoint of the app (writes to `DATA_DIR=/data`)

## Learning objectives
- Explain why container data disappears and how to persist it.
- Use **named volumes**, **bind mounts** and **tmpfs**.
- Back up and restore a volume.

---

## 1. What is it?
| Type | Syntax | Data lives in | Typical use |
|---|---|---|---|
| **Named volume** | `-v notes:/data` | Docker-managed area (`/var/lib/docker/volumes/`) | Databases, app data – **production** |
| **Bind mount** | `-v /host/path:/data` | A folder you choose on the host | Local development (live code reload), config files |
| **tmpfs** | `--tmpfs /cache` | Host memory only | Temporary/sensitive data that must never touch disk |

## 2. Why?
The container's writable layer is deleted with the container (Lab 03, step 4). Databases, uploads and logs must outlive containers – e.g. when you upgrade the image to a new version.

## 3. How it works internally
A volume is a directory **outside** the union filesystem, mounted into the container's mount namespace at the target path. Writes to `/data` bypass the layered filesystem and go straight to that directory.
A **new, empty named volume** is pre-populated with whatever the image has at that path (including ownership) – that is why `/data` stays owned by `appuser`. Bind mounts are **not** pre-populated; they hide the image's content at that path.

```mermaid
flowchart LR
    subgraph C1["container web (v1) — deleted"]
        A1["/data"]
    end
    subgraph C2["container web (v2) — new"]
        A2["/data"]
    end
    V[("named volume: notes")]
    A1 -. was mounted .-> V
    A2 -- mounted --> V
```

## 4. Real-world usage
- `postgres` containers mount a volume at `/var/lib/postgresql/data`.
- Kubernetes generalizes this as **PersistentVolumes / PersistentVolumeClaims** (DevOps repo).

---

## 5. Hands-on

### Step 1 – Prove data loss without a volume
```bash
docker run -d --name web -p 5000:5000 docker-poc:1.0
curl -X POST http://localhost:5000/notes -H "Content-Type: application/json" -d '{"text":"note 1"}'
curl http://localhost:5000/notes          # ["... | note 1"]
docker rm -f web
docker run -d --name web -p 5000:5000 docker-poc:1.0
curl http://localhost:5000/notes          # {"notes": []}   -> lost!
docker rm -f web
```
> PowerShell JSON quoting: `curl.exe -X POST http://localhost:5000/notes -H "Content-Type: application/json" -d '{\"text\":\"note 1\"}'`

### Step 2 – Named volume
```bash
docker volume create notes
docker run -d --name web -p 5000:5000 -v notes:/data docker-poc:1.0
curl -X POST http://localhost:5000/notes -H "Content-Type: application/json" -d '{"text":"survives!"}'
docker rm -f web

# "upgrade" = brand-new container, same volume
docker run -d --name web -p 5000:5000 -v notes:/data -e APP_VERSION=1.1.0 docker-poc:1.0
curl http://localhost:5000/notes          # note "survives!" is still there
docker volume ls
docker volume inspect notes               # Mountpoint: /var/lib/docker/volumes/notes/_data
```

### Step 3 – Share a volume between containers
```bash
docker run --rm -v notes:/data alpine:3.20 cat /data/notes.txt
```
Any container can read the same volume – this is how sidecars (log shippers, backup jobs) work.

### Step 4 – Bind mount for development (live code)
```bash
docker rm -f web
# from the repository root:
docker run -d --name web -p 5000:5000 -v "$PWD/app:/app" docker-poc:1.0 \
  python -m flask --app app run --host 0.0.0.0 --port 5000 --debug
```
Edit `app/app.py` (change the greeting), save, then `curl http://localhost:5000/` – the change appears **without a rebuild** because the container sees your host folder.

### Step 5 – Read-only mounts and tmpfs
```bash
docker rm -f web
docker run -d --name web -p 5000:5000 --read-only --tmpfs /tmp -v notes:/data docker-poc:1.0
docker exec web sh -c "touch /app/x"     # Read-only file system (image is immutable)
docker exec web sh -c "touch /data/x"    # works (volume is writable)
```

### Step 6 – Back up and restore a volume
```bash
mkdir -p lab-data
docker run --rm -v notes:/data -v "$PWD/lab-data:/backup" alpine:3.20 \
  tar czf /backup/notes-backup.tgz -C /data .
docker volume create notes-restored
docker run --rm -v notes-restored:/data -v "$PWD/lab-data:/backup" alpine:3.20 \
  tar xzf /backup/notes-backup.tgz -C /data
docker run --rm -v notes-restored:/data alpine:3.20 cat /data/notes.txt
```

### Clean up
```bash
docker rm -f web
docker volume rm notes notes-restored
docker volume prune -f       # removes all volumes not used by any container — careful!
```

---

## 6. Verification checklist
- [ ] Data survived container deletion when a named volume was used.
- [ ] A code change was visible instantly with the bind mount.
- [ ] You restored a volume from a `.tgz` backup.

## 7. Common errors
| Error | Cause | Fix |
|---|---|---|
| `PermissionError: [Errno 13] Permission denied: '/data/notes.txt'` | Bind-mounted host folder owned by another UID | Use a named volume, or `chown 1000` the host folder |
| Bind mount is empty inside the container | Wrong relative path / Docker Desktop file sharing disabled | Use an absolute path (`$PWD/...`); enable the drive in Docker Desktop → Settings → Resources → File sharing |
| `volume is in use` on `docker volume rm` | A (stopped) container still references it | `docker rm` the container first |
| Windows path errors like `invalid mode` | `C:\...` colon confuses the parser | Use `${PWD}` in PowerShell or `/c/Users/...` in Git Bash |

➡️ Next: [Lab 05 – Networking](../05-networking/README.md)
