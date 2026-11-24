# Job 06-DeployAndVerify  ->  Build Steps -> Execute shell
bash scripts/deploy_local.sh jenkins-demo-app:latest
bash scripts/health_check.sh http://host.docker.internal:5001/health
curl -s http://host.docker.internal:5001/
