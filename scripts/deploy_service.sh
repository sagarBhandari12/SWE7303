#!/usr/bin/env bash
# Rolling deployment of ONE service to ECS Fargate.
#   1. remember the task definition currently serving traffic (rollback target)
#   2. register a new task-definition revision that only changes the image tag
#   3. update the ECS service; ECS starts new tasks, waits for ALB health checks,
#      then drains old tasks (minimumHealthyPercent=100, maximumPercent=200)
#   4. wait until stable and confirm ECS did NOT auto-roll back
# Last line of stdout = previous task definition ARN (captured by Jenkins).
# Usage: scripts/deploy_service.sh <service> <image-tag>
set -euo pipefail
SERVICE="$1"; TAG="$2"
: "${ECS_CLUSTER:?}" "${ECR_REGISTRY:?}" "${AWS_REGION:?}"
IMAGE="${ECR_REGISTRY}/campus/${SERVICE}:${TAG}"

PREV_TD=$(aws ecs describe-services --cluster "$ECS_CLUSTER" --services "$SERVICE" \
          --query 'services[0].taskDefinition' --output text)
echo "Current task definition: $PREV_TD" >&2

NEW_TD_JSON=$(aws ecs describe-task-definition --task-definition "$PREV_TD" --query taskDefinition |
  jq --arg IMG "$IMAGE" --arg V "$TAG" '
    .containerDefinitions[0].image = $IMG
    | .containerDefinitions[0].environment |= map(if .name == "APP_VERSION" then .value = $V else . end)
    | del(.taskDefinitionArn, .revision, .status, .requiresAttributes, .compatibilities,
          .registeredAt, .registeredBy)')
NEW_TD=$(aws ecs register-task-definition --cli-input-json "$NEW_TD_JSON" \
         --query 'taskDefinition.taskDefinitionArn' --output text)
echo "Registered $NEW_TD" >&2

aws ecs update-service --cluster "$ECS_CLUSTER" --service "$SERVICE" \
    --task-definition "$NEW_TD" >/dev/null
echo "Waiting for $SERVICE to become stable..." >&2
aws ecs wait services-stable --cluster "$ECS_CLUSTER" --services "$SERVICE"

# "Stable" is not "finished": with CloudWatch-alarm monitoring ECS keeps the
# rollout IN_PROGRESS for a bake period after the tasks are healthy (Jenkins
# build #15 misread that as a failure). Wait for COMPLETED or FAILED.
for _ in $(seq 1 "${BAKE_POLLS:-90}"); do
  read -r ROLLOUT PRIMARY_TD < <(aws ecs describe-services --cluster "$ECS_CLUSTER" --services "$SERVICE" \
    --query 'services[0].deployments[?status==`PRIMARY`] | [0].[rolloutState,taskDefinition]' --output text)
  [[ "$ROLLOUT" == "COMPLETED" || "$ROLLOUT" == "FAILED" || "$PRIMARY_TD" != "$NEW_TD" ]] && break
  sleep "${BAKE_POLL_SECONDS:-10}"
done
# If the circuit breaker or an alarm failed the deployment, ECS has rolled back
# by itself, so the PRIMARY deployment is the OLD task definition again.
if [[ "$PRIMARY_TD" != "$NEW_TD" || "$ROLLOUT" != "COMPLETED" ]]; then
  echo "Deployment of $SERVICE failed (rolloutState=$ROLLOUT, primary=$PRIMARY_TD); ECS rolled back." >&2
  exit 1
fi
echo "Deployed $SERVICE $TAG successfully." >&2
echo "$PREV_TD"
