# Application Load Balancer: single public entry point. Path-based listener
# rules send each API prefix to the owning service's target group; everything
# else goes to the frontend. Target groups use type "ip" (required by Fargate).
resource "aws_lb" "main" {
  name                       = local.name
  load_balancer_type         = "application"
  subnets                    = module.vpc.public_subnets
  security_groups            = [aws_security_group.alb.id]
  drop_invalid_header_fields = true
}

resource "aws_lb_target_group" "svc" {
  for_each             = local.services
  name                 = substr("${local.name}-${each.key}", 0, 32)
  port                 = each.value.port
  protocol             = "HTTP"
  target_type          = "ip"
  vpc_id               = module.vpc.vpc_id
  deregistration_delay = 30 # drain in-flight requests from old tasks during a rollout

  health_check {
    path                = each.value.health
    matcher             = "200"
    interval            = 15
    timeout             = 5
    healthy_threshold   = 2
    unhealthy_threshold = 3
  }
}

# NOTE: HTTP only because no domain/ACM certificate is available in the
# student account. With a domain, add an HTTPS:443 listener using an ACM
# certificate and turn this listener into a redirect (see report section 12).
resource "aws_lb_listener" "http" {
  load_balancer_arn = aws_lb.main.arn
  port              = 80
  protocol          = "HTTP"
  default_action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.svc["frontend"].arn
  }
}

resource "aws_lb_listener_rule" "api" {
  for_each     = local.backend_services
  listener_arn = aws_lb_listener.http.arn
  priority     = each.value.priority
  action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.svc[each.key].arn
  }
  condition {
    path_pattern { values = each.value.paths }
  }
}
