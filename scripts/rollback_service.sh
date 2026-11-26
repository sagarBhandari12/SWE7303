#!/usr/bin/env bash
# Points an ECS service back at an earlier task definition and waits until the
# old version is serving traffic again (again a zero-downtime rolling update).
# Usage: scripts/rollback_service.sh <service> [task-definition]
#        (no task definition = the revision before the current one)
set -euo pipefail
SERVICE="$1"; TARGET="${2:-}"
: "${ECS_CLUSTER:?}" "${AWS_REGION:?}"

if [[ -z "$TARGET" ]]; then
  CURRENT=$(aws ecs describe-services --cluster "$ECS_CLUSTER" --services "$SERVICE" \
            --query 'services[0].taskDefinition' --output text)
  FAMILY_REV="${CURRENT##*/}"                    # campus-booking-service:42
  TARGET="${FAMILY_REV%:*}:$(( ${FAMILY_REV##*:} - 1 ))"
fi
echo "Rolling back $SERVICE to $TARGET" >&2
aws ecs update-service --cluster "$ECS_CLUSTER" --service "$SERVICE" --task-definition "$TARGET" >/dev/null
aws ecs wait services-stable --cluster "$ECS_CLUSTER" --services "$SERVICE"
echo "Rollback of $SERVICE complete." >&2
