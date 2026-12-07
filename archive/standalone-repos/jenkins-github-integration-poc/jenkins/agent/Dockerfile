# Jenkins inbound agent with Python 3 - runs build steps on behalf of the controller.
# It connects OUT to the controller (WebSocket), so no inbound port is needed on the agent.
FROM jenkins/inbound-agent:latest-jdk21

USER root
RUN apt-get update \
 && apt-get install -y --no-install-recommends python3 python3-venv python3-pip curl \
 && rm -rf /var/lib/apt/lists/*
USER jenkins
