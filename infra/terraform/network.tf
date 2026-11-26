# VPC across two Availability Zones. Public subnets hold only the ALB and the
# NAT gateway; ECS tasks and RDS sit in private subnets with no public IPs.
data "aws_availability_zones" "available" { state = "available" }

module "vpc" {
  source  = "terraform-aws-modules/vpc/aws"
  version = "~> 5.16"

  name            = local.name
  cidr            = "10.20.0.0/16"
  azs             = slice(data.aws_availability_zones.available.names, 0, 2)
  public_subnets  = ["10.20.0.0/24", "10.20.1.0/24"]
  private_subnets = ["10.20.10.0/24", "10.20.11.0/24"]

  enable_nat_gateway   = true
  single_nat_gateway   = true # cost trade-off: one NAT gateway (hourly + data charges) instead of one per AZ
  enable_dns_hostnames = true
}
