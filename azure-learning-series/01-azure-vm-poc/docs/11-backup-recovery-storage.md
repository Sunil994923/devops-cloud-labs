# 11 · Backup, recovery and persistent storage

## 1. What is it?

**Persistent storage** is data that must survive container re-creation, VM restarts and redeploys. In POC-1 it all lives in Docker **named volumes** on the VM's OS disk:

| Volume | Contents | If lost |
|--------|----------|---------|
| `azlab_db_data` | PostgreSQL data files | All jobs/history gone |
| `azlab_uploads` | Uploaded files (shared by web + worker) | Jobs can't be reprocessed |
| `azlab_queue_data` | Redis append-only file (pending job ids) | Recoverable: the worker re-queues stale jobs from the DB |
| `azlab_caddy_data` | TLS certificates + ACME account | Re-issued automatically (watch rate limits) |

**Backup** = a copy somewhere else. **Recovery** = proving you can put it back.

## 2. Why?

Volumes survive `docker compose down`, redeploys and VM stop/start, but **not**: `down -v`, `docker volume rm`, disk corruption, an accidental `rm -rf`, VM deletion, or a bad migration that corrupts data. An untested backup is a hope, not a backup.

## 3. How it works: three levels

| Level | Tool | Captures | Consistent? | Restore granularity | Stored |
|-------|------|----------|-------------|---------------------|--------|
| Application | `ops/backup.sh` (`pg_dump` + tar of uploads) | DB + uploads | **Yes**: `pg_dump` is transactionally consistent | Data only, onto any VM | On the VM in `~/backups` → **copy off the VM** |
| Disk | `infra/azure-cli/08-snapshot.sh` (incremental OS-disk snapshot) | Whole disk: OS, Docker, volumes | Crash-consistent (like pulling the plug); run `backup.sh` first or deallocate for a clean copy | Whole disk → new disk/VM | Azure, outside the VM |
| Service | Azure Backup (Recovery Services vault) | VM, scheduled, retention policy | App-consistent with agents | VM / disk / files | Azure vault (POC-6) |

**3-2-1 rule:** 3 copies, on 2 kinds of media, 1 off-site. For this lab: live data + `~/backups` on the VM + a copy on your PC (or a storage account, POC-3).

`ops/restore.sh` stops proxy/web/worker, runs `pg_restore --clean`, lists the uploads archive **before** deleting current files (a corrupt archive fails safely), restores the files with the right owner (UID 10001) and starts everything with `--wait`.

## 4. Real world

Managed databases (PostgreSQL Flexible Server) do automated backups with point-in-time restore; files go to Blob Storage with soft delete and versioning; Azure Backup policies cover VMs. Teams **schedule restore drills** and measure **RPO** (how much data you can lose: the time since the last backup) and **RTO** (how long recovery takes).

## 5. Hands-on

### Back up and copy off the VM

```bash
# VM
cd ~/azlab/01-azure-vm-poc
./ops/backup.sh                       # ~/backups/azlab-db-<ts>.dump + azlab-uploads-<ts>.tgz (keeps newest 7)
```

```powershell
# PC
mkdir $HOME\azlab-backups -Force
scp -i "$HOME\.ssh\azlab_ed25519" "azureuser@<PUBLIC_IP>:~/backups/*" "$HOME\azlab-backups\"
```

### Schedule it (VM, daily at 02:00 UTC)

```bash
( crontab -l 2>/dev/null; echo "0 2 * * * cd $HOME/azlab/01-azure-vm-poc && ./ops/backup.sh >> $HOME/backups/backup.log 2>&1" ) | crontab -
crontab -l
```

(The VM must be running at 02:00. With nightly auto-shutdown, pick a time before the shutdown.)

### Restore drill (do this at least once)

```bash
# VM
./ops/backup.sh
# change data: submit 2 jobs in the browser
./ops/restore.sh ~/backups/azlab-db-<ts>.dump ~/backups/azlab-uploads-<ts>.tgz
# type: restore   → the 2 new jobs are gone, everything else is back
./ops/smoke-test.sh
```

### Disk snapshot

```bash
# Cloud Shell / Git Bash
./08-snapshot.sh create
./08-snapshot.sh list
```

Restore from a snapshot (portal): Snapshot → **Create disk** → VM → **Disks → Swap OS disk** (VM must be stopped). Or create a new VM from the disk.

### Persistent storage facts to verify yourself

```bash
./ops/compose.sh down && ./ops/compose.sh up -d --wait   # data still there (volumes kept)
docker volume ls | grep azlab
docker volume inspect azlab_db_data --format '{{.Mountpoint}}'   # /var/lib/docker/volumes/... on the OS disk
```

## 6. Expected output

Measured in a local drill of this stack: 6 jobs/3 uploads at backup time → 7/4 after more submissions → **6/3 after restore**. A deliberately corrupt archive made `restore.sh` exit with an error and left the existing uploads untouched.

```text
==> Database -> /home/azureuser/backups/azlab-db-20261125T105040Z.dump
==> Uploads volume -> /home/azureuser/backups/azlab-uploads-20261125T105040Z.tgz
==> Keeping the newest 7 of each kind
-rw-r--r-- 1 azureuser azureuser 2.7K azlab-db-20261125T105040Z.dump
-rw-r--r-- 1 azureuser azureuser  327 azlab-uploads-20261125T105040Z.tgz
```

## 7. Common errors

| Symptom | Cause | Fix |
|---------|-------|-----|
| `pg_restore: error: could not execute query ... does not exist` warnings | `--clean` on objects that aren't there yet | Harmless with `--if-exists` (used) |
| Restore "worked" but the app shows old data | Browser cache / wrong dump file | Check the file timestamp; hard refresh |
| Uploads restored but worker fails `Permission denied` | Files owned by root | `restore.sh` chowns to 10001; re-run it |
| Data gone after `down -v` | `-v` deletes volumes | Restore from backup. Never use `-v` on the VM unless you mean it |
| Backup job silent for days | VM was off at cron time | Check `~/backups/backup.log`; align with auto-shutdown |
| `No such volume: azlab_uploads` | Different project name | `PROJECT_NAME=<name> ./ops/backup.sh` |
