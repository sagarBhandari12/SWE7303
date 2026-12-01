# Project assumptions and unresolved requirements

## A. Fictional or illustrative details

These are inventions used to make the scenario concrete. They are labelled as such in the report.

| Item | Assumption |
|---|---|
| Organisation | "Northbridge University" Student Services. Fictional. |
| Business problem | E-mail and spreadsheet booking that causes double-bookings. Illustrative. |
| Stakeholders and users | Students, advisers, service manager, IT operations, DPO. Illustrative. |
| Team roles (Members A–D) | Illustrative plan. **Must be replaced with the real group allocation from the Week 7 proposal.** |
| Gantt dates | Weeks 1–15, 31 Aug – 11 Dec 2026, derived from Week 15 = 11 Dec. Illustrative plan, not a historical record. |
| Test users and data | Created by the test suites (`*@example.ac.uk`). Not real people. |

## B. Technical assumptions and decisions

| Decision | Rationale | Where documented |
|---|---|---|
| One RDS instance, three logical databases | Keeps cost down while preserving data ownership | Report 5.3, `rds.tf` |
| Rolling ECS deployment (min 100% / max 200%) | Alarm-based rollback is documented only for the rolling controller | Report 6.4 |
| HTTP-only ALB | No domain or ACM certificate available | Report 5.4, `alb.tf` |
| Shared HS256 JWT key | Simplicity; asymmetric keys or Cognito noted as future work | Report 5.4 |
| Schema created at start-up (no migrations) | Prototype simplification; recorded as a limitation | Report 6.4 |
| Region eu-west-2 | UK data residency | `variables.tf` |
| Fargate ARM64 (Graviton) | The build host is Apple Silicon (arm64); ARM64 Fargate is also cheaper than x86 | `ecs.tf` (changed in session 2) |
| AWS Academy Learner Lab deployment | us-east-1, LabRole, no Service Connect (Cloud Map denied), 1 task per service, no autoscaling, db.t3.micro. Design keeps the full configuration behind Terraform variables | report Table 9 |
| Local Jenkins in Docker | No Jenkins server available; local Jenkins costs nothing | `jenkins/` |

## C. Unresolved and awaiting decision

- AWS account access, region and budget approval. See `PENDING_EVIDENCE.md`.
- Approval to create a **private** GitHub repository under the signed-in GitHub account. The repository URL will reveal a GitHub username; check this against the brief's anonymous-marking rule.
- Programme name and College ID for the title page.
- Real group membership and division of work.
- The student's genuine personal experience for the reflection.
- Whether the University's GAI policy permits AI-generated code and text for this assessment, and how it must be declared.
