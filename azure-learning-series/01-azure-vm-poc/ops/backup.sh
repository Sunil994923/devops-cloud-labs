#!/usr/bin/env bash
# Back up the database (pg_dump, custom format) and the uploads volume.
#   ./ops/backup.sh                 -> ~/backups/azlab-db-<ts>.dump + azlab-uploads-<ts>.tgz
#   BACKUP_DIR=/some/dir KEEP=14 ./ops/backup.sh
# Backups on the VM disk die with the VM: copy them off the VM (docs/11).
# (MSYS_NO_PATHCONV only matters in Git Bash on Windows; it is ignored on Linux.)
set -euo pipefail

POC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKUP_DIR="${BACKUP_DIR:-$HOME/backups}"
KEEP="${KEEP:-7}"
PROJECT="${PROJECT_NAME:-azlab}"
ts="$(date -u +%Y%m%dT%H%M%SZ)"
mkdir -p "$BACKUP_DIR"
mount_dir="$(cd "$BACKUP_DIR" && (pwd -W 2>/dev/null || pwd))"  # pwd -W: Windows path in Git Bash

echo "==> Database -> $BACKUP_DIR/azlab-db-$ts.dump"
"$POC_DIR/ops/compose.sh" exec -T db pg_dump -U app -d app --format=custom > "$BACKUP_DIR/azlab-db-$ts.dump"

echo "==> Uploads volume -> $BACKUP_DIR/azlab-uploads-$ts.tgz"
MSYS_NO_PATHCONV=1 docker run --rm -v "${PROJECT}_uploads:/data:ro" -v "$mount_dir:/backup" alpine:3 \
  tar czf "/backup/azlab-uploads-$ts.tgz" -C /data .

echo "==> Keeping the newest $KEEP of each kind"
for prefix in azlab-db- azlab-uploads-; do
  find "$BACKUP_DIR" -maxdepth 1 -type f -name "${prefix}*" -printf '%T@ %p\n' \
    | sort -rn | tail -n +"$((KEEP + 1))" | cut -d' ' -f2- | xargs -r rm -f
done
ls -lh "$BACKUP_DIR"
