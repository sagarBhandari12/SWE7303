#!/usr/bin/env bash
# First-time only: push the current commit's images to ECR so ECS has something to
# run before Jenkins takes over deployments. Usage: scripts/push_images.sh
set -euo pipefail
cd "$(dirname "$0")/.."
TAG=$(git rev-parse --short=12 HEAD)
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
REGION="${AWS_REGION:-eu-west-2}"
REGISTRY="$ACCOUNT.dkr.ecr.$REGION.amazonaws.com"
aws ecr get-login-password --region "$REGION" | docker login --username AWS --password-stdin "$REGISTRY"
APP_VERSION=$TAG SECURITY_PATCH_DATE=$(date +%F) docker compose build --pull
for svc in user-service booking-service notification-service frontend; do
  docker tag "campus/$svc:$TAG" "$REGISTRY/campus/$svc:$TAG"
  docker push -q "$REGISTRY/campus/$svc:$TAG"
done
echo "Pushed tag $TAG"
