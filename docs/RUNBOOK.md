# Operations runbook: deploy, roll back, monitor

> **Status (1 Dec 2026):** every section has been executed. AWS work ran on an AWS Academy Learner Lab account (us-east-1)
> using `demo.tfvars` (LabRole, no Service Connect, 1 task per service), and was then destroyed. Measured results are in `docs/TEST_REPORT.md`.
> **Known gap:** CloudWatch-alarm rollback did not trigger in time (RB02). Use the manual rollback below.

## 1. Run the system locally (verified)

```bash
docker compose up --build -d --wait            # 6 containers; UI at http://localhost:8080
BASE_URL=http://localhost:8080 python -m pytest tests/integration -v
docker compose down                            # add -v to also delete the local database volume
```

## 2. Run the CI/CD pipeline on the local lab Jenkins (verified)

```bash
jenkins/local/run-local-jenkins.sh             # http://localhost:8090, job "Campus Appointments CI/CD"
```

* The job scans the repository every minute and builds any branch that has new commits.
* `main` and feature branches run every CI stage. The AWS stages run only on `main` **and** when the global variable
  `DEPLOY_ENABLED=true` (set in `jenkins/local/casc.yaml`).
* Lab trade-offs: no login, but the port is bound to 127.0.0.1 only; the controller runs as root to use the Docker socket. Do not reuse this setup on a shared server.

## 3. Provision AWS (not yet executed)

1. Sign in to the AWS CLI in your own terminal (`aws configure sso`). Read `docs/AWS_COST_ESTIMATE.md` first.
2. `cd infra/terraform && cp terraform.tfvars.example terraform.tfvars` and edit it.
3. `terraform init && terraform apply -target=aws_ecr_repository.svc`, which creates the registries first.
4. Push one image per service. The easiest way is to set `DEPLOY_ENABLED=true`, `ECR_REGISTRY` and `ALB_URL` in Jenkins and run `main`.
   Set `image_tag` in tfvars to that Git SHA.
5. `terraform apply`. No database bootstrap is needed: each service creates its own database on first start.

## 4. Deploy (zero-downtime rolling update)

The Jenkins `main` pipeline deploys: ECR push → approval → `scripts/deploy_service.sh <service> <sha>` for each
changed service (back end first) → smoke tests through the ALB. ECS keeps 100% healthy capacity (min 100%, max 200%),
starts new tasks, waits for two ALB health-check passes, then drains old tasks for 30 seconds.

## 5. Roll back

| Trigger | Mechanism | Action |
|---|---|---|
| New tasks fail to start or fail health checks | ECS deployment circuit breaker (rollback=true) | Automatic. `deploy_service.sh` notices and fails the build |
| 5xx alarm enters ALARM during the rollout | ECS deployment alarms (rollback=true) | Automatic |
| Smoke tests fail after a successful rollout | Jenkins `post { failure }` → `rollback_service.sh` | Automatic, to the revision recorded before the deploy |
| Defect found later | Jenkins job `jenkins/Jenkinsfile.rollback`, or run `scripts/rollback_service.sh <service> [task-def]` | Manual |

Rollback restores **code, not data**. Schema changes must be backward compatible (expand/contract).
The script logic is tested against a stub AWS CLI in `tests/scripts` (5 tests, run on every build).

## 6. Monitor

* **Logs:** CloudWatch log groups `/ecs/campus-prod/<service>`, one JSON line per request. Example Logs Insights query:
  `fields @timestamp, service, path, status, duration_ms, request_id | filter status >= 500 | sort @timestamp desc`
* **Trace one request across services:** `filter request_id = "<id>"`. The ID is returned in the `X-Request-ID` header.
* **Alarms** (SNS e-mail): target 5xx per service, unhealthy hosts, p95 latency > 1 s, NotificationFailures ≥ 3 in 5 minutes.
* **Dashboard:** `campus-prod`, showing requests, 5xx, p95 latency, CPU per service and notification failures.
* **When an alarm fires:** check the dashboard, then look at the ECS service events (failed tasks?), then use Logs Insights to filter by status and service. If the alarm started with a release, roll back (section 5) before investigating further.

## 7. Shut down (avoid charges)

`terraform destroy`. First set `deletion_protection = false` on the RDS instance and apply, then destroy. Scaling services to 0 does **not**
stop the NAT gateway, ALB or RDS charges.
