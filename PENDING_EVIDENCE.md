# Pending evidence and actions that need the student

Updated 2026-11-26. Tick each item when done and record it in `PROJECT_EXECUTION_LOG.md` as **Student**.

## 1. Decisions and approvals (blocking)

- [ ] **GitHub publication:** approve creating a **private** repository and pushing to it. The `gh` CLI is signed in as a
      GitHub account. Confirm that is the account you want to use. The repository URL will show its username, so check
      the brief's anonymous-marking rule (College ID only) and ask your tutor how to share the link anonymously,
      for example by adding the tutor as a collaborator.
- [ ] **AWS:** decide whether to deploy. Read `docs/AWS_COST_ESTIMATE.md`: about $0.17–0.22 per hour, and **about $125–160 per month if
      not destroyed**. If you approve:
  1. Install the AWS CLI yourself (`brew install awscli`) and sign in yourself with
     `aws configure sso` (preferred) or `aws configure` in **your own terminal**. Never paste keys into chat.
  2. Use an IAM identity that is allowed to create VPC, ECS, ECR, RDS, ELB, IAM roles, Secrets Manager and CloudWatch resources.
  3. Create an AWS Budget alert (for example $20) in the Billing console.
  4. Tell Claude which AWS profile and region to use.

## 2. Evidence that only you can produce or confirm

| ID | Evidence | Why it needs you |
|---|---|---|
| P1 | GitHub repository page and commit history | Needs publication approval |
| P2 | AWS console screenshots (ECR, ECS, ALB, CloudWatch) | Needs your AWS sign-in; you must check that no account ID or e-mail is visible |
| P3 | Rollback test in AWS | Needs a deployed environment |
| P4 | Practical demonstration rehearsal | Has to be you presenting |
| P5 | Reflection: your genuine experience | Only you can describe what you did and how you felt (fill in `[CONFIRM]` passages) |
| P6 | Real group roles and Week 7 proposal | Table 6 is illustrative |
| P7 | College ID and programme name | Title page |
| P8 | AI-use declaration (Appendix J) | Must follow the University's GAI policy |
| P9 | Witness a Jenkins build yourself: open http://localhost:8090, run "Build Now" on `main` and watch the stages | Turns "AI ran it" into "I ran and verified it" for your reflection |

## 3. Evidence that will be impossible without AWS

ECR push, ECS rolling deployment, ALB health checks, CloudWatch logs and dashboard, alarm-based and
circuit-breaker rollback (tests DEP01, DEP02, RB01–RB03, MON01). Until AWS is approved, the report marks these as
**Documented but not implemented in the cloud** and gives the reason.
