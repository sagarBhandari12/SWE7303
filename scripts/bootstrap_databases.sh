#!/usr/bin/env bash
# One-off: create the three per-service databases on the RDS instance by running
# a short-lived Fargate task (psql) inside the private subnets, so the database
# never needs a public endpoint. Run once after `terraform apply`.
set -euo pipefail
cd "$(dirname "$0")/../infra/terraform"
CLUSTER=$(terraform output -raw ecs_cluster_name)
SUBNETS=$(terraform output -json private_subnet_ids | jq -r 'join(",")')
SG=$(terraform output -raw tasks_security_group_id)
aws ecs run-task --cluster "$CLUSTER" --launch-type FARGATE \
  --task-definition "$(terraform output -raw db_bootstrap_task_definition)" \
  --network-configuration "awsvpcConfiguration={subnets=[$SUBNETS],securityGroups=[$SG],assignPublicIp=DISABLED}"
