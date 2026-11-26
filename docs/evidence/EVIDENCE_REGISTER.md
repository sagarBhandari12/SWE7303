# Evidence register

Every screenshot is an unedited capture of the live system (Playwright driving the locally installed Google Chrome; `scripts/capture_evidence.py`).
Text evidence files are raw tool output. Capture times are file modification times (GMT).

## Screenshots

| ID | File | Captured | System | What it demonstrates | Requirement |
|---|---|---|---|---|---|
| S01 | `screenshots/EV-A01-app-sign-in-page.png` | 2026-11-26 19:50 | Web app (local stack) | Sign-in / registration page | Usable interface, user interaction |
| S02 | `screenshots/EV-A02-staff-created-slots.png` | 2026-11-26 19:50 | Web app | Staff published 3 slots (Create) | CRUD: create; role-based access |
| S03 | `screenshots/EV-A03-student-sees-available-slots.png` | 2026-11-26 19:50 | Web app | Student lists available slots (Read) | CRUD: read |
| S04 | `screenshots/EV-A04-student-booked-with-notification.png` | 2026-11-26 19:50 | Web app | Booking created; notification delivered by notification-service | CRUD: create; service-to-service communication |
| S05 | `screenshots/EV-A05-student-rescheduled-booking.png` | 2026-11-26 19:50 | Web app | Booking moved to another slot (Update) | CRUD: update |
| S06 | `screenshots/EV-A06-student-cancelled-booking.png` | 2026-11-26 19:50 | Web app | Booking cancelled; slot released (Delete/cancel) | CRUD: delete; status management |
| S07 | `screenshots/EV-A07-staff-marked-appointment-completed.png` | 2026-11-26 19:50 | Web app | Staff marked appointment completed; cancelled shown struck through | Status management; role-based access |
| S08 | `screenshots/EV-A08-health-bookings.png` | 2026-11-26 19:50 | booking-service via gateway | /api/bookings/health JSON with version | Health checks |
| S09 | `screenshots/EV-A08-health-notifications.png` | 2026-11-26 19:50 | notification-service via gateway | /api/notifications/health JSON with version | Health checks |
| S10 | `screenshots/EV-A08-health-users.png` | 2026-11-26 19:50 | user-service via gateway | /api/users/health JSON with version | Health checks |
| S11 | `screenshots/EV-J01-jenkins-dashboard.png` | 2026-11-26 19:52 | Jenkins 2.580.3 (local lab) | Dashboard with the multibranch job | Jenkins CI/CD |
| S12 | `screenshots/EV-J02-jenkins-multibranch-job.png` | 2026-11-26 19:52 | Jenkins | Multibranch job | Jenkins CI/CD |
| S13 | `screenshots/EV-J03-jenkins-stage-view-main.png` | 2026-11-26 19:52 | Jenkins | Stage view builds #1-#3 (fail, fail, pass) | Pipeline stages; failure gates |
| S14 | `screenshots/EV-J04-jenkins-build-3-pipeline-graph.png` | 2026-11-26 19:52 | Jenkins | Pipeline graph incl. parallel per-service branches | Multiple microservices |
| S15 | `screenshots/EV-J05-jenkins-build-3-test-results.png` | 2026-11-26 19:52 | Jenkins | JUnit test results build #3 | Automated testing |
| S16 | `screenshots/EV-J06-jenkins-build-3-console-end.png` | 2026-11-26 19:52 | Jenkins | Console end of successful build #3 | Successful pipeline execution |
| S17 | `screenshots/EV-J07-jenkins-build-1-failed-lint.png` | 2026-11-26 19:52 | Jenkins | Build #1 failed at ruff I001 | Failure gates |
| S18 | `screenshots/EV-J08-jenkins-branches-main-and-demo.png` | 2026-11-26 19:58 | Jenkins | Branches main (green) and demo/failing-unit-test (red) | Branching strategy |
| S19 | `screenshots/EV-J09-jenkins-stage-view-builds-1-to-5.png` | 2026-11-26 19:58 | Jenkins | Stage view builds #1-#5 incl. auto-triggered #4/#5 | Pipeline triggers; history |
| S20 | `screenshots/EV-J10-jenkins-regression-blocked-test-report.png` | 2026-11-26 19:58 | Jenkins | Regression caught: test_b06 failed, nothing built | Failed test prevents deployment |
| S21 | `screenshots/EV-J11-jenkins-build-5-selective-notification-only.png` | 2026-11-26 19:58 | Jenkins | Build #5 selected only notification-service | Independent service builds |

## Text and log evidence

| File | Captured | Content |
|---|---|---|
| `database-state-after-ui-walkthrough.txt` | 2026-11-26 19:50 | database state after ui walkthrough |
| `deploy-script-logic-tests-local.txt` | 2026-11-26 19:51 | deploy script logic tests local |
| `docker-compose-ps.txt` | 2026-11-26 19:50 | docker compose ps |
| `docker-images.txt` | 2026-11-26 19:50 | docker images |
| `gitleaks-scan-local.txt` | 2026-11-26 19:40 | gitleaks scan local |
| `integration-tests-failed-stale-dns.txt` | 2026-11-26 03:40 | integration tests failed stale dns |
| `integration-tests-local.txt` | 2026-11-26 03:42 | integration tests local |
| `jenkins-branch-demo-failing-unit-test-FAILED.log` | 2026-11-26 19:57 | jenkins branch demo failing unit test FAILED |
| `jenkins-build-1-FAILED-ruff-isort.log` | 2026-11-26 19:44 | jenkins build 1 FAILED ruff isort |
| `jenkins-build-2-FAILED-schema-race.log` | 2026-11-26 19:46 | jenkins build 2 FAILED schema race |
| `jenkins-build-2-compose-logs.txt` | 2026-11-26 19:46 | jenkins build 2 compose logs |
| `jenkins-build-3-SUCCESS.log` | 2026-11-26 19:52 | jenkins build 3 SUCCESS |
| `jenkins-build-4-SUCCESS-auto-triggered.log` | 2026-11-26 19:54 | jenkins build 4 SUCCESS auto triggered |
| `jenkins-build-5-SUCCESS-selective-notification-only.log` | 2026-11-26 19:56 | jenkins build 5 SUCCESS selective notification only |
| `pip-audit-initial-failure.txt` | 2026-11-26 03:36 | pip audit initial failure |
| `terraform-validate-local.txt` | 2026-11-26 03:44 | terraform validate local |
| `trivy-scan-initial-failure.txt` | 2026-11-26 03:41 | trivy scan initial failure |
| `trivy-scan-local.txt` | 2026-11-26 03:42 | trivy scan local |
| `unit-tests-and-static-analysis-local.txt` | 2026-11-26 19:59 | unit tests and static analysis local |

## Missing evidence (needs the student or AWS)

GitHub repository page and commit history (needs publication approval), Amazon ECR, ECS services/tasks, ALB target health, running app on the ALB URL, CloudWatch logs and dashboard, and AWS rollback events (need AWS access). Docker images/containers screenshots: text evidence exists (`docker-images.txt`, `docker-compose-ps.txt`); the student can add a terminal screenshot. See `PENDING_EVIDENCE.md`.
