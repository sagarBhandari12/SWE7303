#!/usr/bin/env bash
# Controlled failure injection for rollback tests: registers a new task-definition
# revision of booking-service that differs only in FAULT_INJECTION, then deploys it
# exactly like a release. ECS must detect the failure and roll back by itself.
# Usage: scripts/inject_fault.sh unhealthy|errors     (booking-service only)
set -euo pipefail
MODE="$1"; SERVICE=booking-service
: "${ECS_CLUSTER:?}" "${AWS_REGION:?}"
CURRENT=$(aws ecs describe-services --cluster "$ECS_CLUSTER" --services "$SERVICE" --query 'services[0].taskDefinition' --output text)
BAD=$(aws ecs describe-task-definition --task-definition "$CURRENT" --query taskDefinition |
  jq --arg M "$MODE" '.containerDefinitions[0].environment |= (map(select(.name != "FAULT_INJECTION")) + [{name:"FAULT_INJECTION",value:$M}])
      | del(.taskDefinitionArn,.revision,.status,.requiresAttributes,.compatibilities,.registeredAt,.registeredBy)')
NEW=$(aws ecs register-task-definition --cli-input-json "$BAD" --query taskDefinition.taskDefinitionArn --output text)
echo "good: $CURRENT"; echo "bad:  $NEW ($MODE)"
aws ecs update-service --cluster "$ECS_CLUSTER" --service "$SERVICE" --task-definition "$NEW" >/dev/null
echo "Bad release started at $(date -u +%FT%TZ); watch: aws ecs describe-services ... deployments[].rolloutState"
