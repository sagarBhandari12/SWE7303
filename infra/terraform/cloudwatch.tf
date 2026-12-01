# Monitoring: alarms notify the team by e-mail through SNS, and the 5xx alarms
# double as automatic-rollback triggers for ECS deployments (ecs.tf).
resource "aws_sns_topic" "alarms" { name = "${local.name}-alarms" }

resource "aws_sns_topic_subscription" "email" {
  count     = var.alarm_email == "" ? 0 : 1
  topic_arn = aws_sns_topic.alarms.arn
  protocol  = "email"
  endpoint  = var.alarm_email
}

resource "aws_cloudwatch_metric_alarm" "target_5xx" {
  for_each            = local.backend_services
  alarm_name          = "${local.name}-${each.key}-5xx"
  alarm_description   = "More than 5 HTTP 5xx responses from ${each.key} in one minute"
  namespace           = "AWS/ApplicationELB"
  metric_name         = "HTTPCode_Target_5XX_Count"
  statistic           = "Sum"
  period              = 60
  # One period, not two: with two, detection (plus ALB metric delay) took longer
  # than the ECS deployment bake period, so a faulty release completed before
  # the alarm fired (rollback test RB02, 1 Dec 2026). Trade-off: more noise.
  evaluation_periods  = 1
  threshold           = 5
  comparison_operator = "GreaterThanThreshold"
  treat_missing_data  = "notBreaching" # no traffic is not an error
  dimensions = {
    LoadBalancer = aws_lb.main.arn_suffix
    TargetGroup  = aws_lb_target_group.svc[each.key].arn_suffix
  }
  alarm_actions = [aws_sns_topic.alarms.arn]
  ok_actions    = [aws_sns_topic.alarms.arn]
}

resource "aws_cloudwatch_metric_alarm" "unhealthy_hosts" {
  for_each            = local.services
  alarm_name          = "${local.name}-${each.key}-unhealthy"
  namespace           = "AWS/ApplicationELB"
  metric_name         = "UnHealthyHostCount"
  statistic           = "Maximum"
  period              = 60
  evaluation_periods  = 3
  threshold           = 0
  comparison_operator = "GreaterThanThreshold"
  dimensions = {
    LoadBalancer = aws_lb.main.arn_suffix
    TargetGroup  = aws_lb_target_group.svc[each.key].arn_suffix
  }
  alarm_actions = [aws_sns_topic.alarms.arn]
}

resource "aws_cloudwatch_metric_alarm" "latency" {
  alarm_name          = "${local.name}-alb-p95-latency"
  alarm_description   = "p95 response time above 1 s for 5 minutes"
  namespace           = "AWS/ApplicationELB"
  metric_name         = "TargetResponseTime"
  extended_statistic  = "p95"
  period              = 60
  evaluation_periods  = 5
  threshold           = 1
  comparison_operator = "GreaterThanThreshold"
  treat_missing_data  = "notBreaching"
  dimensions          = { LoadBalancer = aws_lb.main.arn_suffix }
  alarm_actions       = [aws_sns_topic.alarms.arn]
}

# Log-based metric: count failed Booking -> Notification calls (the booking
# still succeeds, so this degradation would otherwise be invisible).
resource "aws_cloudwatch_log_metric_filter" "notification_failures" {
  name           = "notification-failures"
  log_group_name = aws_cloudwatch_log_group.svc["booking-service"].name
  pattern        = "{ $.level = \"WARNING\" && $.message = \"notification failed*\" }"
  metric_transformation {
    name      = "NotificationFailures"
    namespace = "CampusAppointments"
    value     = "1"
  }
}

resource "aws_cloudwatch_metric_alarm" "notification_failures" {
  alarm_name          = "${local.name}-notification-failures"
  namespace           = "CampusAppointments"
  metric_name         = "NotificationFailures"
  statistic           = "Sum"
  period              = 300
  evaluation_periods  = 1
  threshold           = 3
  comparison_operator = "GreaterThanOrEqualToThreshold"
  treat_missing_data  = "notBreaching"
  alarm_actions       = [aws_sns_topic.alarms.arn]
}

resource "aws_cloudwatch_dashboard" "main" {
  dashboard_name = local.name
  dashboard_body = jsonencode({
    widgets = [
      { type = "metric", x = 0, y = 0, width = 12, height = 6, properties = {
        title = "ALB requests and 5xx", region = var.region, stat = "Sum", period = 60,
        metrics = [["AWS/ApplicationELB", "RequestCount", "LoadBalancer", aws_lb.main.arn_suffix],
      [".", "HTTPCode_Target_5XX_Count", ".", "."]] } },
      { type = "metric", x = 12, y = 0, width = 12, height = 6, properties = {
        title = "Target response time (p95)", region = var.region, stat = "p95", period = 60,
      metrics = [["AWS/ApplicationELB", "TargetResponseTime", "LoadBalancer", aws_lb.main.arn_suffix]] } },
      { type = "metric", x = 0, y = 6, width = 12, height = 6, properties = {
        title = "ECS CPU utilisation by service", region = var.region, stat = "Average", period = 60,
        metrics = [for k in keys(local.services) :
      ["AWS/ECS", "CPUUtilization", "ClusterName", aws_ecs_cluster.main.name, "ServiceName", k]] } },
      { type = "metric", x = 12, y = 6, width = 12, height = 6, properties = {
        title = "Notification failures", region = var.region, stat = "Sum", period = 300,
      metrics = [["CampusAppointments", "NotificationFailures"]] } }
    ]
  })
}
