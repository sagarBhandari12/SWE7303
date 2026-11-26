# ECS cluster on AWS Fargate (serverless containers: no EC2 hosts to patch).
resource "aws_ecs_cluster" "main" {
  name = local.name
  setting {
    name  = "containerInsights" # per-task CPU/memory metrics in CloudWatch
    value = "enabled"
  }
  service_connect_defaults { namespace = aws_service_discovery_http_namespace.main.arn }
}

# Cloud Map namespace used by ECS Service Connect, so booking-service can call
# http://notification-service:8000 by name, as it does in Docker Compose.
resource "aws_service_discovery_http_namespace" "main" { name = "campus.internal" }

resource "aws_cloudwatch_log_group" "svc" {
  for_each          = local.services
  name              = "/ecs/${local.name}/${each.key}"
  retention_in_days = 30 # bounded cost; long enough to investigate incidents
}

locals {
  backend_secrets = {
    for k, v in local.backend_services : k => [
      { name = "DATABASE_URL", valueFrom = aws_secretsmanager_secret.db_url[k].arn },
      { name = "JWT_SECRET", valueFrom = aws_secretsmanager_secret.jwt.arn },
      { name = "INTERNAL_API_KEY", valueFrom = aws_secretsmanager_secret.internal.arn },
    ]
  }
  health_commands = {
    backend  = ["CMD-SHELL", "python -c \"import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2).status == 200 else 1)\""]
    frontend = ["CMD-SHELL", "wget -q -O /dev/null http://127.0.0.1:8080/healthz || exit 1"]
  }
}

resource "aws_ecs_task_definition" "svc" {
  for_each                 = local.services
  family                   = "campus-${each.key}"
  requires_compatibilities = ["FARGATE"]
  network_mode             = "awsvpc"
  cpu                      = 256 # 0.25 vCPU
  memory                   = 512 # MiB
  execution_role_arn       = aws_iam_role.execution.arn
  task_role_arn            = aws_iam_role.task.arn
  runtime_platform {
    operating_system_family = "LINUX"
    cpu_architecture        = "ARM64" # Graviton: matches the arm64 build host and costs less than x86
  }

  container_definitions = jsonencode([{
    name         = each.key
    image        = "${aws_ecr_repository.svc[each.key].repository_url}:${var.image_tag}"
    essential    = true
    portMappings = [{ name = "http", containerPort = each.value.port, protocol = "tcp", appProtocol = "http" }]
    environment = concat(
      [{ name = "APP_VERSION", value = var.image_tag }],
      each.key == "booking-service" ? [{ name = "NOTIFICATION_URL", value = "http://notification-service:8000" }] : []
    )
    secrets = lookup(local.backend_secrets, each.key, [])
    healthCheck = {
      command     = each.key == "frontend" ? local.health_commands.frontend : local.health_commands.backend
      interval    = 15
      timeout     = 5
      retries     = 3
      startPeriod = 20
    }
    readonlyRootFilesystem = false
    logConfiguration = {
      logDriver = "awslogs"
      options = {
        "awslogs-group"         = aws_cloudwatch_log_group.svc[each.key].name
        "awslogs-region"        = var.region
        "awslogs-stream-prefix" = each.key
      }
    }
  }])
}

resource "aws_ecs_service" "svc" {
  for_each        = local.services
  name            = each.key
  cluster         = aws_ecs_cluster.main.id
  task_definition = aws_ecs_task_definition.svc[each.key].arn
  desired_count   = var.desired_count
  launch_type     = "FARGATE"

  # Rolling update with zero capacity loss: start new tasks first (up to 200%),
  # never drop below 100% healthy, then drain the old ones.
  deployment_minimum_healthy_percent = 100
  deployment_maximum_percent         = 200
  health_check_grace_period_seconds  = 30

  # Automatic rollback 1: tasks that cannot start or fail health checks.
  deployment_circuit_breaker {
    enable   = true
    rollback = true
  }
  # Automatic rollback 2: application-level failure (5xx alarm) during rollout.
  dynamic "alarms" {
    for_each = contains(keys(local.backend_services), each.key) ? [1] : []
    content {
      alarm_names = [aws_cloudwatch_metric_alarm.target_5xx[each.key].alarm_name]
      enable      = true
      rollback    = true
    }
  }

  network_configuration {
    subnets          = module.vpc.private_subnets
    security_groups  = [aws_security_group.tasks.id]
    assign_public_ip = false
  }

  load_balancer {
    target_group_arn = aws_lb_target_group.svc[each.key].arn
    container_name   = each.key
    container_port   = each.value.port
  }

  service_connect_configuration {
    enabled = true
    dynamic "service" {
      for_each = contains(keys(local.backend_services), each.key) ? [1] : []
      content {
        port_name      = "http"
        discovery_name = each.key
        client_alias {
          port     = 8000
          dns_name = each.key
        }
      }
    }
  }

  # Jenkins registers new task-definition revisions; autoscaling changes the
  # count. Terraform must not revert either on the next apply.
  lifecycle { ignore_changes = [task_definition, desired_count] }
  depends_on = [aws_lb_listener.http]
}

# Target-tracking autoscaling: keep average CPU near 60 %, between 2 and 6 tasks.
resource "aws_appautoscaling_target" "svc" {
  for_each           = local.services
  service_namespace  = "ecs"
  resource_id        = "service/${aws_ecs_cluster.main.name}/${aws_ecs_service.svc[each.key].name}"
  scalable_dimension = "ecs:service:DesiredCount"
  min_capacity       = var.desired_count
  max_capacity       = 6
}

resource "aws_appautoscaling_policy" "cpu" {
  for_each           = local.services
  name               = "${each.key}-cpu60"
  policy_type        = "TargetTrackingScaling"
  service_namespace  = aws_appautoscaling_target.svc[each.key].service_namespace
  resource_id        = aws_appautoscaling_target.svc[each.key].resource_id
  scalable_dimension = aws_appautoscaling_target.svc[each.key].scalable_dimension
  target_tracking_scaling_policy_configuration {
    target_value = 60
    predefined_metric_specification { predefined_metric_type = "ECSServiceAverageCPUUtilization" }
  }
}

# One-off task that creates bookings_db and notifications_db (users_db is
# created by RDS itself). Run by scripts/bootstrap_databases.sh.
resource "aws_ecs_task_definition" "db_bootstrap" {
  family                   = "campus-db-bootstrap"
  requires_compatibilities = ["FARGATE"]
  network_mode             = "awsvpc"
  cpu                      = 256
  memory                   = 512
  execution_role_arn       = aws_iam_role.execution.arn
  container_definitions = jsonencode([{
    name      = "psql"
    image     = "postgres:16-alpine"
    essential = true
    environment = [{ name = "PGHOST", value = aws_db_instance.main.address },
    { name = "PGUSER", value = "campus_admin" }, { name = "PGDATABASE", value = "users_db" }]
    secrets = [{ name = "PGPASSWORD", valueFrom = aws_secretsmanager_secret.db_password.arn }]
    command = ["sh", "-c", "psql -c 'CREATE DATABASE bookings_db' && psql -c 'CREATE DATABASE notifications_db'"]
    logConfiguration = {
      logDriver = "awslogs"
      options = { "awslogs-group" = aws_cloudwatch_log_group.svc["user-service"].name,
      "awslogs-region" = var.region, "awslogs-stream-prefix" = "db-bootstrap" }
    }
  }])
}
