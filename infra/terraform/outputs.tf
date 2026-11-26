output "alb_url" { value = "http://${aws_lb.main.dns_name}" }
output "ecs_cluster_name" { value = aws_ecs_cluster.main.name }
output "ecr_repositories" { value = { for k, r in aws_ecr_repository.svc : k => r.repository_url } }
output "private_subnet_ids" { value = module.vpc.private_subnets }
output "tasks_security_group_id" { value = aws_security_group.tasks.id }
output "db_bootstrap_task_definition" { value = aws_ecs_task_definition.db_bootstrap.arn }
output "dashboard_url" {
  value = "https://${var.region}.console.aws.amazon.com/cloudwatch/home?region=${var.region}#dashboards:name=${local.name}"
}
