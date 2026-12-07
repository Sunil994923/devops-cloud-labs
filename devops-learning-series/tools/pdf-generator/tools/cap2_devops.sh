#!/usr/bin/env bash
# Runs POC 2 step by step and records real output + screenshots for the runbook PDF.
set -u
export CAP_DIR="$1/captures" LAB="$2"
source "$(dirname "$0")/caplib.sh"
REF="$(cd "$(dirname "$0")/../../reference-solution" && pwd)"
P="$LAB/02-devops-poc"
for e in dev qa prod; do docker compose -p devops-$e down >/dev/null 2>&1; done
rm -rf "$P" "$LAB/git-server/devops-poc.git"; mkdir -p "$LAB/git-server"; cp -r "$REF/02-devops-poc" "$P"
cd "$P"
export GIT_AUTHOR_NAME=Sunil GIT_AUTHOR_EMAIL=sunil@example.test GIT_COMMITTER_NAME=Sunil GIT_COMMITTER_EMAIL=sunil@example.test
# lab-only: hide the harmless "LF will be replaced by CRLF" warnings of a global core.autocrlf=true
export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.autocrlf GIT_CONFIG_VALUE_0=false
G=git

begin p2_tree
run "find . -type f | wc -l"
run "ls app scripts environments k8s/overlays"

begin p2_git_init
run "$G init -q -b main && $G add -A && $G commit -q -m 'feat: initial DevOps POC' && git log --oneline"
run "git init --bare --initial-branch=main ../git-server/devops-poc.git"
run "git remote add origin ../git-server/devops-poc.git && bash scripts/install-git-hooks.sh"
run "git push -u origin main 2>&1"

begin p2_git_blocked
run "git switch -c feature/break-greeting"
run "sed -i 's/\"Task Tracker API\"/\"Broken\"/' app/app.py && $G commit -qam 'feat: change greeting'"
run "git push origin feature/break-greeting 2>&1"
run "git ls-remote origin"
git switch -q main; git branch -q -D feature/break-greeting

begin p2_git_merge
run "git switch -c feature/more-tasks"
run "sed -i 's/^MAX_TASKS=1000/MAX_TASKS=2000/' environments/dev.env.example && $G commit -qam 'feat: allow 2000 tasks in dev'"
run "git push -u origin feature/more-tasks 2>&1 | grep -E 'pre-push|new branch'"
run "git switch main && $G merge --no-ff feature/more-tasks -m 'merge: feature/more-tasks'"
run "git push origin main 2>&1 | grep -E 'pre-push|main'"
run "$G tag -a v1.0.0 -m 'First release' && git push -q origin v1.0.0 2>&1 | grep -v pre-push; git log --oneline --graph -4"
run "git ls-remote origin"

begin p2_build
run "bash scripts/build.sh 2>&1 | grep -E '==>|passed|Deploy it'"
begin p2_deploy
run "bash scripts/deploy.sh dev 2>&1 | grep -vE 'Container|Network|^ *$'"
run "bash scripts/deploy.sh qa 2>&1 | grep -E 'Deploying|PASSED|FAILED'"
run "docker ps --filter name=devops- --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}'"

begin p2_prod_fail
run "RETRIES=8 bash scripts/deploy.sh prod 2>&1 | grep -E 'SECRET_KEY|Deploying|FAIL'"
run "docker logs devops-prod-app-1 2>&1 | grep -m1 'ConfigError:'"
run "sleep 3; docker inspect devops-prod-app-1 --format 'status={{.State.Status}} restarts={{.RestartCount}}'"

begin p2_prod_fix
run "KEY=\$(python -c 'import secrets; print(secrets.token_hex(32))'); sed -i \"s/^SECRET_KEY=.*/SECRET_KEY=\$KEY/\" environments/prod.env"
run "bash scripts/deploy.sh prod 2>&1 | grep -E 'Deploying|PASSED'"
run "bash scripts/status.sh"
run "curl -s localhost:8003/api/config; echo"
run "curl -s -o /dev/null -w 'prod /api/simulate/error -> %{http_code}\n' localhost:8003/api/simulate/error"
run "curl -s -o /dev/null -w 'dev  /api/simulate/error -> %{http_code}\n' localhost:8001/api/simulate/error"
run "git status --short"
shot p2_browser_prod "http://localhost:8003/" 620 150
shot p2_browser_dev "http://localhost:8001/" 620 150

begin p2_flag
run "sed -i 's/^FEATURE_NEW_GREETING=false/FEATURE_NEW_GREETING=true/' environments/prod.env"
run "bash scripts/deploy.sh prod 2>&1 | grep PASSED; curl -s localhost:8003/; echo"
sed -i 's/^FEATURE_NEW_GREETING=true/FEATURE_NEW_GREETING=false/' environments/prod.env
bash scripts/deploy.sh prod >/dev/null 2>&1

begin p2_tf
cd "$P/infra/terraform"
cp terraform.tfvars.example terraform.tfvars
tf() { docker run --rm -v "$(pwd -W):/w" -w /w -v /var/run/docker.sock:/var/run/docker.sock hashicorp/terraform:1.9 "$@" -no-color; }
run "tf init 2>&1 | grep -E 'Installed|successfully'"
run "tf validate"
run "tf plan 2>&1 | grep -E '# docker|Plan:'"
run "tf apply -auto-approve 2>&1 | grep -E 'Creation complete|Apply complete|localhost'"
run "sleep 5; curl -s localhost:9101/; echo"
begin p2_tf_drift
run "tf plan 2>&1 | grep -E 'No changes|Plan:'"
run "docker rm -f devops-iac-dev-1"
run "tf plan 2>&1 | grep -E 'will be created|Plan:'"
run "tf apply -auto-approve 2>&1 | grep -E 'Apply complete'"
run "tf destroy -auto-approve 2>&1 | grep -E 'Destroy complete'"
rm -f terraform.tfvars; rm -rf .terraform .terraform.lock.hcl terraform.tfstate*
cd "$P"

begin p2_monitoring
cp monitoring/.env.example monitoring/.env
cat > monitoring/docker-compose.capture.yml <<'EOF'
services:
  grafana:
    environment:
      GF_AUTH_ANONYMOUS_ENABLED: "true"
      GF_AUTH_ANONYMOUS_ORG_ROLE: Viewer
EOF
run "docker compose -f monitoring/docker-compose.monitoring.yml up -d 2>&1 | grep -E 'Container'"
docker compose -f monitoring/docker-compose.monitoring.yml -f monitoring/docker-compose.capture.yml up -d >/dev/null 2>&1
run "timeout 150 bash monitoring/generate_traffic.sh http://localhost:8001 140 | head -1"
run "curl -s localhost:9090/api/v1/targets | python -c \"import json,sys; [print(t['labels']['environment'], t['scrapeUrl'], t['health']) for t in json.load(sys.stdin)['data']['activeTargets'] if 'environment' in t['labels']]\""
shot p2_prom_targets "http://localhost:9090/targets" 1200 520
shot p2_prom_graph "http://localhost:9090/graph?g0.expr=sum%20by%20(environment)%20(rate(http_requests_total%5B1m%5D))&g0.tab=0&g0.range_input=15m" 1200 620
shot p2_prom_alerts "http://localhost:9090/alerts" 1200 520
shot p2_grafana "http://localhost:3000/d/devops-poc-app/?orgId=1&var-environment=dev&from=now-5m&to=now&kiosk" 1300 760

begin p2_trace
run "curl -s -H 'X-Request-ID: trace-me-123' localhost:8001/api/simulate/error; echo"
run "docker logs devops-dev-app-1 2>&1 | grep trace-me-123 | cut -c1-230"

begin p2_drill_config
run "sed -i 's/^LOG_LEVEL=.*/LOG_LEVEL=VERBOSE/' environments/dev.env"
run "RETRIES=6 bash scripts/deploy.sh dev 2>&1 | grep -E 'Deploying|FAIL'"
run "docker logs devops-dev-app-1 2>&1 | grep -m1 'ConfigError:'"
run "sed -i 's/^LOG_LEVEL=.*/LOG_LEVEL=DEBUG/' environments/dev.env && bash scripts/deploy.sh dev 2>&1 | grep PASSED"
begin p2_drill_ready
run "curl -s -X POST localhost:8001/api/simulate/not-ready; echo"
run "curl -s -o /dev/null -w '/health -> %{http_code}\n' localhost:8001/health; curl -s -o /dev/null -w '/ready  -> %{http_code}\n' localhost:8001/ready"
run "curl -s -X POST localhost:8001/api/simulate/not-ready; echo"
docker pull -q python:3.12-slim >/dev/null
begin p2_drill_oom
run "docker run --name oom --memory 20m python:3.12-slim python -c 'x = bytearray(100_000_000)'; echo exit=\$?"
run "docker inspect oom --format 'ExitCode={{.State.ExitCode}} OOMKilled={{.State.OOMKilled}}'"
docker rm -f oom >/dev/null

begin p2_k8s_render
run "kubectl kustomize k8s/overlays/prod | grep -E '^kind:|namespace:|replicas:|image:|nodePort:|APP_ENV|LOG_LEVEL'"

docker compose -f monitoring/docker-compose.monitoring.yml down -v >/dev/null 2>&1
for e in dev qa prod; do docker compose -p devops-$e --env-file environments/$e.env down >/dev/null 2>&1; done
docker network rm devops-net >/dev/null 2>&1
rm -f "$CAP_DIR/.tmp_out"
echo "POC2 capture done"
