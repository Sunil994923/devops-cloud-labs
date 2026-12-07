#!/usr/bin/env bash
# =============================================================================
# create-local-repo.sh <name> - create a local "Git server" repository for Jenkins.
#
#   ../git-server/<name>.git      bare repository (what GitHub stores for you)
#   hooks/post-receive            runs after every `git push` and notifies Jenkins:
#                                 the local equivalent of a GitHub webhook
#
# Usage (from the project folder that you want to push):
#   ./scripts/create-local-repo.sh jenkins-poc
#   git remote add local ../git-server/jenkins-poc.git
#   git push local main
# =============================================================================
set -euo pipefail
NAME="${1:?Usage: $0 <repo-name>}"
SERVER_DIR="${GIT_SERVER_DIR:-../git-server}"
JENKINS_URL="${JENKINS_URL:-http://localhost:8080}"
REPO="${SERVER_DIR}/${NAME}.git"

mkdir -p "$SERVER_DIR"
if [[ -d "$REPO" ]]; then
  echo "Repository already exists: $REPO"
else
  git init --bare --initial-branch=main "$REPO" >/dev/null
  echo "Created bare repository: $REPO"
fi

cat > "${REPO}/hooks/post-receive" <<HOOK
#!/bin/sh
# Tell Jenkins that file:///git/${NAME}.git changed. Jenkins polls every job that
# uses this URL and has an SCM-polling trigger, then builds if there are new commits.
URL="file:///git/${NAME}.git"
if curl -fsS -m 5 "${JENKINS_URL}/git/notifyCommit?url=\${URL}" >/dev/null 2>&1; then
  echo "post-receive: Jenkins notified about \${URL}"
else
  echo "post-receive: WARNING - could not reach Jenkins at ${JENKINS_URL}"
fi
HOOK
chmod +x "${REPO}/hooks/post-receive"
echo "Installed post-receive hook -> ${JENKINS_URL}/git/notifyCommit"
echo "Jenkins repository URL for this repo: file:///git/${NAME}.git"
