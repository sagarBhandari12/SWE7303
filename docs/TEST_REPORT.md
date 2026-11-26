# Test report – Campus Appointments

Generated from actual executions on 26 Nov 2026. The **Actor** column shows who ran each test: AI = the Claude agent on the student's workstation, Jenkins = the
local lab Jenkins pipeline. No result here has been typed in by hand without an execution behind it. Tests that could not run are
marked **Not executed**, with the reason.

## Summary

| Suite | Count | Result | Where executed | Evidence |
|---|---|---|---|---|
| user-service unit/API | 9 | 9 passed, coverage 94% | Local + Jenkins #3–#4 | `evidence/unit-tests-and-static-analysis-local.txt`, `jenkins-build-3-SUCCESS.log` |
| booking-service unit/API | 17 | 17 passed, coverage 92% | Local + Jenkins #3–#4 | same |
| notification-service unit/API | 8 | 8 passed, coverage 92% | Local + Jenkins #5 | `jenkins-build-5-SUCCESS-selective-notification-only.log` |
| Deploy/rollback script logic (stub AWS CLI) | 5 | 5 passed | Local + Jenkins #4–#5 | `deploy-script-logic-tests-local.txt` |
| Integration (full stack, PostgreSQL) | 7 | 7 passed | Local + Jenkins #3–#5 | `integration-tests-local.txt`, Jenkins logs |
| Static analysis (ruff, Bandit) | – | 0 findings | Local + Jenkins | unit-tests file |
| Dependency audit (pip-audit) | 3 files | initial **FAIL** → 0 known vulnerabilities | Local + Jenkins | `pip-audit-initial-failure.txt` |
| Image scan (Trivy HIGH/CRITICAL, fixable) | 4 images | initial **FAIL** → 0 | Local + Jenkins | `trivy-scan-initial-failure.txt`, `trivy-scan-local.txt` |
| Secret scan (gitleaks) | repository | no leaks | Local | `gitleaks-scan-local.txt` |
| IaC validation (terraform validate/fmt) | – | valid | Local (container) | `terraform-validate-local.txt` |

## Detailed matrix

| ID | Objective | Procedure | Expected | Actual | Status | Evidence |
|---|---|---|---|---|---|---|
| U01–U09 | User registration, login, profile CRUD, authorisation | pytest `services/user-service/tests` | Correct codes; hash never returned | 9/9 passed | Pass | unit-tests file |
| B01–B13 | Slot and booking CRUD, double-booking, reschedule, cancel, ownership | pytest | Rules enforced | 13/13 passed | Pass | same |
| B14–B17 | Status management (completed / no-show), terminal-state rules, slot-owner read | pytest | 200 / 403 / 404 / 409 / 422 as designed | 4/4 passed | Pass | same |
| B10 | Booking survives notification-service outage | Notifier aimed at a closed port | 201, WARNING logged | Passed | Pass | same |
| N01–N08 | Notification internal key, ownership, read/delete, unread filter | pytest | As designed | 8/8 passed | Pass | same |
| S01–S04 | Deploy script detects ECS auto-rollback; rollback picks previous or explicit revision | pytest + stub AWS CLI | Exit codes and calls as designed | 4/4 passed | Pass (logic only) | deploy-script file |
| S05 | Change detection selects only the touched service | pytest in a temporary Git repo | `[notification-service]` | Passed | Pass | same |
| I01 | Health of every service through the gateway | pytest + httpx | 200 ×4 | Passed | Pass | integration file |
| I02 | Booking journey across 3 services + database | register → slot → book → notification → 409 → cancel → re-book | As designed | Passed | Pass | same |
| I03 | Notification endpoint not writable from outside | POST without key | 401 | Passed | Pass | same |
| I04 | Deployed version equals build SHA | `/health` version | equal | Passed (Jenkins: SHA; local: "local") | Pass | Jenkins logs |
| UI01 | Full CRUD and status lifecycle in a real browser | Playwright + Chrome: publish 3 slots, book, reschedule, book + cancel, staff marks completed | UI and database reflect each step | As expected; database rows confirm | Pass | `screenshots/EV-A01..A08`, `database-state-after-ui-walkthrough.txt` |
| D01 | Containers build and start healthy | `docker compose up --build --wait` | 6 healthy | 6 running, 5 with health checks healthy | Pass | `docker-compose-ps.txt` |
| D02 | Fresh database start-up (race regression) | 3 × fresh Compose projects | All healthy | 3/3 healthy | Pass | log entry 19:46 |
| P01 | Pipeline green on valid commit | Jenkins `main` #3 | All CI stages pass | SUCCESS | Pass | `jenkins-build-3-SUCCESS.log`, EV-J03/J04 |
| P02 | Commit triggers pipeline automatically | Commit → repository scan | Build starts without manual action | #4 and #5 started automatically | Pass | Jenkins #4/#5 |
| P03 | Only changed service processed | notification-only commit | `[notification-service]` | #5 selected only notification-service | Pass | EV-J11 |
| P04 | Failing test blocks the pipeline | `demo/failing-unit-test` branch removes the double-booking check | Stops at unit tests; no image built | B06 failed (201 ≠ 409); 7 later stages skipped; nothing built | Pass | EV-J10, branch log |
| P05 | Lint/config regression caught | Jenkins #1 | Build fails | FAILED (ruff I001) → fixed | Pass (defect found) | build-1 log |
| P06 | Start-up race caught | Jenkins #2 | Build fails | FAILED (UniqueViolation) → fixed | Pass (defect found) | build-2 logs |
| DEP01 | ECR push and rolling deployment on ECS | Jenkins `main` with `DEPLOY_ENABLED=true` | 100% capacity kept | – | **Not executed**: no AWS access authorised | – |
| DEP02 | Smoke tests against the ALB | pytest -m smoke | Pass | – | **Not executed**: as above | – |
| RB01 | Circuit-breaker rollback | Deploy an image whose health check fails | ECS rolls back | – | **Not executed**: as above | – |
| RB02 | Alarm-based rollback | Deploy a version returning 5xx | Alarm → rollback | – | **Not executed**: as above | – |
| RB03 | Manual rollback job | `Jenkinsfile.rollback` | Previous revision serving | – | **Not executed**: as above | – |
| MON01 | CloudWatch alarm on notification failures | Stop notification-service in AWS | Alarm + SNS e-mail | – | **Not executed**: as above | – |

## Known limitations of the test suite

* Unit tests use SQLite. PostgreSQL behaviour (locking, the advisory lock) is exercised only by the integration and start-up tests.
* No load, performance or penetration testing has been done. No figures for latency or availability are claimed.
* The rollback *logic* is tested against a stub. Real ECS rollback has not been observed.
