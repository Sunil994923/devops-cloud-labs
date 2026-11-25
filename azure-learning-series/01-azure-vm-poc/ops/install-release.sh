#!/usr/bin/env bash
# Runs ON THE VM. Replaces the POC folder with the uploaded archive, keeping .env.
# Called by sync.ps1; can also be run by hand:
#   bash install-release.sh ~/azlab-poc.tgz
# Docker volumes (database, uploads, certificates) are not touched.
set -euo pipefail

ARCHIVE="${1:-$HOME/azlab-poc.tgz}"
BASE="${AZLAB_HOME:-$HOME/azlab}"
POC="$BASE/01-azure-vm-poc"
[[ -f "$ARCHIVE" ]] || { echo "archive not found: $ARCHIVE" >&2; exit 1; }

mkdir -p "$BASE"
if [[ -f "$POC/.env" ]]; then
  cp "$POC/.env" "$BASE/.env.keep"
fi
rm -rf "$POC"
# Windows tar adds metadata GNU tar does not know ("Ignoring unknown extended header
# keyword"): harmless, so those warnings are filtered out.
tar -xzf "$ARCHIVE" -C "$BASE" 2> >(grep -v 'Ignoring unknown extended header' >&2)
if [[ -f "$BASE/.env.keep" ]]; then
  mv "$BASE/.env.keep" "$POC/.env"
fi
# Scripts edited on Windows may have CRLF line endings; bash needs LF.
find "$POC" -name '*.sh' -exec sed -i 's/\r$//' {} + -exec chmod +x {} +
echo "Installed release into $POC"
[[ -f "$POC/.env" ]] || echo "NOTE: no .env yet - run: cp $POC/.env.example $POC/.env  and edit it"
