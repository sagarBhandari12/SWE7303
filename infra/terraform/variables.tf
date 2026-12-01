variable "region" {
  type    = string
  default = "eu-west-2" # London: UK data residency for student data
}

variable "environment" {
  type    = string
  default = "prod"
}

variable "image_tag" {
  description = "Initial image tag for first creation only; the Jenkins pipeline owns later revisions."
  type        = string
}

variable "desired_count" {
  description = "Tasks per service. Two tasks in two AZs avoid a single point of failure."
  type        = number
  default     = 2
}

variable "db_multi_az" {
  description = "Standby RDS replica in a second AZ (roughly doubles database cost)."
  type        = bool
  default     = false
}

variable "alarm_email" {
  description = "Address subscribed to the alarm SNS topic (confirm the subscription e-mail); empty = no e-mail, alarms still visible in CloudWatch."
  type        = string
  default     = ""
}

variable "db_deletion_protection" {
  description = "Keep true for real use; the demo profile sets false so terraform destroy works."
  type        = bool
  default     = true
}

variable "db_skip_final_snapshot" {
  description = "Demo profile: true, so destroying leaves no billable snapshot behind."
  type        = bool
  default     = false
}

variable "ecr_force_delete" {
  description = "Demo profile: true, so destroy also removes repositories that still hold images."
  type        = bool
  default     = false
}

variable "jenkins_role_name" {
  description = "IAM role of a Jenkins EC2 instance to attach the deployer policy to; empty = do not attach (lab Jenkins uses the operator's SSO session)."
  type        = string
  default     = ""
}

variable "lab_role_arn" {
  description = <<-EOT
    AWS Academy Learner Lab cannot create IAM roles. Set this to the provided
    LabRole ARN to use it as the ECS execution and task role; leave empty in a
    normal account, where least-privilege roles are created (iam.tf).
  EOT
  type        = string
  default     = ""
}

variable "enable_autoscaling" {
  description = "Target-tracking autoscaling (needs the Application Auto Scaling service-linked role)."
  type        = bool
  default     = true
}

variable "use_service_connect" {
  description = <<-EOT
    true: booking-service calls notification-service via ECS Service Connect
    (Cloud Map). AWS Academy Learner Lab denies Cloud Map, so false routes the
    call through the ALB path rule instead (still protected by the internal key).
  EOT
  type        = bool
  default     = true
}

variable "db_instance_class" {
  type    = string
  default = "db.t4g.micro"
}

locals {
  notification_url   = var.use_service_connect ? "http://notification-service:8000" : "http://${aws_lb.main.dns_name}"
  use_lab_role       = var.lab_role_arn != ""
  execution_role_arn = local.use_lab_role ? var.lab_role_arn : aws_iam_role.execution[0].arn
  task_role_arn      = local.use_lab_role ? var.lab_role_arn : aws_iam_role.task[0].arn

  name = "campus-${var.environment}"

  # Single source of truth for every service: port, health check, ALB paths,
  # database and whether it is reachable through ECS Service Connect.
  services = {
    "user-service"         = { port = 8000, health = "/health", paths = ["/api/users*", "/api/auth*"], priority = 10, db = "users_db" }
    "booking-service"      = { port = 8000, health = "/health", paths = ["/api/slots*", "/api/bookings*"], priority = 20, db = "bookings_db" }
    "notification-service" = { port = 8000, health = "/health", paths = ["/api/notifications*"], priority = 30, db = "notifications_db" }
    "frontend"             = { port = 8080, health = "/healthz", paths = [], priority = 0, db = null }
  }
  backend_services = { for k, v in local.services : k => v if v.db != null }
}
