# Job 05-BuildImage  ->  Build Steps -> Execute shell
SHORT=$(git rev-parse --short HEAD)
docker build \
  --build-arg APP_VERSION=fs-${BUILD_NUMBER}-${SHORT} \
  --build-arg GIT_COMMIT=${SHORT} \
  --build-arg BUILD_NUMBER=${BUILD_NUMBER} \
  -t jenkins-demo-app:fs-${BUILD_NUMBER} -t jenkins-demo-app:latest app
docker images jenkins-demo-app
