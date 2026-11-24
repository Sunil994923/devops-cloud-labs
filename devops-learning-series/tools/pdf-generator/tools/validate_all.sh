#!/usr/bin/env bash
# Re-validates every POC in reference-solution/ on a fresh copy (fully local).
# Usage: bash validate_all.sh <scratch-dir>
set -uo pipefail
SRC="$(cd "$(dirname "$0")/../../reference-solution" && pwd)"
T="${1:?scratch dir}"
rm -rf "$T"; mkdir -p "$T"; cp -r "$SRC"/. "$T"/
G() { git -c user.name=lab -c user.email=lab@example.test "$@"; }
J=http://localhost:8080
# Talk to Jenkins from inside the container so CSRF cookies work on Windows/Git Bash.
jcurl() { docker exec jenkins curl -s "$@"; }
crumb() {
  docker exec jenkins bash -lc 'curl -s -c /tmp/j.cj -b /tmp/j.cj http://127.0.0.1:8080/crumbIssuer/api/json' \
    | python -c "import json,sys; d=json.load(sys.stdin); print(d['crumbRequestField']+':'+d['crumb'])"
}
post_xml() { # post_xml <createItem-url-path> <xml-file>  e.g. /createItem?name=foo
  local path="$1" file="$2" c
  c="$(crumb)"
  docker exec -i jenkins bash -lc "curl -s -c /tmp/j.cj -b /tmp/j.cj -H '$c' -X POST -H 'Content-Type: application/xml' --data-binary @- 'http://127.0.0.1:8080$path'" < "$file"
  echo
}
post_build() { # post_build <path>  e.g. /job/name/build
  local path="$1" c
  c="$(crumb)"
  docker exec jenkins bash -lc "curl -s -c /tmp/j.cj -b /tmp/j.cj -H '$c' -X POST 'http://127.0.0.1:8080$path'"
  echo
}
wait_build() { # job build
  for i in $(seq 1 120); do
    r=$(curl -s "$J/job/$1/$2/api/json" 2>/dev/null | python -c "import json,sys; d=json.load(sys.stdin); print(d['result'] if not d['building'] else 'B')" 2>/dev/null)
    [[ "$r" == SUCCESS || "$r" == FAILURE || "$r" == ABORTED ]] && break; sleep 5
  done; echo "RESULT $1 #$2 = $r"; }

echo "===== POC1"
cd "$T/01-docker-poc/app" && docker build -q -t docker-poc:1.0 . >/dev/null && docker build -q -f Dockerfile.multistage -t docker-poc:2.0.0 . >/dev/null && echo "images ok"
cd "$T/01-docker-poc" && bash scripts/deploy.sh docker-poc:1.0 | tail -1
sleep 20; docker inspect --format 'health={{.State.Health.Status}}' docker-poc-app
docker tag alpine:3.20 docker-poc:bad; HEALTH_RETRIES=5 bash scripts/deploy.sh docker-poc:bad | grep -E "FAILED|Rollback complete"
docker rm -f docker-poc-app >/dev/null; docker volume rm app-data >/dev/null; docker rmi docker-poc:bad >/dev/null
cd compose && docker compose up -d --build >/dev/null 2>&1 && sleep 10 && curl -s localhost:8080/visits && echo && docker compose down -v >/dev/null 2>&1

echo "===== POC2"
cd "$T/02-devops-poc" && bash scripts/build.sh 2>&1 | tail -1 && bash scripts/deploy.sh dev 2>&1 | tail -1
sleep 20; docker inspect --format 'health={{.State.Health.Status}}' devops-dev-app-1
docker compose -p devops-dev --env-file environments/dev.env down >/dev/null 2>&1

echo "===== POC3"
cd "$T/03-jenkins-poc" && cp .env.example .env && cat > docker-compose.override.yml <<'EOF'
services:
  jenkins:
    environment:
      JAVA_OPTS: "-Xmx1g -Djenkins.install.runSetupWizard=false -Dhudson.plugins.git.GitSCM.ALLOW_LOCAL_CHECKOUT=true -Dhudson.plugins.git.GitStatus.NOTIFY_COMMIT_ACCESS_CONTROL=disabled-for-polling"
EOF
docker compose config -q && docker compose up -d --build 2>&1 | tail -1
for i in $(seq 1 60); do curl -s -o /dev/null -w '%{http_code}' $J/api/json | grep -q 200 && break; sleep 3; done
for f in Jenkinsfile pipelines/*.groovy ../04-cicd-poc/Jenkinsfile; do
  printf '%s: ' "$f"
  c="$(crumb)"
  docker exec -i jenkins bash -lc "curl -s -c /tmp/j.cj -b /tmp/j.cj -H '$c' -X POST -F jenkinsfile=@- http://127.0.0.1:8080/pipeline-model-converter/validate" < "$f"
  echo
done
rm docker-compose.override.yml
git init -q -b main && G add -A && G commit -qm initial && bash scripts/create-local-repo.sh jenkins-poc >/dev/null
git remote add local ../git-server/jenkins-poc.git && git push -q local main 2>&1 | grep remote
JOBXML='<?xml version="1.1" encoding="UTF-8"?><flow-definition plugin="workflow-job"><definition class="org.jenkinsci.plugins.workflow.cps.CpsScmFlowDefinition" plugin="workflow-cps"><scm class="hudson.plugins.git.GitSCM" plugin="git"><configVersion>2</configVersion><userRemoteConfigs><hudson.plugins.git.UserRemoteConfig><url>URL</url></hudson.plugins.git.UserRemoteConfig></userRemoteConfigs><branches><hudson.plugins.git.BranchSpec><name>*/main</name></hudson.plugins.git.BranchSpec></branches></scm><scriptPath>Jenkinsfile</scriptPath><lightweight>false</lightweight></definition></flow-definition>'
echo "${JOBXML/URL/file:///git/jenkins-poc.git}" > "$T/job3.xml"
post_xml "/createItem?name=jenkins-poc" "$T/job3.xml"
post_build "/job/jenkins-poc/build"; sleep 15; wait_build jenkins-poc 1
echo "# change" >> app/CHANGELOG.md && G add -A && G commit -qm "second" && git push -q local main 2>&1 | grep remote
sleep 25; wait_build jenkins-poc 2; curl -s $J/job/jenkins-poc/2/consoleText | grep -m1 "Started by"; curl -s localhost:5001/; echo

echo "===== POC4"
cd "$T/04-cicd-poc" && docker compose -f infra/docker-compose.registry.yml up -d 2>&1 | tail -1
git init -q -b main && G add -A && G commit -qm initial && bash scripts/create-local-repo.sh cicd-poc >/dev/null
git remote add local ../git-server/cicd-poc.git && git push -q local main 2>&1 | grep remote
echo "${JOBXML/URL/file:///git/cicd-poc.git}" > "$T/job4.xml"
post_xml "/createItem?name=cicd-poc" "$T/job4.xml"
post_build "/job/cicd-poc/build"; sleep 15; wait_build cicd-poc 1
curl -s $J/job/cicd-poc/1/consoleText | sed -E 's/^\[[^]]*\] //' | grep -E "Total coverage|Valid: 4|HEALTHY|\[SUCCESS\]|\[FAILED\]"
post_build "/job/cicd-poc/buildWithParameters?SIMULATE_BAD_RELEASE=true"; sleep 15; wait_build cicd-poc 2
curl -s $J/job/cicd-poc/2/consoleText | sed -E 's/^\[[^]]*\] //' | grep -E "ROLLBACK:|Rollback result|\[FAILED\]|\[WARNING\]"
TAG=$(curl -s localhost:8000/ | python -c "import json,sys; print(json.load(sys.stdin)['version'])"); echo "serving $TAG"
post_build "/job/cicd-poc/buildWithParameters?ROLLBACK_TO_TAG=$TAG"; sleep 15; wait_build cicd-poc 3
curl -s localhost:8000/; echo

echo "===== cleanup"
docker rm -f jenkins-demo-app cicd-demo-app >/dev/null 2>&1
docker compose -f "$T/04-cicd-poc/infra/docker-compose.registry.yml" down -v >/dev/null 2>&1
(cd "$T/03-jenkins-poc" && docker compose down -v >/dev/null 2>&1)
docker images --format '{{.Repository}}:{{.Tag}}' | grep -E '^(localhost:5000/cicd-demo-app|cicd-demo-app|jenkins-demo-app|devops-poc-app|docker-poc|docker-poc-web):' | xargs -r docker rmi -f >/dev/null 2>&1
docker network rm devops-net >/dev/null 2>&1
echo "ALL DONE"
