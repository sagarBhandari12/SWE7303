#!/usr/bin/env bash
# Builds and starts the local lab Jenkins at http://localhost:8090
# Usage: jenkins/local/run-local-jenkins.sh [jenkins-home-dir]
# The Jenkins home is mounted at the SAME path inside the container so that
# `docker run -v $WORKSPACE/...` from pipelines resolves on the host daemon.
# The home path must not contain spaces.
# AWS mode: DEPLOY_ENABLED=true ECR_REGISTRY=... ALB_URL=... AWS_PROFILE=... run-local-jenkins.sh
# mounts ~/.aws so the pipeline uses the operator's short-lived SSO session (lab only).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../.." && pwd)"
JH="${1:-$HOME/swe7303-jenkins-home}"
mkdir -p "$JH"
docker build -t swe7303/jenkins-local "$HERE"
docker rm -f swe7303-jenkins >/dev/null 2>&1 || true
docker run -d --name swe7303-jenkins --restart unless-stopped \
  -p 127.0.0.1:8090:8080 \
  -v /var/run/docker.sock:/var/run/docker.sock \
  -v "$JH:$JH" -e JENKINS_HOME="$JH" \
  -v "$REPO:/repo:ro" \
  ${DEPLOY_ENABLED:+-v "$HOME/.aws:/root/.aws"} \
  -e DEPLOY_ENABLED="${DEPLOY_ENABLED:-false}" -e ECR_REGISTRY="${ECR_REGISTRY:-}" \
  -e ALB_URL="${ALB_URL:-}" -e AWS_PROFILE="${AWS_PROFILE:-default}" -e AWS_REGION="${AWS_REGION:-eu-west-2}" \
  -e JAVA_OPTS="-Djenkins.install.runSetupWizard=false -Dhudson.plugins.git.GitSCM.ALLOW_LOCAL_CHECKOUT=true" \
  swe7303/jenkins-local
echo "Jenkins starting at http://localhost:8090 (JENKINS_HOME=$JH)"
