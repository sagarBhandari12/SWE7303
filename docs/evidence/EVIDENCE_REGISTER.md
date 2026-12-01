# Evidence register

All screenshots are unedited captures of the live systems (Playwright driving the local Google Chrome: `scripts/capture_evidence.py`). Files prefixed `AWS-` were captured against the AWS deployment (ALB, us-east-1, 1 Dec 2026); the others against the local stack or the lab Jenkins.
`aws/cw-*.png` images were rendered by Amazon CloudWatch itself (GetMetricWidgetImage API). Text and log files are raw tool output with the AWS account ID replaced by `<ACCOUNT_ID>`. Times are file modification times (GMT).

## Screenshots

| ID | File | Captured | System | Demonstrates | Requirement |
|---|---|---|---|---|---|
| S01 | `screenshots/AWS-EV-A01-app-sign-in-page.png` | 2026-12-01 17:06 | Web app on AWS | Sign-in / registration page | Usable interface |
| S02 | `screenshots/AWS-EV-A02-staff-created-slots.png` | 2026-12-01 17:06 | Web app on AWS | Staff published 3 slots (Create) | CRUD create; roles |
| S03 | `screenshots/AWS-EV-A03-student-sees-available-slots.png` | 2026-12-01 17:06 | Web app on AWS | Student lists available slots (Read) | CRUD read |
| S04 | `screenshots/AWS-EV-A04-student-booked-with-notification.png` | 2026-12-01 17:06 | Web app on AWS | Booking created; notification from notification-service | CRUD; service communication |
| S05 | `screenshots/AWS-EV-A05-student-rescheduled-booking.png` | 2026-12-01 17:06 | Web app on AWS | Booking moved to another slot (Update) | CRUD update |
| S06 | `screenshots/AWS-EV-A06-student-cancelled-booking.png` | 2026-12-01 17:06 | Web app on AWS | Booking cancelled; slot released | CRUD delete; status |
| S07 | `screenshots/AWS-EV-A07-staff-marked-appointment-completed.png` | 2026-12-01 17:06 | Web app on AWS | Staff marked appointment completed | Status management; roles |
| S08 | `screenshots/AWS-EV-A08-health-bookings.png` | 2026-12-01 17:06 | Service via AWS ALB | Health JSON with version | Health checks |
| S09 | `screenshots/AWS-EV-A08-health-notifications.png` | 2026-12-01 17:06 | Service via AWS ALB | Health JSON with version | Health checks |
| S10 | `screenshots/AWS-EV-A08-health-users.png` | 2026-12-01 17:06 | Service via AWS ALB | Health JSON with version | Health checks |
| S11 | `screenshots/EV-A01-app-sign-in-page.png` | 2026-11-26 19:50 | Web app | Sign-in / registration page | Usable interface |
| S12 | `screenshots/EV-A02-staff-created-slots.png` | 2026-11-26 19:50 | Web app | Staff published 3 slots (Create) | CRUD create; roles |
| S13 | `screenshots/EV-A03-student-sees-available-slots.png` | 2026-11-26 19:50 | Web app | Student lists available slots (Read) | CRUD read |
| S14 | `screenshots/EV-A04-student-booked-with-notification.png` | 2026-11-26 19:50 | Web app | Booking created; notification from notification-service | CRUD; service communication |
| S15 | `screenshots/EV-A05-student-rescheduled-booking.png` | 2026-11-26 19:50 | Web app | Booking moved to another slot (Update) | CRUD update |
| S16 | `screenshots/EV-A06-student-cancelled-booking.png` | 2026-11-26 19:50 | Web app | Booking cancelled; slot released | CRUD delete; status |
| S17 | `screenshots/EV-A07-staff-marked-appointment-completed.png` | 2026-11-26 19:50 | Web app | Staff marked appointment completed | Status management; roles |
| S18 | `screenshots/EV-A08-health-bookings.png` | 2026-11-26 19:50 | Service via gateway/ALB | Health JSON with version | Health checks |
| S19 | `screenshots/EV-A08-health-notifications.png` | 2026-11-26 19:50 | Service via gateway/ALB | Health JSON with version | Health checks |
| S20 | `screenshots/EV-A08-health-users.png` | 2026-11-26 19:50 | Service via gateway/ALB | Health JSON with version | Health checks |
| S21 | `screenshots/EV-J01-jenkins-dashboard.png` | 2026-11-26 19:52 | Jenkins | Dashboard | Jenkins CI/CD |
| S22 | `screenshots/EV-J02-jenkins-multibranch-job.png` | 2026-11-26 19:52 | Jenkins | Multibranch job | Jenkins CI/CD |
| S23 | `screenshots/EV-J03-jenkins-stage-view-main.png` | 2026-11-26 19:52 | Jenkins | Stage view builds #1-#3 | Failure gates |
| S24 | `screenshots/EV-J04-jenkins-build-3-pipeline-graph.png` | 2026-11-26 19:52 | Jenkins | Parallel per-service branches | Multiple microservices |
| S25 | `screenshots/EV-J05-jenkins-build-3-test-results.png` | 2026-11-26 19:52 | Jenkins | JUnit test results | Automated testing |
| S26 | `screenshots/EV-J06-jenkins-build-3-console-end.png` | 2026-11-26 19:52 | Jenkins | Build #3 console end | Successful CI |
| S27 | `screenshots/EV-J07-jenkins-build-1-failed-lint.png` | 2026-11-26 19:52 | Jenkins | Build #1 failed at lint | Failure gates |
| S28 | `screenshots/EV-J08-jenkins-branches-main-and-demo.png` | 2026-11-26 19:58 | Jenkins | Branches main and demo | Branching |
| S29 | `screenshots/EV-J09-jenkins-stage-view-builds-1-to-5.png` | 2026-11-26 19:58 | Jenkins | Stage view builds #1-#5 | Triggers; history |
| S30 | `screenshots/EV-J10-jenkins-regression-blocked-test-report.png` | 2026-11-26 19:58 | Jenkins | Regression blocked | Failed test stops pipeline |
| S31 | `screenshots/EV-J11-jenkins-build-5-selective-notification-only.png` | 2026-11-26 19:58 | Jenkins | Only notification-service selected | Independent builds |
| S32 | `screenshots/EV-J12-jenkins-stage-view-aws-deployments.png` | 2026-12-01 17:07 | Jenkins | Stage view incl. AWS deployment builds | CD to AWS |
| S33 | `screenshots/EV-J13-jenkins-build-17-summary-success.png` | 2026-12-01 17:07 | Jenkins | Build #17 summary: success | CD to AWS |
| S34 | `screenshots/EV-J14-jenkins-build-17-deployed-and-smoke-tested.png` | 2026-12-01 17:07 | Jenkins | Build #17 deployed, smoke tests passed | CD to AWS; smoke tests |

## AWS evidence (`aws/`)

| File | Captured | Content |
|---|---|---|
| `aws/alb-ecr-alarms-after-build-15-20261201-1639.txt` | 2026-12-01 16:39 | alb ecr alarms after build 15 20261201 1639 |
| `aws/alb-ecr-alarms-final-20261201-1740.txt` | 2026-12-01 17:40 | alb ecr alarms final 20261201 1740 |
| `aws/cw-booking-rollback-tests-20261201-1740.png` | 2026-12-01 17:40 | cw booking rollback tests 20261201 1740 |
| `aws/cw-ecs-cpu-after-build-15-20261201-1639.png` | 2026-12-01 16:39 | cw ecs cpu after build 15 20261201 1639 |
| `aws/cw-ecs-cpu-final-20261201-1740.png` | 2026-12-01 17:40 | cw ecs cpu final 20261201 1740 |
| `aws/cw-latency-after-build-15-20261201-1639.png` | 2026-12-01 16:39 | cw latency after build 15 20261201 1639 |
| `aws/cw-latency-final-20261201-1740.png` | 2026-12-01 17:40 | cw latency final 20261201 1740 |
| `aws/cw-notification-failures-after-build-15-20261201-1639.png` | 2026-12-01 16:39 | cw notification failures after build 15 20261201 1639 |
| `aws/cw-notification-failures-final-20261201-1740.png` | 2026-12-01 17:40 | cw notification failures final 20261201 1740 |
| `aws/cw-requests-5xx-after-build-15-20261201-1639.png` | 2026-12-01 16:39 | cw requests 5xx after build 15 20261201 1639 |
| `aws/cw-requests-5xx-final-20261201-1740.png` | 2026-12-01 17:40 | cw requests 5xx final 20261201 1740 |
| `aws/ecs-services-after-build-15-20261201-1639.txt` | 2026-12-01 16:39 | ecs services after build 15 20261201 1639 |
| `aws/ecs-services-final-20261201-1740.txt` | 2026-12-01 17:40 | ecs services final 20261201 1740 |
| `aws/logs-insights-after-build-15-20261201-1639.txt` | 2026-12-01 16:39 | logs insights after build 15 20261201 1639 |
| `aws/logs-insights-final-20261201-1740.txt` | 2026-12-01 17:40 | logs insights final 20261201 1740 |
| `aws/monitoring-test-notification-outage-20261201-1706-INVALID-draining.txt` | 2026-12-01 17:18 | monitoring test notification outage 20261201 1706 INVALID draining |
| `aws/monitoring-test-notification-outage-20261201-1719.txt` | 2026-12-01 17:21 | monitoring test notification outage 20261201 1719 |
| `aws/post-destroy-inventory.txt` | 2026-12-01 17:45 | post destroy inventory |
| `aws/rollback-test-errors-20261201-1717-FAILED-alarm-too-slow.txt` | 2026-12-01 17:23 | rollback test errors 20261201 1717 FAILED alarm too slow |
| `aws/rollback-test-errors-20261201-1732-FAILED-alarm-1-period-still-too-slow.txt` | 2026-12-01 17:36 | rollback test errors 20261201 1732 FAILED alarm 1 period still too slow |
| `aws/rollback-test-manual-2-20261201-1737.txt` | 2026-12-01 17:40 | rollback test manual 2 20261201 1737 |
| `aws/rollback-test-manual-20261201-1723.txt` | 2026-12-01 17:26 | rollback test manual 20261201 1723 |
| `aws/rollback-test-unhealthy-20261201-1706.txt` | 2026-12-01 17:14 | rollback test unhealthy 20261201 1706 |

## Logs and text evidence

| File | Captured |
|---|---|
| `database-state-after-ui-walkthrough.txt` | 2026-11-26 19:50 |
| `deploy-script-logic-tests-local.txt` | 2026-11-26 19:51 |
| `docker-compose-ps.txt` | 2026-11-26 19:50 |
| `docker-images.txt` | 2026-11-26 19:50 |
| `github-repository.txt` | 2026-11-26 20:09 |
| `gitleaks-scan-local.txt` | 2026-11-26 20:04 |
| `integration-tests-aws.txt` | 2026-12-01 15:02 |
| `integration-tests-failed-stale-dns.txt` | 2026-11-26 03:40 |
| `integration-tests-local.txt` | 2026-11-26 03:42 |
| `jenkins-branch-demo-failing-unit-test-FAILED.log` | 2026-11-26 20:03 |
| `jenkins-build-1-FAILED-ruff-isort.log` | 2026-11-26 19:44 |
| `jenkins-build-10-SUCCESS-aws-prep.log` | 2026-11-26 20:13 |
| `jenkins-build-14-FAILED-trivy-new-cves.log` | 2026-12-01 15:05 |
| `jenkins-build-15-FAILED-false-rollback-detection.log` | 2026-12-01 17:45 |
| `jenkins-build-16-FAILED-transient-pip-download.log` | 2026-12-01 16:29 |
| `jenkins-build-17-deploy-to-aws.log` | 2026-12-01 17:45 |
| `jenkins-build-2-FAILED-schema-race.log` | 2026-11-26 19:46 |
| `jenkins-build-2-compose-logs.txt` | 2026-11-26 19:46 |
| `jenkins-build-3-SUCCESS.log` | 2026-11-26 19:52 |
| `jenkins-build-4-SUCCESS-auto-triggered.log` | 2026-11-26 19:54 |
| `jenkins-build-5-SUCCESS-selective-notification-only.log` | 2026-11-26 19:56 |
| `jenkins-build-6-SUCCESS-docs-only-no-services.log` | 2026-11-26 20:12 |
| `pip-audit-initial-failure.txt` | 2026-11-26 03:36 |
| `terraform-apply-aws-1-FAILED-cloudmap-denied.log` | 2026-12-01 17:45 |
| `terraform-apply-aws-2.log` | 2026-12-01 17:45 |
| `terraform-destroy-aws.log` | 2026-12-01 17:45 |
| `terraform-validate-local.txt` | 2026-11-26 03:44 |
| `trivy-scan-initial-failure.txt` | 2026-11-26 03:41 |
| `trivy-scan-local.txt` | 2026-11-26 03:42 |
| `unit-tests-and-static-analysis-local.txt` | 2026-11-26 19:59 |
| `zero-downtime-probe-build-15.txt` | 2026-12-01 15:48 |
| `zero-downtime-probe-build-17.txt` | 2026-12-01 17:05 |

## Not captured

AWS console screenshots: replaced by the API records above, because the Learner Lab environment was destroyed after testing. The GitHub repository page (private) can be captured by the student at any time.
