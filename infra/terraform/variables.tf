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
  description = "Address subscribed to the alarm SNS topic (confirm the subscription e-mail)."
  type        = string
}

variable "jenkins_role_name" {
  description = "Name of the IAM role attached to the Jenkins EC2 instance."
  type        = string
}

locals {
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
