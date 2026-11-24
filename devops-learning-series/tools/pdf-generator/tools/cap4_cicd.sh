#!/usr/bin/env bash
# POC 4 runbook captures. Needs the Jenkins started by cap3_jenkins.sh (still running).
set -u
export CAP_DIR="$1/captures" LAB="$2"
source "$(dirname "$0")/caplib.sh"
TOOLS="$(cd "$(dirname "$0")" && pwd)"
REF="$(cd "$TOOLS/../../reference-solution" && pwd)"
P="$LAB/04-cicd-poc"
J=http://localhost:8080; CJ="$(cygpath -w "$CAP_DIR")\\.cookies4"
crumb() { curl -s -c "$CJ" -b "$CJ" $J/crumbIssuer/api/json | python -c "import json,sys; d=json.load(sys.stdin); print(d['crumbRequestField']+':'+d['crumb'])"; }
post() { curl -s -b "$CJ" -c "$CJ" -H "$(crumb)" -X POST "$@"; }
wait_build() {
  for i in $(seq 1 150); do
    r=$(curl -s "$J/job/cicd-poc/$1/api/json" 2>/dev/null | python -c "import json,sys; d=json.load(sys.stdin); print(d['result'] if not d['building'] else 'B')" 2>/dev/null)
    [[ "$r" == SUCCESS || "$r" == FAILURE || "$r" == ABORTED ]] && break; sleep 5
  done; echo "build $1: $r" >&2; }
console() {  # console <build> <grep-regex>
  curl -s "$J/job/cicd-poc/$1/consoleText" | sed -E 's/^\[[^]]*\] //' | grep -E "$2"; }

docker rm -f cicd-demo-app >/dev/null 2>&1
rm -rf "$P" "$LAB/git-server/cicd-poc.git"; cp -r "$REF/04-cicd-poc" "$P"; cd "$P"
export GIT_AUTHOR_NAME=Sunil GIT_AUTHOR_EMAIL=sunil@example.test GIT_COMMITTER_NAME=Sunil GIT_COMMITTER_EMAIL=sunil@example.test
export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.autocrlf GIT_CONFIG_VALUE_0=false

begin p4_setup
run "docker compose -f infra/docker-compose.registry.yml up -d 2>&1 | grep -E 'Container|Volume'"
run "curl -s localhost:5000/v2/_catalog; echo"
run "git init -q -b main && git add -A && git commit -q -m 'CI/CD POC: app, Jenkinsfile, scripts, manifests' && git log --oneline"
run "bash scripts/create-local-repo.sh cicd-poc"
run "git remote add local ../git-server/cicd-poc.git && git push -u local main 2>&1"

cat > "$CAP_DIR/.job4.xml" <<'EOF'
<?xml version='1.1' encoding='UTF-8'?>
<flow-definition plugin="workflow-job">
  <description>End-to-end CI/CD pipeline: build, test, quality gates, image, registry, deploy, verify, rollback.</description>
  <definition class="org.jenkinsci.plugins.workflow.cps.CpsScmFlowDefinition" plugin="workflow-cps">
    <scm class="hudson.plugins.git.GitSCM" plugin="git">
      <configVersion>2</configVersion>
      <userRemoteConfigs><hudson.plugins.git.UserRemoteConfig><url>file:///git/cicd-poc.git</url></hudson.plugins.git.UserRemoteConfig></userRemoteConfigs>
      <branches><hudson.plugins.git.BranchSpec><name>*/main</name></hudson.plugins.git.BranchSpec></branches>
    </scm>
    <scriptPath>Jenkinsfile</scriptPath>
    <lightweight>false</lightweight>
  </definition>
</flow-definition>
EOF
post "$J/createItem?name=cicd-poc" -H "Content-Type: application/xml" --data-binary @"$(cygpath -w "$CAP_DIR/.job4.xml")" >/dev/null
post "$J/job/cicd-poc/build" >/dev/null; sleep 15; wait_build 1

begin p4_push
run "sed -i 's/\"Monitor\", \"quantity\": 30/\"Monitor\", \"quantity\": 31/' app/app.py"
run "git commit -q -am 'feat: more monitors in stock' && git push 2>&1"
sleep 20; wait_build 2
begin p4_build2
run "curl -s $J/job/cicd-poc/2/consoleText | grep -m1 'Started by'"
note_cmd="curl -s $J/job/cicd-poc/2/consoleText | sed -E 's/^\\[[^]]*\\] //' | grep -E 'Branch main|Image tag|passed|Total coverage|No issues|Dockerfile OK|Valid: 4|digest:|Previous image|PASS|HEALTHY|\\[SUCCESS\\]|Finished'"
run "$note_cmd"
begin p4_verify
run "curl -s localhost:8000/; echo"
run "curl -s localhost:8000/api/items/2; echo"
run "git rev-parse --short HEAD"
run "curl -s localhost:5000/v2/cicd-demo-app/tags/list; echo"
shot p4_app "http://localhost:8000/" 640 160
shot p4_tags "http://localhost:5000/v2/cicd-demo-app/tags/list" 640 160
TAG2=$(curl -s localhost:8000/ | python -c "import json,sys; print(json.load(sys.stdin)['version'])")

post "$J/job/cicd-poc/buildWithParameters?SIMULATE_BAD_RELEASE=true" >/dev/null; sleep 15; wait_build 3
begin p4_bad
run "curl -s $J/job/cicd-poc/3/consoleText | sed -E 's/^\\[[^]]*\\] //' | grep -E 'Previous image|attempt|FAILED|WARNING|ROLLBACK|HEALTHY|Rollback result|Finished'"
run "curl -s localhost:8000/; echo"
run "curl -s localhost:5000/v2/cicd-demo-app/tags/list; echo"

post "$J/job/cicd-poc/buildWithParameters?ROLLBACK_TO_TAG=1.0.0-1-$(git rev-parse --short HEAD~1)" >/dev/null; sleep 15; wait_build 4
begin p4_manual
run "curl -s $J/job/cicd-poc/4/consoleText | sed -E 's/^\\[[^]]*\\] //' | grep -E 'skipped due to when|Previous image|HEALTHY|\\[SUCCESS\\]|Finished'"
run "curl -s localhost:8000/; echo"

shot p4_job_config "$J/job/cicd-poc/configure" 1280 1500
shot p4_params "$J/job/cicd-poc/build?delay=0sec" 1280 760
shot p4_stageview "$J/job/cicd-poc/" 1400 900
shot p4_graph "$J/job/cicd-poc/2/pipeline-overview/" 1400 760
shot p4_tests "$J/job/cicd-poc/2/testReport/" 1280 640
shot p4_coverage "$J/job/cicd-poc/2/coverage/" 1280 800
shot p4_flake8 "$J/job/cicd-poc/2/flake8/" 1280 560
shot p4_bad_build "$J/job/cicd-poc/3/" 1280 700
shot p4_bad_graph "$J/job/cicd-poc/3/pipeline-overview/" 1400 760

# monitoring
begin p4_monitoring
run "docker compose -f monitoring/docker-compose.monitoring.yml up -d 2>&1 | grep Container"
run "sleep 25; curl -s localhost:9091/api/v1/targets | python -c \"import json,sys; [print(t['labels']['target'], t['scrapeUrl'], t['health']) for t in json.load(sys.stdin)['data']['activeTargets']]\""
for i in $(seq 60); do curl -s localhost:8000/api/items >/dev/null; done; sleep 15
shot p4_prom "http://localhost:9091/graph?g0.expr=sum%20by%20(endpoint%2C%20status)%20(rate(inventory_requests_total%5B1m%5D))&g0.tab=1" 1280 520
docker compose -f monitoring/docker-compose.monitoring.yml down -v >/dev/null 2>&1
rm -f "$CAP_DIR/.tmp_out" "$CAP_DIR/.cookies4" "$CAP_DIR/.job4.xml"
echo "POC4 capture done"
