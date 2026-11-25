#!/usr/bin/env bash
# Sourced by every infra script: loads vars.env, checks the Azure CLI login, shared helpers.
# Works in Azure Cloud Shell, Linux/macOS, WSL and Git Bash on Windows.
set -euo pipefail

INFRA_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
POC_DIR="$(cd "$INFRA_DIR/../.." && pwd)"
# shellcheck disable=SC2034 # REPO_DIR and TAG_ARGS are used by the scripts that source this file
REPO_DIR="$(cd "$POC_DIR/.." && pwd)"
VARS_FILE="${VARS_FILE:-$INFRA_DIR/vars.env}"

# Git Bash rewrites arguments that start with "/" (e.g. Azure resource ids) into Windows paths.
export MSYS_NO_PATHCONV=1

log()  { printf '\033[36m==>\033[0m %s\n' "$*"; }
warn() { printf '\033[33mWARN:\033[0m %s\n' "$*" >&2; }
die()  { printf '\033[31mERROR:\033[0m %s\n' "$*" >&2; exit 1; }

if [[ ! -f "$VARS_FILE" ]]; then
  die "$VARS_FILE not found. Run: cp $INFRA_DIR/vars.env.example $INFRA_DIR/vars.env  (then edit it)"
fi
# shellcheck source=vars.env.example
source "$VARS_FILE"

command -v az >/dev/null 2>&1 || die "Azure CLI not found. Install it or use Azure Cloud Shell."
az account show >/dev/null 2>&1 || die "Not logged in. Run: az login"
if [[ -n "${SUBSCRIPTION_ID:-}" ]]; then
  az account set --subscription "$SUBSCRIPTION_ID"
fi

# Tags as an array so each key=value is one argument.
# shellcheck disable=SC2034
read -r -a TAG_ARGS <<< "$TAGS"

require() { # require VAR_NAME...
  local name
  for name in "$@"; do
    [[ -n "${!name:-}" ]] || die "$name is empty in $VARS_FILE"
  done
}

native_path() { # file path as the az executable expects it (Windows form under Git Bash)
  if command -v cygpath >/dev/null 2>&1; then cygpath -m "$1"; else printf '%s' "$1"; fi
}

my_public_ip() {
  if [[ -n "${ALLOWED_SOURCE_IP:-}" ]]; then
    printf '%s' "$ALLOWED_SOURCE_IP"
  else
    curl -fsS --max-time 10 https://api.ipify.org || die "could not detect your public IP; set ALLOWED_SOURCE_IP"
  fi
}

show_context() {
  log "Subscription: $(az account show --query '[name, id]' -o tsv | paste -sd' ' -)"
  log "Resource group: $RG  (location: $LOCATION)"
}
