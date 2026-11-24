# =============================================================================
# Custom Jenkins controller image
#   = official Jenkins LTS (Java 21)
#   + Python 3 (to build/test the sample app)
#   + Docker CLI (talks to the HOST Docker daemon through the mounted socket)
#   + kubectl (used by the end-to-end CI/CD repo for Kubernetes deployments)
#   + plugins pre-installed from plugins.txt (reproducible - "Jenkins as code")
# =============================================================================
FROM jenkins/jenkins:lts-jdk21

USER root

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      python3 python3-venv python3-pip curl ca-certificates gnupg \
 && install -m 0755 -d /etc/apt/keyrings \
 && DOCKER_APT=https://download.docker.com/linux/debian \
 && curl -fsSL "${DOCKER_APT}/gpg" -o /etc/apt/keyrings/docker.asc \
 && chmod a+r /etc/apt/keyrings/docker.asc \
 && ARCH="$(dpkg --print-architecture)" \
 && CODENAME="$(. /etc/os-release && echo "$VERSION_CODENAME")" \
 && echo "deb [arch=${ARCH} signed-by=/etc/apt/keyrings/docker.asc] ${DOCKER_APT} ${CODENAME} stable" \
      > /etc/apt/sources.list.d/docker.list \
 && apt-get update \
 && apt-get install -y --no-install-recommends docker-ce-cli docker-buildx-plugin \
 && rm -rf /var/lib/apt/lists/*

# Repositories in the mounted local Git server (/git) belong to another user ID;
# trust them so `git clone file:///git/...` works (lab setting).
RUN git config --system --add safe.directory '*'

ARG KUBECTL_VERSION=v1.31.2
RUN curl -fsSLo /usr/local/bin/kubectl \
      "https://dl.k8s.io/release/${KUBECTL_VERSION}/bin/linux/$(dpkg --print-architecture)/kubectl" \
 && chmod +x /usr/local/bin/kubectl

USER jenkins

# Plugins are resolved with their dependencies at build time.
COPY --chown=jenkins:jenkins plugins.txt /usr/share/jenkins/ref/plugins.txt
RUN jenkins-plugin-cli --plugin-file /usr/share/jenkins/ref/plugins.txt
