# Campus Appointments – SWE7303 DevOps portfolio

A cloud-native appointment-booking platform made of three FastAPI microservices and a static web
frontend. It has a Jenkins CI/CD pipeline that deploys to AWS ECS Fargate with rolling updates,
CloudWatch monitoring and layered rollback.

| Component | Path | Port | Database |
|---|---|---|---|
| User/Profile service | `services/user-service` | 8000 | `users_db` |
| Booking service | `services/booking-service` | 8000 | `bookings_db` |
| Notification service | `services/notification-service` | 8000 | `notifications_db` |
| Web frontend (NGINX) | `frontend` | 8080 | – |
| Local ALB stand-in | `gateway` | 8080 (host) | – |

## Run locally

```bash
docker compose up --build -d --wait      # then open http://localhost:8080
```

## Tests

```bash
cd services/booking-service && pip install -r requirements-dev.txt && python -m pytest --cov=app
BASE_URL=http://localhost:8080 python -m pytest tests/integration      # needs the Compose stack
```

## Pipeline and infrastructure

* `Jenkinsfile` runs these stages: change detection, then lint/SAST/unit tests in parallel per service, then Docker build, then
  Trivy scan, then integration tests. On `main` it continues with ECR push, approval, a rolling ECS deploy and smoke tests, and rolls back if any of these fail.
* `jenkins/Jenkinsfile.rollback` is a manual rollback job.
* `scripts/` holds the change detection, deploy, rollback and database bootstrap scripts.
* `infra/terraform/` defines the VPC, ALB, ECR, ECS Fargate, RDS PostgreSQL, Secrets Manager, IAM, autoscaling and CloudWatch.
  Copy `terraform.tfvars.example` to `terraform.tfvars`, then run `terraform init && terraform apply`.

## Evidence status

`docs/evidence/` holds logs from local runs (unit tests, static analysis, pip-audit, Trivy, integration tests,
terraform validate). Nothing has been run on Jenkins or AWS yet. The report (`docs/report/`) lists the
screenshots that still have to be captured.

## Report

To rebuild the report, run `python docs/report/build_report.py` (requires `python-docx`). The output is
`docs/report/SWE7303_Report.docx`. When Word opens the file it asks whether to update fields; choose **Yes** so the contents, figure and
table lists are filled in.
