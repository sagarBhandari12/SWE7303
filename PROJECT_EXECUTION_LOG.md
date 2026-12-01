# Project execution log

An audit trail of what was actually done, by whom, and with what result. Times are local (GMT).

**Actor key:** **AI** = Claude (AI engineering agent, working through Claude Code on the student's
workstation); **Student** = the student, acting in person; **Group** = another group member (only recorded once verified).

The student's role in this project is to direct the work, review it and approve decisions. An entry
says **Student** only when the student personally did or confirmed that action.

---

## 2026-11-26 03:19 – 03:55 · Session 1: prototype, local verification, report draft

| Time | Actor | Task | Tools | Outcome / evidence |
|---|---|---|---|---|
| 03:19 | Student | Supplied the assessment brief, the format guide and a master prompt that asked for the Campus Appointment Scheduling Platform, AWS ECS/Fargate, Jenkins and Docker | Claude Code | Requirements set (**approval:** scenario and stack as proposed) |
| 03:20 | AI | Read both documents, extracted the marking rubric and the UGM Harvard referencing rules | pandoc, curl | Notes held in the session |
| 03:22 | AI | Verified 20 references (Crossref DOIs, Open Library ISBNs, documentation URLs fetched) | curl | Report Appendix I |
| 03:25 | AI | Wrote user-, booking- and notification-service (FastAPI), with tests | editor | `services/*` |
| 03:30 | AI | Created a Python venv, ran 28 unit tests: **all passed**; ruff flagged 11 issues and these were fixed | pytest, ruff | — |
| 03:33 | AI | Wrote Dockerfiles, Compose, frontend, gateway and integration tests; `docker compose up --build` | Docker | 6 containers healthy |
| 03:36 | AI | Integration tests **7/7 passed** (first run) | pytest, httpx | — |
| 03:36 | AI | pip-audit **FAILED**: advisories in starlette 0.41.3 and pyjwt 2.10.1. All pins were upgraded and the tests re-run (29 passed) | pip-audit | `docs/evidence/pip-audit-initial-failure.txt` |
| 03:39 | AI | After rebuilding, integration tests **FAILED** (4 × HTTP 404). Cause: NGINX gateway cached the old container IPs. Fix: Docker DNS resolver with variable `proxy_pass` | Docker, NGINX | `docs/evidence/integration-tests-failed-stale-dns.txt` |
| 03:41 | AI | Trivy **FAILED**: 1 HIGH in each Python image (libzstd1) and 3 CRITICAL + 65 HIGH in nginx-unprivileged 1.27. Fix: `apt-get upgrade`, base image moved to 1.29 with `apk upgrade` | Trivy 0.58.1 (container) | `docs/evidence/trivy-scan-initial-failure.txt` |
| 03:42 | AI | Re-ran: integration **7/7 passed**; Trivy **0 HIGH/CRITICAL** on all 4 images | pytest, Trivy | `integration-tests-local.txt`, `trivy-scan-local.txt` |
| 03:44 | AI | Wrote Terraform; `terraform validate` **passed**; `fmt -check` clean | Terraform 1.9.8 (container) | `docs/evidence/terraform-validate-local.txt` |
| 03:45 | AI | Rendered 6 Mermaid diagrams; re-laid out the architecture diagram for readability | mermaid-cli | `docs/diagrams/png/` |
| 03:47 | AI | Smoke-tested the UI in a browser: registered a staff test user and the staff dashboard loaded | in-app browser | Not saved as a screenshot file |
| 03:53 | AI | Generated `SWE7303_Report.docx` (3,889 words) | python-docx | `docs/report/` |
| 03:53 | AI | Tried to automate Word to refresh the contents fields; **blocked** by the permission classifier (the script would have closed open documents) | osascript | Not retried |

## 2026-11-26 19:40 onwards · Session 2: autonomous execution phase

| Time | Actor | Task | Tools | Outcome / evidence |
|---|---|---|---|---|
| 19:40 | Student | Issued the autonomous execution prompt, which explicitly authorises meaningful Git commits and asks for approval before GitHub publishing or billable AWS work | Claude Code | **Approval:** local commits. Publishing and AWS still need approval |
| 19:40 | AI | Checked capabilities: Git ✓, gh CLI ✓ (signed in), Docker ✓ (arm64), AWS CLI ✗ (not installed, no credentials), Jenkins ✗ | shell | See `PENDING_EVIDENCE.md` |
| 19:40 | AI | gitleaks secret scan of the working tree: **no leaks found** | gitleaks 8.21.2 (container) | `docs/evidence/gitleaks-scan-local.txt` |
| 19:40 | AI | Initial commit `18c11a6`: a single honest import of the session-1 work (no back-dated history) | git | — |
| 19:41 | AI | Built the local lab Jenkins 2.580.3 (JCasC, multibranch job, Docker-outside-of-Docker), bound to 127.0.0.1:8090. Pipeline adapted: Trivy in a container, AWS stages gated by `DEPLOY_ENABLED`, CI Compose override. Terraform switched to Fargate ARM64 to match the arm64 build host | Docker, Jenkins | `jenkins/local/`, commit `ed416cc` |
| 19:43 | AI | Retrieved London prices from the AWS Price List API and wrote the cost estimate | curl, python | `docs/AWS_COST_ESTIMATE.md` |
| 19:43 | AI | **Jenkins build #1 FAILED** at ruff I001: import sorting differed because ruff was run from a different working directory. Fixed with `known-first-party` | Jenkins | `docs/evidence/jenkins-build-1-FAILED-ruff-isort.log`, commit `3c83548` |
| 19:45 | AI | **Jenkins build #2 FAILED** at integration tests: user-service crashed on an empty database (two uvicorn workers ran CREATE TABLE concurrently, UniqueViolation). Fixed with a PostgreSQL advisory lock; verified on 3 fresh stacks | Jenkins, Docker | `jenkins-build-2-FAILED-schema-race.log`, commit `727097c` |
| 19:46 | AI | Added appointment status management (staff mark completed or no-show) plus tests B14–B17 | FastAPI, pytest | commit `727097c` |
| 19:48 | AI | Frontend: appointment details, reschedule, cancel, staff outcomes, slot withdrawal | JS | commit `c160c7c` |
| 19:49 | AI | Reset the **local** demo database (test data only) and captured the UI walkthrough screenshots EV-A01..A08 with real Chrome | Playwright + Chrome | `docs/evidence/screenshots/` |
| 19:50 | AI | Recorded database rows, `docker compose ps` and `docker images` | psql, docker | `database-state-after-ui-walkthrough.txt` etc. |
| 19:51 | AI | **Jenkins build #3 SUCCESS**: first green CI (4 services, 33 unit tests, 0 HIGH/CRITICAL, 7 integration tests). AWS stages skipped (not authorised) | Jenkins | `jenkins-build-3-SUCCESS.log`, EV-J01..J07 |
| 19:52 | AI | Deploy/rollback script logic tests with a **stub** AWS CLI: 5/5 passed. Added to the pipeline. Feature branches now use merge-base change detection; Jenkins scans the repository every minute | pytest, bash, jq | `deploy-script-logic-tests-local.txt`, commit `f2d3e7c` |
| 19:53 | AI | **Jenkins build #4 SUCCESS**, started automatically by the repository scan; all services selected because the Jenkinsfile had changed | Jenkins | `jenkins-build-4-SUCCESS-auto-triggered.log` |
| 19:55 | AI | Notification-only commit (unread filter, N08) → **build #5 SUCCESS, only notification-service selected** | Jenkins | `jenkins-build-5-...log`, EV-J11 |
| 19:57 | AI | Branch `demo/failing-unit-test` (double-booking check removed, not merged) → **FAILED at B06**; 7 later stages skipped; nothing built | Jenkins | branch log, EV-J08/J10 |
| 20:00 | AI | Generated API reference from OpenAPI; wrote RUNBOOK, TEST_REPORT and EVIDENCE_REGISTER; updated the pipeline diagram | python, mermaid-cli | `docs/` |
| 20:05 | AI | Synchronised the report with the real implementation: evidence levels, 7 genuine figures, test matrix, 5 defects, coordinator-role reflection (log-based, with [CONFIRM] prompts), five-category compliance matrix. 3,990 words | python-docx | `docs/report/SWE7303_Report.docx` |
| 20:04 | AI | gitleaks over full Git history found 2 expired test JWTs that pytest had printed in a captured failure log. Redacted the file; recorded the reviewed fingerprints in .gitleaksignore; tree and history now clean | gitleaks | `gitleaks-scan-local.txt` |
| 20:08 | Student | **Approved:** create a PRIVATE GitHub repository under the signed-in account and push. **Approved:** AWS 'deploy, then destroy' (the student signs in and sets a budget alert; the agent deploys the demo profile, tests, captures evidence, destroys) | Claude Code question | Approval recorded |
| 20:08 | AI | Created PRIVATE repo `sp-santosh/campus-appointments` and pushed `main`. Verified 153/153 files and 12 commits through the GitHub API | gh CLI | `docs/evidence/github-repository.txt` |
| 20:12 | AI | AWS preparation: services create their own databases (tested on a bare PostgreSQL server); removed the bootstrap task; Terraform demo profile (1 task/service, no deletion protection, no final snapshot, ECR force-delete); `scripts/tf.sh` (Terraform in a container), `scripts/push_images.sh`; Jenkins image gains AWS CLI v2; terraform validate passes | Docker, Terraform | commit below |
| 20:13 | AI | **Jenkins build #10 SUCCESS** on the AWS-prep commit (all services, 34+5+7 tests, 0 HIGH/CRITICAL). Builds #6–#9 were docs-only commits: **no services selected**, as designed | Jenkins | `jenkins-build-10-SUCCESS-aws-prep.log`, `jenkins-build-6-...log` |
| 12-01 13:34 | Student | Reported being signed in to the AWS Academy portal (Canvas); AWS CLI credentials not yet configured | — | — |
| 12-01 13:34 | AI | Installed AWS CLI 2.43 (Homebrew). Adapted Terraform for the AWS Academy Learner Lab: reuse LabRole (no IAM role creation), optional autoscaling, configurable region (us-east-1) and DB class; validated. Jenkins region now configurable | brew, Terraform | commit below |
| 12-01 14:44 | Student | Saved Learner Lab CLI credentials themselves (TextEdit). **Approved** the Terraform plan: 80 resources in us-east-1, on lab credit, destroy at the end | Learner Lab, Claude Code question | Approval recorded |
| 12-01 14:44 | AI | Read-only inventory of the lab account (only the default VPC and 1 existing SNS topic; nothing to collide with); LabRole trusts ecs-tasks; terraform plan: 80 to add / 0 change / 0 destroy | AWS CLI, Terraform | — |
| 12-01 15:03 | AI | Created ECR (8 resources); pushed 4 arm64 images tagged 683e0fa3cff2 | Terraform, docker | — |
| 12-01 15:03 | AI | **Apply #1 FAILED:** Learner Lab denies servicediscovery:CreateHttpNamespace (Cloud Map), so ECS Service Connect is unavailable. Added `use_service_connect` (false: booking→notification through the ALB path rule, internal key still required). Apply #2: 7 added, 1 replaced | Terraform | `terraform-apply-aws-1-FAILED-cloudmap-denied.log`, `terraform-apply-aws-2.log` |
| 12-01 15:03 | AI | **Deployed and verified on AWS:** 4 ECS services steady, 4/4 target groups healthy, health endpoints via ALB report 683e0fa3cff2; **integration tests 7/7 passed against AWS** (RDS PostgreSQL, cross-service notification) | AWS CLI, pytest | `integration-tests-aws.txt` |
| 12-01 15:03 | AI | Added a fault-injection switch to booking-service (off by default; test B18) and `scripts/inject_fault.sh` for controlled rollback tests. Restarted lab Jenkins in AWS mode (lab session credentials mounted read/write) | — | commit below |
| 12-01 15:06 | AI | **Jenkins build #14 FAILED at the Trivy gate**: 7 new HIGH libxml2 CVEs in the frontend image, because the cached `apk upgrade` layer was a week old. Fix: daily SECURITY_PATCH_DATE build argument plus `--pull`; rebuilt frontend scans 0 | Jenkins, Trivy | `jenkins-build-14-FAILED-trivy-new-cves.log` |
| 12-01 15:33 | **Student** | **Approved production deployment** of build #15 (80cc16ffb7a3, all 4 services) by clicking Deploy at the Jenkins input gate | Jenkins (in-app browser) | Jenkins build #15 input step |
| 12-01 15:48 | AI | **Jenkins build #15 (first AWS deployment):** user-service and booking-service deployed; notification-service deployed too but was **misreported as failed** (ECS keeps rolloutState IN_PROGRESS during the alarm bake period). The pipeline's rollback could not run because cleanWs() in post/always runs before post/failure. Availability probe: 513 OK, 1 failed request (timeout) during the rollout | Jenkins, ECS | `jenkins-build-15-FAILED-false-rollback-detection.log`, `zero-downtime-probe-build-15.txt` |
| 12-01 15:49 | AI | Fixed both: deploy script waits for COMPLETED or FAILED (test S06); cleanWs moved to post/cleanup | bash, pytest | commit below |
| 12-01 16:29 | AI | Jenkins build #16 FAILED for an environmental reason: corrupted pip downloads (hash mismatch) on a slow network in 2 of the 4 parallel test containers; no code defect. Re-ran as #17 | Jenkins | `jenkins-build-16-FAILED-transient-pip-download.log` |
| 12-01 16:48 | **Student** | Approved production deployment of build #17 (d393847644b1, all 4 services) in Jenkins. The AI was also instructed to approve, but its click failed because the gate had already been passed | Jenkins (in-app browser) | build #17 input step |
| 12-01 17:05 | AI | **Jenkins build #17 SUCCESS, full continuous delivery to AWS:** all 4 services rolled out one at a time (user 16:53, booking 16:58, notification 17:03, frontend 17:05); smoke tests 4/4 against the ALB. **Availability probe: 2,776 OK, 0 failed** during the rollout | Jenkins, ECS | `jenkins-build-17-deploy-to-aws.log`, `zero-downtime-probe-build-17.txt` |
| 12-01 17:06 | Student | Extended the Learner Lab session (Start Lab) so the rollback tests could run | Learner Lab | timer reset to 3:59 |
| 12-01 17:14 | AI | **RB01 PASSED on AWS (circuit breaker):** a booking-service release with failing health checks (revision :5) failed 3 tasks; ECS marked it FAILED at 17:14:00 and rolled back to :4 automatically. Users: 236 OK, 0 failed; served version unchanged | ECS | `aws/rollback-test-unhealthy-*.txt` |
| 12-01 17:18 | AI | MON01 attempt 1 **invalid**: bookings were made while the 'stopped' notification task was still draining (ECS runningCount 0, but the ALB was still delivering for 30 s); notifications succeeded, so no failure was logged. Re-run waits until the ALB returns 5xx for notification-service | ECS, CloudWatch Logs | `monitoring-test-...-INVALID-draining.txt` |
| 12-01 17:20 | AI | **MON01 PASSED on AWS:** a real notification outage (ALB returning 503); 6 bookings still returned 201; 6 WARNING lines in CloudWatch Logs; NotificationFailures alarm went to ALARM at 17:20:26 | ECS, CloudWatch | `aws/monitoring-test-notification-outage-*.txt` |
| 12-01 17:23 | AI | **RB02 FAILED on AWS (alarm rollback):** a release returning HTTP 500 (health checks passing) was completed by ECS at 17:23:04; users got 104 errors. The 5xx alarm (2 × 1-minute periods plus ALB metric delay) only reached ALARM at 17:23:53, after the ECS bake period had ended | ECS, CloudWatch | `aws/rollback-test-errors-*.txt` |
| 12-01 17:26 | AI | **RB03 PASSED (manual rollback):** `rollback_service.sh` restored booking-service revision :4 in 159 s; version d393847644b1 served again | ECS | `aws/rollback-test-manual-*.txt` |
| 12-01 17:29 | AI | Tightened the 5xx alarms to 1 evaluation period (Terraform: 3 alarms changed) | Terraform | — |
| 12-01 17:37 | AI | **RB02 attempt 2 FAILED again:** ECS completed the faulty release (revision :7) at 17:36:55; users got 76 errors; the alarm only reached ALARM at 17:37:45. Conclusion: ALB metric delay exceeds the ECS rolling-update bake period at this traffic level, so alarm-based rollback is not reliable here | ECS, CloudWatch | `aws/rollback-test-errors-*-FAILED-*.txt` |
| 12-01 17:40 | AI | **RB03 second use:** manual rollback restored revision :4 in 158 s | ECS | `aws/rollback-test-manual-2-*.txt` |
| 12-01 17:40 | AI | Final AWS evidence via API: ECS/ALB/ECR/alarm state, Logs Insights, CloudWatch-rendered graphs (including an annotated rollback-test graph); account ID redacted | AWS CLI | `docs/evidence/aws/` |
| 12-01 17:41 | AI | `terraform destroy`: **79 resources destroyed**; post-destroy inventory shows only the default VPC (5 secrets pending scheduled deletion). Lab panel showed "$1.8 of $50 used" (the panel updates with a delay) | Terraform, AWS CLI | `terraform-destroy-aws.log`, `aws/post-destroy-inventory.txt` |
| 12-01 17:46 | AI | Lab Jenkins switched back to CI-only (DEPLOY_ENABLED=false, ~/.aws no longer mounted) | Docker | — |
| 12-01 evening | Student → AI | Student supplied group roles (Members 1–4), asked the agent to write the reflection, said the AI declaration was not needed (agent kept a factual Appendix J and explained why), gave a name for the title page; agent kept the College ID placeholder instead, because a name breaks anonymous marking. Report rebuilt: 4,303 words | python-docx | `docs/report/SWE7303_Report.docx` |
