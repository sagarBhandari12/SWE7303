# --- Task execution role: used by the ECS agent to pull images, write logs
#     and read ONLY this project's secrets.
data "aws_iam_policy_document" "ecs_assume" {
  statement {
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["ecs-tasks.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "execution" {
  count              = local.use_lab_role ? 0 : 1
  name               = "${local.name}-ecs-execution"
  assume_role_policy = data.aws_iam_policy_document.ecs_assume.json
}

resource "aws_iam_role_policy_attachment" "execution_managed" {
  count      = local.use_lab_role ? 0 : 1
  role       = aws_iam_role.execution[0].name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy"
}

resource "aws_iam_role_policy" "execution_secrets" {
  count = local.use_lab_role ? 0 : 1
  name  = "read-project-secrets"
  role  = aws_iam_role.execution[0].id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect = "Allow"
      Action = ["secretsmanager:GetSecretValue"]
      Resource = concat([aws_secretsmanager_secret.jwt.arn, aws_secretsmanager_secret.internal.arn],
      [for s in aws_secretsmanager_secret.db_url : s.arn])
    }]
  })
}

# --- Task role: the identity of the application code itself. The services
#     call no AWS APIs today, so it has no permissions (least privilege).
resource "aws_iam_role" "task" {
  count              = local.use_lab_role ? 0 : 1
  name               = "${local.name}-ecs-task"
  assume_role_policy = data.aws_iam_policy_document.ecs_assume.json
}

# --- Jenkins deployer policy: exactly what the pipeline needs and no more.
data "aws_caller_identity" "current" {}

resource "aws_iam_policy" "jenkins_deployer" {
  count = local.use_lab_role ? 0 : 1
  name  = "${local.name}-jenkins-deployer"
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      { Effect = "Allow", Action = ["ecr:GetAuthorizationToken"], Resource = "*" },
      { Effect = "Allow",
        Action = ["ecr:BatchCheckLayerAvailability", "ecr:InitiateLayerUpload", "ecr:UploadLayerPart",
        "ecr:CompleteLayerUpload", "ecr:PutImage", "ecr:BatchGetImage"],
      Resource = [for r in aws_ecr_repository.svc : r.arn] },
      { Effect = "Allow",
        Action = ["ecs:DescribeServices", "ecs:UpdateService", "ecs:DescribeTaskDefinition",
        "ecs:RegisterTaskDefinition"],
      Resource = "*" },
      { Effect = "Allow", Action = ["iam:PassRole"],
      Resource = [local.execution_role_arn, local.task_role_arn] }
    ]
  })
}

resource "aws_iam_role_policy_attachment" "jenkins" {
  count      = var.jenkins_role_name == "" || local.use_lab_role ? 0 : 1
  role       = var.jenkins_role_name
  policy_arn = aws_iam_policy.jenkins_deployer[0].arn
}
