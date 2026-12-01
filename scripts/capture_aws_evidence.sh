#!/usr/bin/env bash
# Collects genuine AWS evidence through the AWS API (no console screenshots needed):
#  - CloudWatch metric graphs rendered by CloudWatch itself (GetMetricWidgetImage -> PNG)
#  - ECS service state, deployments and recent events
#  - CloudWatch Logs Insights query results across services
#  - ALB target health, ECR images, CloudWatch alarm states
# The AWS account ID is replaced by <ACCOUNT_ID> in every text file (anonymous marking).
# Usage: AWS_REGION=us-east-1 scripts/capture_aws_evidence.sh [label]
set -euo pipefail
cd "$(dirname "$0")/.."
LABEL="${1:-snapshot}"
OUT="docs/evidence/aws"
mkdir -p "$OUT"
export AWS_PAGER=""
ACC=$(aws sts get-caller-identity --query Account --output text)
CL=campus-prod
SVCS="user-service booking-service notification-service frontend"
redact() { sed "s/$ACC/<ACCOUNT_ID>/g"; }
LB=$(aws elbv2 describe-load-balancers --names "$CL" --query 'LoadBalancers[0].LoadBalancerArn' --output text)
LB_SUFFIX=${LB#*:loadbalancer/}
TS=$(date -u +%Y%m%d-%H%M)

{
  echo "# ECS services - $(date -u +%FT%TZ)"
  aws ecs describe-services --cluster $CL --services $SVCS \
    --query 'services[].{service:serviceName,running:runningCount,desired:desiredCount,taskDef:taskDefinition,deployments:deployments[].{status:status,rollout:rolloutState,reason:rolloutStateReason,taskDef:taskDefinition,created:createdAt}}' --output yaml
  echo; echo "# Last 15 service events per service"
  for s in $SVCS; do
    echo "## $s"
    aws ecs describe-services --cluster $CL --services $s --query 'services[0].events[:15].[createdAt,message]' --output text
  done
} | redact > "$OUT/ecs-services-$LABEL-$TS.txt"

{
  echo "# ALB target health - $(date -u +%FT%TZ)"
  for tg in $(aws elbv2 describe-target-groups --load-balancer-arn "$LB" --query 'TargetGroups[].TargetGroupArn' --output text); do
    echo "## ${tg##*:targetgroup/}"
    aws elbv2 describe-target-health --target-group-arn "$tg" --query 'TargetHealthDescriptions[].[Target.Id,TargetHealth.State]' --output text
  done
  echo; echo "# Listener rules"
  L=$(aws elbv2 describe-listeners --load-balancer-arn "$LB" --query 'Listeners[0].ListenerArn' --output text)
  aws elbv2 describe-rules --listener-arn "$L" --query 'Rules[].[Priority,Conditions[0].Values|join(`,`,@)]' --output text
  echo; echo "# ECR images"
  for s in $SVCS; do aws ecr describe-images --repository-name campus/$s --query 'imageDetails[].[repositoryName,imageTags[0],imagePushedAt,imageScanStatus.status]' --output text; done
  echo; echo "# CloudWatch alarms"
  aws cloudwatch describe-alarms --alarm-name-prefix $CL --query 'MetricAlarms[].[AlarmName,StateValue,StateUpdatedTimestamp]' --output text
} | redact > "$OUT/alb-ecr-alarms-$LABEL-$TS.txt"

# Logs Insights: last 30 min of requests across all services, errors first
QID=$(aws logs start-query --log-group-names /ecs/$CL/user-service /ecs/$CL/booking-service /ecs/$CL/notification-service \
  --start-time $(( $(date +%s) - 1800 )) --end-time $(date +%s) \
  --query-string 'fields @timestamp, service, level, method, path, status, duration_ms, request_id | filter ispresent(status) | sort status desc, @timestamp desc | limit 40' \
  --query queryId --output text)
for _ in $(seq 1 30); do
  ST=$(aws logs get-query-results --query-id "$QID" --query status --output text)
  [ "$ST" = "Complete" ] && break; sleep 2
done
{
  echo "# CloudWatch Logs Insights (3 log groups, last 30 min) - $(date -u +%FT%TZ)"
  aws logs get-query-results --query-id "$QID" --output json |
    jq -r '.results[] | map({(.field): .value}) | add | [.["@timestamp"], .service, .level, .method, .path, .status, .duration_ms, .request_id] | @tsv'
} | redact > "$OUT/logs-insights-$LABEL-$TS.txt"

# CloudWatch-rendered metric graphs (genuine images produced by CloudWatch)
widget() { # name json
  aws cloudwatch get-metric-widget-image --metric-widget "$2" --output-format png \
    --query MetricWidgetImage --output text | base64 --decode > "$OUT/cw-$1-$LABEL-$TS.png"
}
widget requests-5xx "{\"title\":\"ALB requests and target 5xx ($CL)\",\"width\":900,\"height\":350,\"start\":\"-PT90M\",\"period\":60,\"stat\":\"Sum\",\"metrics\":[[\"AWS/ApplicationELB\",\"RequestCount\",\"LoadBalancer\",\"$LB_SUFFIX\"],[\".\",\"HTTPCode_Target_5XX_Count\",\".\",\".\"]]}"
widget latency "{\"title\":\"Target response time p95 (s)\",\"width\":900,\"height\":300,\"start\":\"-PT90M\",\"period\":60,\"stat\":\"p95\",\"metrics\":[[\"AWS/ApplicationELB\",\"TargetResponseTime\",\"LoadBalancer\",\"$LB_SUFFIX\"]]}"
widget ecs-cpu "{\"title\":\"ECS CPU utilisation by service (%)\",\"width\":900,\"height\":300,\"start\":\"-PT90M\",\"period\":60,\"stat\":\"Average\",\"metrics\":[[\"AWS/ECS\",\"CPUUtilization\",\"ClusterName\",\"$CL\",\"ServiceName\",\"user-service\"],[\"...\",\"booking-service\"],[\"...\",\"notification-service\"],[\"...\",\"frontend\"]]}"
widget notification-failures "{\"title\":\"NotificationFailures (log metric filter)\",\"width\":900,\"height\":300,\"start\":\"-PT90M\",\"period\":60,\"stat\":\"Sum\",\"metrics\":[[\"CampusAppointments\",\"NotificationFailures\"]]}"
echo "Evidence written to $OUT (label $LABEL, $TS)"
