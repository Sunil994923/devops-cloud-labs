#!/usr/bin/env bash
# Runs POC 1 step by step and records real output + screenshots for the runbook PDF.
set -u
export CAP_DIR="$1/captures" LAB="$2"
source "$(dirname "$0")/caplib.sh"
REF="$(cd "$(dirname "$0")/../../reference-solution" && pwd)"
P="$LAB/01-docker-poc"
rm -rf "$P"; mkdir -p "$LAB"; cp -r "$REF/01-docker-poc" "$P"
docker rm -f web redis redis-default registry docker-poc-app api1 api2 >/dev/null 2>&1
cd "$P"

begin p1_versions
run "docker version --format 'Client: {{.Client.Version}}   Server: {{.Server.Version}} ({{.Server.Os}}/{{.Server.Arch}})'"
run "docker compose version"
run "git --version"

begin p1_hello
run "docker run --rm hello-world"

begin p1_isolation
run "docker run --rm alpine:3.20 sh -c 'hostname; echo ---; ps aux; echo ---; head -2 /etc/os-release'"

begin p1_tree
run "find . -type f | sort"

begin p1_build_basic
cd "$P/app"
run "docker build -f Dockerfile.basic -t docker-poc:basic . 2>&1 | grep -E '^#[0-9]+ \\[|DONE|naming' | tail -12"

begin p1_build_opt
run "docker build -t docker-poc:1.0 . 2>&1 | grep -E '^#[0-9]+ \\[|CACHED|DONE|naming' | tail -16"
run "docker images docker-poc"

begin p1_history
run "docker history docker-poc:1.0 --format 'table {{.CreatedBy}}\t{{.Size}}' | cut -c1-90 | head -14"

begin p1_cache
sed -i 's/Hello from Docker!/Hello from Docker v1.1!/' app.py
run "docker build -t docker-poc:1.0 . 2>&1 | grep -E 'CACHED|COPY|RUN pip' | head -8"
sed -i 's/Hello from Docker v1.1!/Hello from Docker!/' app.py
docker build -q -t docker-poc:1.0 . >/dev/null
cd "$P"

begin p1_run
run "docker run -d --name web -p 5000:5000 docker-poc:1.0"
run "sleep 20; docker ps --filter name=web --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}'"
run "curl -s localhost:5000/; echo"
run "curl -s localhost:5000/info; echo"
run "docker exec web whoami"
shot p1_browser_root "http://localhost:5000/" 560 150
shot p1_browser_info "http://localhost:5000/info" 560 150

begin p1_lifecycle
run "docker logs --tail 3 web"
run "docker inspect web --format 'status={{.State.Status}} health={{.State.Health.Status}} ip={{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}'"
run "docker stats --no-stream --format 'table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}' web"
run "docker pause web; docker ps --filter name=web --format '{{.Names}} {{.Status}}'"
run "docker unpause web; docker stop web; docker ps -a --filter name=web --format '{{.Names}} {{.Status}}'"
run "docker rm web"

begin p1_restart
run "docker run -d --name web -p 5000:5000 -e APP_ENV=lab -e APP_VERSION=1.0.3 --memory 128m --cpus 0.5 --restart unless-stopped docker-poc:1.0 >/dev/null; sleep 3; curl -s localhost:5000/info; echo"
run "docker exec web sh -c 'kill 1'; sleep 4; docker ps --filter name=web --format '{{.Names}} {{.Status}}'"
run "docker inspect web --format 'restarts={{.RestartCount}} memory={{.HostConfig.Memory}}'"
docker rm -f web >/dev/null

begin p1_volumes
run "docker run -d --name web -p 5000:5000 docker-poc:1.0 >/dev/null; sleep 3"
run "curl -s -X POST localhost:5000/notes -H 'Content-Type: application/json' -d '{\"text\":\"note 1\"}'; echo"
run "docker rm -f web >/dev/null; docker run -d --name web -p 5000:5000 docker-poc:1.0 >/dev/null; sleep 3; curl -s localhost:5000/notes; echo"
run "docker rm -f web >/dev/null; docker volume create notes"
run "docker run -d --name web -p 5000:5000 -v notes:/data docker-poc:1.0 >/dev/null; sleep 3"
run "curl -s -X POST localhost:5000/notes -H 'Content-Type: application/json' -d '{\"text\":\"survives!\"}'; echo"
run "docker rm -f web >/dev/null; docker run -d --name web -p 5000:5000 -v notes:/data -e APP_VERSION=1.1.0 docker-poc:1.0 >/dev/null; sleep 3"
run "curl -s localhost:5000/notes; echo"
run "docker run --rm -v notes:/data alpine:3.20 cat /data/notes.txt"
docker rm -f web >/dev/null; docker volume rm notes >/dev/null

begin p1_network
run "docker network create appnet"
run "docker run -d --name redis --network appnet redis:7.4-alpine >/dev/null"
run "docker run -d --name web --network appnet -p 5000:5000 -e REDIS_HOST=redis docker-poc:1.0 >/dev/null; sleep 3"
run "curl -s localhost:5000/visits; echo; curl -s localhost:5000/visits; echo"
run "docker exec web python -c \"import socket; print('redis resolves to', socket.gethostbyname('redis'))\""
run "docker network create othernet >/dev/null; docker run --rm --network othernet alpine:3.20 ping -c 1 -W 2 redis"
docker rm -f web redis >/dev/null; docker network rm appnet othernet >/dev/null

begin p1_compose
cd "$P/compose"
run "docker compose up -d --build 2>&1 | grep -E 'Network|Volume|Container' "
run "sleep 10; docker compose ps --format 'table {{.Name}}\t{{.Status}}'"
run "curl -s localhost:8080/visits; echo; curl -s localhost:8080/visits; echo"
shot p1_browser_visits "http://localhost:8080/visits" 560 150

begin p1_scale
run "docker compose up -d --scale web=3 2>&1 | grep -E 'web-[0-9].*(Started|Running)'"
run "sleep 10; for i in 1 2 3 4 5 6; do curl -s localhost:8080/ ; echo; done"
run "docker compose down 2>&1 | tail -3; docker compose up -d 2>&1 | tail -1; sleep 8; curl -s localhost:8080/visits; echo"
run "docker compose exec redis redis-cli get visits"
docker compose down -v >/dev/null 2>&1
cd "$P"

begin p1_registry
run "docker run -d --name registry -p 5050:5000 -v registry-data:/var/lib/registry registry:2 >/dev/null"
run "docker tag docker-poc:1.0 localhost:5050/docker-poc:1.0.0; docker tag docker-poc:1.0 localhost:5050/docker-poc:latest"
run "docker push localhost:5050/docker-poc:1.0.0 2>&1 | tail -3"
run "docker push localhost:5050/docker-poc:latest 2>&1 | tail -3"
run "curl -s localhost:5050/v2/_catalog; curl -s localhost:5050/v2/docker-poc/tags/list"
run "docker images --digests localhost:5050/docker-poc --format 'table {{.Tag}}\t{{.Digest}}' | cut -c1-90"
shot p1_browser_tags "http://localhost:5050/v2/docker-poc/tags/list" 560 150
docker rm -f registry >/dev/null; docker volume rm registry-data >/dev/null
docker rmi localhost:5050/docker-poc:1.0.0 localhost:5050/docker-poc:latest >/dev/null

begin p1_multistage
cd "$P/app"
run "docker build -f Dockerfile.multistage -t docker-poc:2.0.0 --build-arg APP_VERSION=2.0.0 --progress=plain --no-cache . 2>&1 | grep -E 'pytest|passed|naming to' | tail -4"
sed -i 's/assert client.get("\/health").get_json() == {"status": "ok"}/assert client.get("\/health").get_json() == {"status": "broken"}/' tests/test_app.py
run "docker build -f Dockerfile.multistage -t docker-poc:broken --progress=plain . 2>&1 | grep -E 'FAILED|failed|ERROR' | head -4"
cp "$REF/01-docker-poc/app/tests/test_app.py" tests/test_app.py
run "docker run --rm docker-poc:2.0.0 sh -c \"pip list 2>/dev/null | grep -i pytest || echo 'no pytest in the runtime image'\""
cd "$P"

begin p1_deploy
run "bash scripts/deploy.sh docker-poc:1.0"
run "bash scripts/deploy.sh docker-poc:2.0.0"
run "curl -s localhost:5000/info; echo"
begin p1_rollback
run "docker tag alpine:3.20 docker-poc:bad"
run "HEALTH_RETRIES=5 bash scripts/deploy.sh docker-poc:bad"
run "curl -s localhost:5000/info; echo"
docker rm -f docker-poc-app >/dev/null; docker volume rm app-data >/dev/null
docker rmi docker-poc:bad docker-poc:basic docker-poc:1.0 docker-poc:2.0.0 docker-poc-web:compose >/dev/null 2>&1
rm -f "$CAP_DIR/.tmp_out"
echo "POC1 capture done"
