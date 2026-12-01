# Campus Appointments – SWE7303 DevOps portfolio

A cloud-native appointment-booking platform made of three FastAPI microservices and an NGINX web frontend.
A Jenkins CI/CD pipeline builds, tests and scans each service independently. The AWS deployment design
(ECS Fargate, ALB, RDS PostgreSQL, ECR, Secrets Manager, CloudWatch) is written as Terraform.

| Component | Path | Port | Owns |
|---|---|---|---|
| User/Profile service | `services/user-service` | 8000 | `users_db`: registration, login (JWT), profiles |
| Booking service | `services/booking-service` | 8000 | `bookings_db`: slots, bookings, reschedule, cancel, completed/no-show |
| Notification service | `services/notification-service` | 8000 | `notifications_db`: in-app notifications |
| Web frontend | `frontend` | 8080 | – |
| Local ALB stand-in | `gateway` | 8080 (host) | path-based routing like the ALB |

## Quick start

```bash
docker compose up --build -d --wait            # open http://localhost:8080
jenkins/local/run-local-jenkins.sh             # lab Jenkins at http://localhost:8090
```

## Tests

```bash
cd services/booking-service && pip install -r requirements-dev.txt && python -m pytest --cov=app
python -m pytest tests/scripts                                 # deploy/rollback script logic (needs jq)
BASE_URL=http://localhost:8080 python -m pytest tests/integration
```

## Where things are

| Need | File |
|---|---|
| Pipeline | `Jenkinsfile`, `jenkins/` (lab Jenkins as code, rollback job), `scripts/` |
| Infrastructure | `infra/terraform/` (validated). Not yet applied: see `docs/AWS_COST_ESTIMATE.md` |
| Operations | `docs/RUNBOOK.md` (run, deploy, roll back, monitor, shut down) |
| API | `docs/API.md`, `docs/api/*.openapi.json` |
| Tests | `docs/TEST_REPORT.md` |
| Evidence | `docs/evidence/EVIDENCE_REGISTER.md`, `docs/evidence/screenshots/` |
| Diagrams | `docs/diagrams/*.mmd` (Mermaid sources) and `png/` |
| Report | `docs/report/SWE7303_Report.docx` (rebuild: `python docs/report/build_report.py`) |
| Audit trail | `PROJECT_EXECUTION_LOG.md`, `PROJECT_ASSUMPTIONS.md`, `PENDING_EVIDENCE.md` |

## Honest status

Verified: the application, the containers, all tests, the security scans, and 17 Jenkins builds. These include real deployments to AWS
(ECS Fargate, ALB, RDS) on an AWS Academy Learner Lab account on 1 Dec 2026, a zero-failure rolling update, and
circuit-breaker and manual rollback. Not verified: CloudWatch-alarm-triggered rollback, which failed in testing. The AWS environment has been
destroyed; recreate it with `scripts/tf.sh apply -var-file=demo.tfvars` (see `docs/RUNBOOK.md`).
