#!/usr/bin/env bash
# Controlled rollback test on AWS, fully recorded.
#   scripts/rollback_test.sh unhealthy   -> expects the ECS deployment circuit breaker to roll back
#   scripts/rollback_test.sh errors      -> expects the 5xx CloudWatch alarm to roll back
# Records: good/bad task definitions, rollout states over time, the version users
# are served, 5xx seen by users, ECS service events, final state. Account ID redacted.
set -uo pipefail
MODE="$1"
cd "$(dirname "$0")/.."
export AWS_PAGER="" ECS_CLUSTER="${ECS_CLUSTER:-campus-prod}"
ACC=$(aws sts get-caller-identity --query Account --output text)
ALB="${ALB_URL:?set ALB_URL}"
OUT="docs/evidence/aws/rollback-test-$MODE-$(date -u +%Y%m%d-%H%M).txt"
mkdir -p docs/evidence/aws
log() { echo "$(date -u +%T) $*" | sed "s/$ACC/<ACCOUNT_ID>/g" | tee -a "$OUT"; }

log "# Rollback test ($MODE) on booking-service"
log "version served before: $(curl -s "$ALB/api/bookings/health")"
scripts/inject_fault.sh "$MODE" 2>&1 | while read -r l; do log "$l"; done
START=$(date +%s); ok=0; bad=0; last=""
while [ $(( $(date +%s) - START )) -lt "${MAX_SECONDS:-1500}" ]; do
  # user-facing traffic: the "errors" fault only shows on /api/... paths
  for _ in 1 2 3 4; do
    c=$(curl -s -o /dev/null -m 5 -w '%{http_code}' "$ALB/api/bookings/health")
    [ "$c" = "200" ] && ok=$((ok+1)) || bad=$((bad+1))
  done
  st=$(aws ecs describe-services --cluster "$ECS_CLUSTER" --services booking-service \
       --query 'services[0].deployments[].[status,rolloutState,taskDefinition,runningCount,failedTasks]' --output text | tr '\t\n' ' |')
  if [ "$st" != "$last" ]; then log "deployments: $st  (user requests so far: $ok ok, $bad non-200)"; last="$st"; fi
  # finished when only one deployment remains and it is COMPLETED
  n=$(aws ecs describe-services --cluster "$ECS_CLUSTER" --services booking-service --query 'length(services[0].deployments)' --output text)
  r=$(aws ecs describe-services --cluster "$ECS_CLUSTER" --services booking-service --query 'services[0].deployments[0].rolloutState' --output text)
  [ "$n" = "1" ] && [ "$r" = "COMPLETED" ] && [ $(( $(date +%s) - START )) -gt 60 ] && break
  sleep 5
done
log "final task definition: $(aws ecs describe-services --cluster "$ECS_CLUSTER" --services booking-service --query 'services[0].taskDefinition' --output text)"
log "version served after: $(curl -s "$ALB/api/bookings/health")"
log "user requests during test: $ok ok, $bad non-200; elapsed $(( $(date +%s) - START )) s"
log "## ECS service events"
aws ecs describe-services --cluster "$ECS_CLUSTER" --services booking-service --query 'services[0].events[:12].[createdAt,message]' --output text |
  sed "s/$ACC/<ACCOUNT_ID>/g" | tee -a "$OUT"
log "## alarm state"
aws cloudwatch describe-alarms --alarm-names campus-prod-booking-service-5xx --query 'MetricAlarms[0].[StateValue,StateReason]' --output text | tee -a "$OUT"
echo "Evidence: $OUT"
