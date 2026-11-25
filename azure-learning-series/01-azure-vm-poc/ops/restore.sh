#!/usr/bin/env bash
# Restore a backup made by backup.sh. REPLACES current data.
#   ./ops/restore.sh ~/backups/azlab-db-<ts>.dump [~/backups/azlab-uploads-<ts>.tgz] [--yes]
set -euo pipefail

POC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PROJECT="${PROJECT_NAME:-azlab}"
db_dump=""
uploads=""
yes=0
for arg in "$@"; do
  case "$arg" in
    --yes) yes=1 ;;
    *.dump) db_dump="$arg" ;;
    *.tgz) uploads="$arg" ;;
    *) echo "unknown argument: $arg" >&2; exit 1 ;;
  esac
done
[[ -f "$db_dump" ]] || { echo "usage: $0 <db.dump> [uploads.tgz] [--yes]" >&2; exit 1; }

if [[ $yes -ne 1 ]]; then
  read -r -p "This REPLACES the current database${uploads:+ and uploads}. Type 'restore' to continue: " answer
  [[ "$answer" == "restore" ]] || { echo "aborted"; exit 1; }
fi

compose() { "$POC_DIR/ops/compose.sh" "$@"; }

echo "==> Stopping proxy, web and worker (database and queue stay up)"
compose stop proxy web worker

echo "==> Restoring database from $db_dump"
compose exec -T db pg_restore -U app -d app --clean --if-exists --no-owner < "$db_dump"

if [[ -n "$uploads" ]]; then
  echo "==> Restoring uploads from $uploads"
  dir="$(cd "$(dirname "$uploads")" && (pwd -W 2>/dev/null || pwd))"  # pwd -W: Windows path in Git Bash
  file="$(basename "$uploads")"
  MSYS_NO_PATHCONV=1 docker run --rm -v "${PROJECT}_uploads:/data" -v "$dir:/backup:ro" alpine:3 \
    sh -c "tar tzf '/backup/$file' >/dev/null && find /data -mindepth 1 -delete && tar xzf '/backup/$file' -C /data && chown -R 10001:10001 /data"
  # ^ list the archive first: a corrupt/missing archive must fail BEFORE current files are deleted
fi

echo "==> Starting proxy, web and worker"
compose up -d --wait proxy web worker
echo "Restore complete. Check the job board in the browser."
