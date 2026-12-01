# AWS cost estimate – eu-west-2 (London)

Prices are on-demand USD. They come from the public AWS Price List API (`pricing.us-east-1.amazonaws.com/offers/v1.0/aws/<service>/current/eu-west-2/index.json`),
retrieved on 26 Nov 2026 19:43 UTC. The exception is the NAT gateway, marked †, whose price could not be taken from the
price list because the EC2 file is 318 MB. Check it in the AWS Pricing Calculator before approving. Taxes and Free Tier credits are
not included. Free Tier may reduce the RDS and ALB costs on an eligible account, but this estimate does not assume it.

## Unit prices used

| Resource | Unit price | Source |
|---|---|---|
| Fargate ARM vCPU | $0.03725 per vCPU-hour | Price List (AmazonECS) |
| Fargate ARM memory | $0.00409 per GB-hour | Price List (AmazonECS) |
| Application Load Balancer | $0.02646 per hour + $0.0084 per LCU-hour | Price List (AWSELB) |
| NAT gateway † | ≈ $0.050 per hour + ≈ $0.050 per GB processed | **Not verified from price list** |
| Public IPv4 address (ALB ×2, NAT ×1) | $0.005 per address-hour | Price List (AmazonVPC) |
| RDS db.t4g.micro PostgreSQL, Single-AZ | $0.018 per hour | Price List (AmazonRDS) |
| RDS gp3 storage | $0.133 per GB-month | Price List (AmazonRDS) |
| Secrets Manager | $0.40 per secret-month (6 secrets) | Price List (AWSSecretsManager) |
| CloudWatch alarms | $0.10 per alarm-month (9 alarms) | Price List (AmazonCloudWatch) |
| CloudWatch Logs ingestion | $0.5985 per GB | Price List (AmazonCloudWatch) |

## Estimated running cost

| Item | Design profile (2 tasks per service) | Demo profile (1 task per service) |
|---|---|---|
| Fargate: 8 or 4 tasks × (0.25 vCPU + 0.5 GB) = $0.01136 per task-hour | $0.091/h | $0.045/h |
| ALB (hourly + about 1 LCU) | $0.035/h | $0.035/h |
| NAT gateway † | $0.050/h | $0.050/h |
| Public IPv4 × 3 | $0.015/h | $0.015/h |
| RDS instance + 20 GB storage | $0.022/h | $0.022/h |
| Secrets, alarms, logs, ECR storage (pro-rated) | ≈ $0.006/h | ≈ $0.006/h |
| **Total** | **≈ $0.22/h ≈ $160/month** | **≈ $0.17/h ≈ $125/month** |

**Recommended approach:** deploy the demo profile only for evidence capture and the demonstration, then run
`terraform destroy`. A 4-hour evidence session costs roughly **$1–2**. One full day costs about **$4**.
Forgetting to destroy the environment costs about **$125–160 per month**.

## Resources that charge while idle

These cost money even with zero traffic: the **NAT gateway, ALB, RDS instance and public IPv4 addresses**, plus the Fargate
tasks while they are running. Secrets and alarms are billed per month. Scaling ECS services to 0
does **not** stop the NAT, ALB or RDS charges; only `terraform destroy` does. RDS deletion protection must be
switched off first: set `deletion_protection = false` and apply.

## Safeguards proposed

- An AWS Budget alert at $20 with e-mail notification. The student must create it, because it is an account setting.
- Every resource carries the tags `Project=campus-appointments` and `ManagedBy=terraform`, so all of them can be found and destroyed.
- Terraform state stays local and git-ignored. No resources are created outside Terraform except the ECR images pushed by Jenkins.

## Actual usage (1 Dec 2026)

Deployed to an **AWS Academy Learner Lab** account (us-east-1, lab credit, demo profile) from about 14:49 to 17:45 UTC, then destroyed.
The Learner Lab panel showed **"Used $1.8 of $50"** at 17:41. That panel updates with a delay, so the final charge for the session
may be somewhat higher. The estimate above (≈$0.17/h for the London demo profile) predicts roughly $0.5–0.6 for this run.
No real money was spent.
