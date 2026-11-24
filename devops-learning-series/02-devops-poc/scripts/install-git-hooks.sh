#!/usr/bin/env bash
# =============================================================================
# install-git-hooks.sh - installs a pre-push hook that runs scripts/ci.sh.
# A red CI blocks the push: the local equivalent of a "required status check"
# (branch protection) on GitHub/GitLab.
#
#   bash scripts/install-git-hooks.sh
#   git push --no-verify     # emergency bypass (avoid!)
# =============================================================================
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"

cat > .git/hooks/pre-push <<'HOOK'
#!/bin/sh
echo "pre-push: running local CI (scripts/ci.sh) ..."
if bash scripts/ci.sh > .git/last-ci.log 2>&1; then
  echo "pre-push: CI PASSED - pushing"
else
  echo "pre-push: CI FAILED - push blocked. Last lines of .git/last-ci.log:"
  tail -15 .git/last-ci.log
  exit 1
fi
HOOK
chmod +x .git/hooks/pre-push
echo "Installed .git/hooks/pre-push -> scripts/ci.sh"
