#!/usr/bin/env bash
# POC 3 runbook captures: Jenkins install, freestyle job chain triggered by git push.
set -u
export CAP_DIR="$1/captures" LAB="$2"
source "$(dirname "$0")/caplib.sh"
TOOLS="$(cd "$(dirname "$0")" && pwd)"
REF="$(cd "$TOOLS/../../reference-solution" && pwd)"
P="$LAB/03-jenkins-poc"
J=http://localhost:8080; CJ="$(cygpath -w "$CAP_DIR")\.cookies"
crumb() { curl -s -c "$CJ" -b "$CJ" $J/crumbIssuer/api/json | python -c "import json,sys; d=json.load(sys.stdin); print(d['crumbRequestField']+':'+d['crumb'])"; }
wait_jenkins() { for i in $(seq 1 90); do c=$(curl -s -o /dev/null -w '%{http_code}' $J/login); [[ "$c" == 200 ]] && return; sleep 3; done; }
wait_idle() {   # wait until the queue is empty and nothing is building
  sleep 15
  for i in $(seq 1 150); do
    b=$(curl -s -g "$J/computer/api/json?tree=busyExecutors" | python -c "import json,sys; print(json.load(sys.stdin)['busyExecutors'])")
    q=$(curl -s -g "$J/queue/api/json?tree=items[id]" | python -c "import json,sys; print(len(json.load(sys.stdin)['items']))")
    [[ "$b" == 0 && "$q" == 0 ]] && return; sleep 4
  done; }

(cd "$P" 2>/dev/null && docker compose down -v >/dev/null 2>&1)
docker rm -f jenkins-demo-app >/dev/null 2>&1
rm -rf "$P" "$LAB/git-server/jenkins-poc.git"; mkdir -p "$LAB/git-server"; cp -r "$REF/03-jenkins-poc" "$P"
cd "$P"
export GIT_AUTHOR_NAME=Sunil GIT_AUTHOR_EMAIL=sunil@example.test GIT_COMMITTER_NAME=Sunil GIT_COMMITTER_EMAIL=sunil@example.test
export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.autocrlf GIT_CONFIG_VALUE_0=false

# ---------------------------------------------------------------- install (with setup wizard)
begin p3_install
run "cp .env.example .env"
run "docker compose up -d --build 2>&1 | grep -E 'Built|Volume|Container jenkins (Created|Started)'"
wait_jenkins
run "docker compose logs jenkins 2>&1 | grep -E 'Jenkins is fully up and running|Please use the following password' | sed 's/^jenkins *| //'"
run "docker compose exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword"
shot p3_unlock "$J/" 1200 640
begin p3_tools
run "docker compose exec jenkins sh -c \"java -version 2>&1 | head -1; python3 --version; docker version --format 'Docker server {{.Server.Version}}'; kubectl version --client | head -1; git --version; ls -ld /git\""
run "docker compose ps --format 'table {{.Name}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}'"

# ---------------------------------------------------------------- configured instance for the job screenshots
docker compose down -v >/dev/null 2>&1
cat > docker-compose.override.yml <<'EOF'
services:
  jenkins:
    environment:
      JAVA_OPTS: "-Xmx1g -Djenkins.install.runSetupWizard=false -Dhudson.plugins.git.GitSCM.ALLOW_LOCAL_CHECKOUT=true -Dhudson.plugins.git.GitStatus.NOTIFY_COMMIT_ACCESS_CONTROL=disabled-for-polling"
EOF
docker compose up -d >/dev/null 2>&1; wait_jenkins
rm -f "$CAP_DIR/.cookies"; docker cp "$(cygpath -w "$P/freestyle-jobs")" jenkins:/tmp/fj >/dev/null
curl -s -b "$CJ" -c "$CJ" -H "$(crumb)" --data-urlencode "script=$(cat "$TOOLS/create_freestyle_jobs.groovy")" $J/scriptText
rm docker-compose.override.yml
# triggers of jobs created via the script console start only after a reload
docker restart jenkins >/dev/null; wait_jenkins

begin p3_repo
run "git init -q -b main && git add -A && git commit -q -m 'Jenkins POC: app, Jenkinsfile, freestyle job scripts' && git log --oneline"
run "bash scripts/create-local-repo.sh jenkins-poc"
run "git remote add local ../git-server/jenkins-poc.git"
run "git push -u local main 2>&1"
wait_idle
begin p3_push
run "sed -i 's/Deployed by Jenkins!/Deployed by Jenkins (freestyle chain)!/' app/app.py"
run "git commit -q -am 'feat: new greeting' && git push 2>&1"
wait_idle
run "curl -s localhost:5001/; echo"
run "git rev-parse --short HEAD"
# a third run for the trend graphs
sed -i 's/(freestyle chain)/(freestyle chain v3)/' app/app.py; git commit -q -am "feat: v3 greeting"; git push -q 2>/dev/null; wait_idle

begin p3_history
run "curl -s -g '$J/api/json?tree=jobs[name,lastBuild[number,result]]' | python -c \"import json,sys; [print(f\\\"{j['name']:22} #{j['lastBuild']['number']}  {j['lastBuild']['result']}\\\") for j in json.load(sys.stdin)['jobs']]\""

# ---------------------------------------------------------------- screenshots
shot p3_dashboard "$J/" 1280 560
for job in 01-Validate-and-Lint 02-UnitTesting 03-CodeCoverage 04-Documentation 05-BuildImage 06-DeployAndVerify; do
  shot "p3_cfg_${job:0:2}" "$J/job/$job/configure" 1280 3000
done
shot p3_01_console "$J/job/01-Validate-and-Lint/lastBuild/console" 1280 1100
shot p3_01_project "$J/job/01-Validate-and-Lint/" 1280 640
shot p3_02_project "$J/job/02-UnitTesting/" 1280 700
shot p3_02_tests "$J/job/02-UnitTesting/lastCompletedBuild/testReport/" 1280 640
shot p3_03_coverage "$J/job/03-CodeCoverage/lastBuild/coverage/" 1280 800
shot p3_03_project "$J/job/03-CodeCoverage/" 1280 640
shot p3_04_artifacts "$J/job/04-Documentation/lastSuccessfulBuild/" 1280 560
shot p3_04_doc "$J/job/04-Documentation/lastSuccessfulBuild/artifact/app/docs/app.html" 1100 700
shot p3_05_console "$J/job/05-BuildImage/lastBuild/console" 1280 1100
shot p3_06_console "$J/job/06-DeployAndVerify/lastBuild/console" 1280 900
shot p3_history "$J/view/all/builds" 1280 820
shot p3_app "http://localhost:5001/" 640 160
begin p3_01_console_text
run "curl -s $J/job/01-Validate-and-Lint/lastBuild/consoleText | sed -E 's/^\\[[^]]*\\] //' | grep -vE '^\\[|^ *$' | tail -14"
begin p3_06_console_text
run "curl -s $J/job/06-DeployAndVerify/lastBuild/consoleText | grep -vE '^ *$' | tail -14"
rm -f "$CAP_DIR/.tmp_out" "$CAP_DIR/.cookies"
echo "POC3 capture done (Jenkins left running for POC4 captures)"
