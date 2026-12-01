"""Main report content (sections 1-12). Each block is a tuple; only 'p' and
'ul' blocks inside sections 1-12 count towards the word count, matching the
brief's exclusions (references, figures, tables, appendices; code listings
and evidence placeholders are also excluded)."""

D = "../diagrams/png/"

MAIN = [
# =========================================================== 1 INTRODUCTION
("h1", "1. Introduction"),
("h2", "1.1 Business problem"),
("p", "Northbridge University (a fictional organisation used throughout this report) runs advising, "
      "careers, wellbeing and international-student appointments through e-mail threads and shared "
      "spreadsheets. The process produces double-bookings, gives students no self-service view of availability "
      "and relies on staff to send confirmations by hand. Demand is also highly seasonal: enrolment, "
      "examination and visa deadlines create short peaks during which the service must remain available "
      "and change must still be possible. The university therefore needs a small, reliable online service "
      "that can be changed frequently and safely by a modest team."),
("p", "These conditions make a DevOps approach appropriate rather than merely fashionable. DevOps combines "
      "cultural change with automation of the delivery lifecycle so that small, frequent changes reach users "
      "quickly while stability is preserved (Kim et al., 2021). Forsgren et al. (2018) report that high "
      "delivery performance, measured through deployment frequency, lead time, change failure rate and time "
      "to restore service, is associated with better organisational outcomes. Leite et al. (2019) caution, however, that DevOps is frequently reduced to "
      "tooling; the evaluation in this report therefore considers practices and trade-offs as well as tools."),
("h2", "1.2 Aim and objectives"),
("p", "The aim is to design, build and evaluate a cloud-native Campus Appointment Scheduling Platform, "
      "composed of independently deployable microservices on Amazon Web Services (AWS), together with an "
      "automated pipeline that builds, tests, scans and deploys each service with minimal downtime, "
      "monitors it and rolls it back on failure. Table 1 maps the measurable objectives to the module "
      "learning outcomes."),
("table", "Project objectives mapped to learning outcomes",
 ["ID", "Objective (measurable)", "LO"],
 [["O1", "Implement three FastAPI microservices and a web frontend providing full CRUD over users, slots, bookings and notifications", "LO1"],
  ["O2", "Containerise every component and run the whole stack locally with one Docker Compose command", "LO1, LO3"],
  ["O3", "Automate lint, security analysis, unit tests (coverage gate of 80%), image scanning and integration tests in a Jenkins pipeline", "LO1, LO3"],
  ["O4", "Define the AWS environment (VPC, ALB, ECS Fargate, ECR, RDS, Secrets Manager, CloudWatch) as Terraform code", "LO1, LO3"],
  ["O5", "Deploy only changed services using rolling updates that keep 100% of healthy capacity", "LO1, LO2"],
  ["O6", "Provide three layers of rollback: ECS circuit breaker, CloudWatch-alarm rollback and pipeline/manual rollback", "LO2"],
  ["O7", "Critically evaluate the chosen strategies and tools against credible alternatives", "LO2, LO3"]],
 [1.2, 12.3, 2.3]),
("h2", "1.3 Evidence status and report structure"),
("p", "To keep claims honest, every result is classed as **verified**, meaning executed with logs or "
      "screenshots in `docs/evidence/`, or **not verified**, meaning designed or configured only. The "
      "application, tests, security gates and seventeen Jenkins builds were executed locally; the "
      "infrastructure was then deployed with Terraform to an AWS Academy Learner Lab account on 1 "
      "December 2026, where Jenkins performed real rolling deployments and rollback and monitoring "
      "behaviour was tested before the environment was destroyed. Sections 2 and 3 describe the "
      "application and team, Sections 4 to 7 the methodology, architecture, pipeline and implementation, "
      "Sections 8 to 10 testing, evidence and scheduling, and Sections 11 and 12 the reflection and "
      "conclusions."),

# ======================================================= 2 PROJECT OVERVIEW
("h1", "2. Project Overview"),
("h2", "2.1 Application, stakeholders and users"),
("p", "The platform lets members of staff publish appointment slots and lets students register, browse "
      "free slots, book, reschedule and cancel appointments, and read notifications about each change; staff "
      "record whether each appointment was completed or missed. "
      "Table 2 identifies the stakeholders. Students and staff interact through a responsive single-page "
      "web interface; every action becomes a REST call that the load balancer routes to the service that "
      "owns the data."),
("table", "Stakeholders and users",
 ["Stakeholder", "Role in the system", "Main concern"],
 [["Students", "Register, book, reschedule and cancel appointments", "Availability at peak times, simple interface"],
  ["Advisers / staff", "Publish and withdraw slots, view bookings on their slots", "No double-bookings, accurate schedule"],
  ["Student Services manager", "Service owner and product owner", "Reliability, auditability, cost"],
  ["IT operations / DevOps team", "Build, deploy and operate the platform", "Automation, observability, safe rollback"],
  ["Data protection officer", "Oversees personal data handling", "Least privilege, encryption, UK data residency"]],
 [3.8, 6.5, 6.5]),
("h2", "2.2 Requirements"),
("p", "Tables 3 and 4 list the functional and non-functional requirements. The non-functional "
      "requirements are deliberately expressed as design targets rather than achieved figures, because "
      "no production measurements exist yet."),
("table", "Functional requirements",
 ["ID", "Requirement", "Owning service", "Status"],
 [["FR1", "A user can register as student or staff and sign in, receiving a time-limited token", "user-service", "Implemented and verified"],
  ["FR2", "A user can read, update and delete only their own profile", "user-service", "Implemented and verified"],
  ["FR3", "Staff can create, list and delete appointment slots", "booking-service", "Implemented and verified"],
  ["FR4", "Students can book a free slot; a slot can never be booked twice", "booking-service", "Implemented and verified"],
  ["FR5", "Students can reschedule or cancel their own booking; cancelled slots become free", "booking-service", "Implemented and verified"],
  ["FR6", "Every booking change creates a notification visible to the student", "notification-service", "Implemented and verified"],
  ["FR7", "Users can mark notifications as read and delete them", "notification-service", "Implemented and verified"],
  ["FR8", "Staff can mark a confirmed appointment completed or no-show; final states cannot change", "booking-service", "Implemented and verified"]],
 [1.2, 8.8, 3.2, 3.6]),
("table", "Non-functional requirements (design targets)",
 ["ID", "Category", "Requirement", "How it is addressed"],
 [["NFR1", "Availability", "No planned downtime during deployments", "Rolling update, min. healthy 100%, ALB health checks (Section 6.5)"],
  ["NFR2", "Resilience", "Loss of one Availability Zone or task must not stop the service", "Two tasks per service across two AZs; RDS Multi-AZ optional"],
  ["NFR3", "Scalability", "Absorb enrolment peaks without manual action", "ECS target-tracking autoscaling, 2-6 tasks per service"],
  ["NFR4", "Security", "Least privilege; no secrets in code or images", "Private subnets, security groups, IAM roles, Secrets Manager"],
  ["NFR5", "Observability", "Failures detected within minutes", "CloudWatch logs, metrics, alarms, dashboard, SNS"],
  ["NFR6", "Recoverability", "A failed release can be reverted in minutes", "Circuit breaker, alarm rollback, scripted rollback"],
  ["NFR7", "Maintainability", "Each service can change and deploy independently", "Database per service, change detection in Jenkins"]],
 [1.4, 2.6, 5.6, 7.2]),
("h2", "2.3 Microservices, CRUD operations and data storage"),
("p", "The domain is decomposed by business capability (Newman, 2021) into three back-end services and a "
      "static frontend (Table 5). Each service owns one PostgreSQL database and exposes it only through its "
      "API, following the database-per-service pattern (Richardson, 2018). This decomposition is small "
      "enough for a student team but still exercises the problems that make microservices delivery hard: "
      "cross-service authentication, synchronous dependencies and independent release."),
("table", "Microservice responsibilities, CRUD endpoints and data ownership",
 ["Service", "Responsibility", "Main endpoints (CRUD)", "Data store"],
 [["frontend (NGINX)", "Serves the HTML/JavaScript user interface", "GET / (static files)", "None"],
  ["user-service (FastAPI)", "Registration, login, JWT issuing, profiles", "POST /api/users (C); POST /api/auth/login; GET (R), PUT (U), DELETE (D) /api/users/{id}", "users_db: users"],
  ["booking-service (FastAPI)", "Slots and bookings, double-booking prevention", "POST/GET/DELETE /api/slots; POST (C), GET (R), PUT (U), DELETE (cancel) /api/bookings[/{id}]; PATCH .../status (U)", "bookings_db: slots, bookings"],
  ["notification-service (FastAPI)", "Stores and serves notifications", "POST /api/notifications (internal, C); GET (R); PATCH .../read (U); DELETE (D)", "notifications_db: notifications"]],
 [3.4, 4.0, 6.2, 3.2]),

# ========================================================= 3 WORK DIVISION
("h1", "3. Task and Work Division"),
("p", "Table 6 is an illustrative plan for a four-person team; member names are anonymised and the "
      "allocation must be confirmed against the group's actual Week 7 proposal. Responsibilities are "
      "divided by capability rather than by tool, and every member owns at least one quality gate, so that "
      "delivery is a shared responsibility instead of a hand-off to an operations specialist (Kim et al., "
      "2021). Integration points are explicit: Member B's pipeline consumes Member A's tests and Member C's "
      "Terraform outputs, while Member D's test plan defines the gates the pipeline enforces."),
("table", "Illustrative group roles, responsibilities and evidence (to be confirmed by the group)",
 ["Group role", "Responsibilities", "Deliverables", "Evidence"],
 [["Member A - Application developer", "Service design, FastAPI code, data models, unit tests, frontend", "user-, booking-, notification-service, frontend", "Commits and pull requests in services/ and frontend/"],
  ["Member B - DevOps and CI/CD coordinator (author; see Section 11)", "Directs and reviews the containers, pipeline and deployment work; approves releases and cost decisions; validates evidence", "Jenkinsfile, scripts/, docker-compose.yml, evidence register", "Approval records in PROJECT_EXECUTION_LOG.md, Jenkins runs"],
  ["Member C - Cloud engineer", "Terraform for VPC, ALB, ECS, ECR, RDS, IAM, Secrets Manager, CloudWatch", "infra/terraform/", "terraform plan/apply output, AWS console screenshots"],
  ["Member D - QA and documentation lead", "Test strategy, integration tests, test report, report editing, demo script", "tests/integration/, test matrix, report", "JUnit reports, test matrix, report drafts"]],
 [4.0, 5.2, 3.8, 3.8]),

# ======================================================= 4 METHODOLOGY
("h1", "4. DevOps Methodology"),
("h2", "4.1 Principles and process"),
("p", "The project follows the three ways of DevOps: optimising flow from commit to production, "
      "amplifying feedback from tests and monitoring, and learning continuously from failures (Kim et al., "
      "2021). Work is organised in two-week Scrum-style sprints with a shared backlog, but the method is "
      "evaluated by its delivery outcomes rather than by ceremony. Bass et al. (2015) define "
      "DevOps as practices that reduce the time between committing a change and that change reaching "
      "normal production while ensuring high quality; this definition is useful because it makes the "
      "pipeline, rather than individual heroics, the unit of improvement."),
("h2", "4.2 Version control, continuous integration and continuous delivery"),
("p", "All code, infrastructure, pipeline definitions and diagrams live in one Git repository on GitHub. "
      "A monorepo was chosen over one repository per service because a four-person team benefits from "
      "atomic cross-service changes and a single review flow; the cost is that the pipeline must detect "
      "which services changed (Section 6.2). Short-lived feature branches are merged into `main` through "
      "pull requests that must pass continuous integration (CI). Shahin et al. (2017) identify "
      "long-running tests and inflexible architectures as major obstacles to CI; the pipeline therefore "
      "runs fast unit tests first and executes service checks in parallel."),
("p", "The project implements continuous delivery rather than continuous deployment: every commit on "
      "`main` produces a releasable, scanned image, but production deployment waits for a manual approval. "
      "Humble and Farley (2010) argue that the decision to release should be a business decision once the "
      "deployment pipeline has proven a build releasable. For an academic team without on-call cover, a "
      "human gate is a proportionate control; removing it is a future step once monitoring has been "
      "proven in operation."),
("h2", "4.3 Infrastructure as Code, containers, testing and monitoring"),
("p", "The AWS environment is defined in Terraform so that it is reviewable, repeatable and recoverable. "
      "Rahman et al. (2019) note that infrastructure-as-code (IaC) scripts contain "
      "defects like any other code, so the Terraform is formatted and validated automatically and kept "
      "under the same review process as application code. Docker containers provide an identical runtime "
      "from laptop to Fargate, and images are built once and promoted unchanged, which Humble and Farley "
      "(2010) treat as a core deployment-pipeline practice. Testing follows a pyramid of many unit tests, "
      "fewer integration tests and a small set of post-deployment smoke tests. Monitoring is built around "
      "the four golden signals of latency, traffic, errors and saturation (Beyer et al., 2016)."),
("h2", "4.4 Tool selection and critical evaluation"),
("p", "Table 7 summarises the tool decisions. The brief names AWS CodeCommit, CodeBuild and Elastic "
      "Beanstalk as candidate services; each was considered and rejected or complemented for a stated "
      "reason. Ebert et al. (2016) observe that DevOps tool chains succeed when tools are integrated around "
      "a defined process, so the selection criterion was fit with the pipeline rather than breadth."),
("table", "Technology selection and evaluated alternatives",
 ["Area", "Selected", "Why selected", "Limitations / risks", "Alternative considered and why not chosen"],
 [["Source control", "Git + GitHub", "Pull-request review, webhooks to Jenkins, brief requires a GitHub link", "External SaaS; branch protection must be configured", "AWS CodeCommit: IAM-native but smaller ecosystem and weaker review tooling"],
  ["CI/CD orchestration", "Jenkins (declarative pipeline)", "Pipeline as code, parallel stages, input approval gate, taught in module", "Self-hosted controller to patch; plugin supply-chain risk", "AWS CodeBuild/CodePipeline: managed but more AWS lock-in; GitHub Actions: simpler but less control"],
  ["Application", "Python 3.12, FastAPI", "Typed request validation (Pydantic), OpenAPI docs, small code base", "Synchronous ORM calls limit per-worker throughput", "Spring Boot: mature but heavier images and slower start"],
  ["Containers", "Docker, Docker Compose", "Same image from laptop to cloud; Compose mirrors ALB routing", "Image vulnerabilities, root by default", "Buildpacks: less explicit control over hardening"],
  ["Compute", "Amazon ECS on AWS Fargate", "No servers to patch, native ALB, circuit breaker and alarm rollback", "Per-task cost higher than EC2; less portable than Kubernetes", "Elastic Beanstalk: simpler but coarse multi-service control; EKS: control-plane cost and complexity"],
  ["Registry", "Amazon ECR", "IAM integration, immutable tags, scan on push, lifecycle rules", "Region-specific", "Docker Hub: rate limits, external credentials"],
  ["Database", "Amazon RDS PostgreSQL 16", "Relational integrity for bookings, managed backups, encryption", "Single-AZ by default; one instance shared by three databases", "DynamoDB: conditional writes possible but weaker relational querying"],
  ["IaC", "Terraform", "Declarative, plan before apply, reusable VPC module", "State file holds secrets; must be encrypted", "CloudFormation: AWS-native but more verbose"],
  ["Quality and security", "pytest, ruff, Bandit, pip-audit, Trivy", "Fast, scriptable, no server required", "Static tools miss logic flaws; CVE data changes daily", "SonarQube: richer dashboards but needs its own server"],
  ["Observability", "CloudWatch Logs, metrics, alarms, SNS", "Native to ECS/ALB, drives deployment rollback", "Limited distributed tracing", "Prometheus/Grafana: more flexible but more to operate"]],
 [2.2, 2.6, 4.0, 3.6, 4.4], 8),
("p", "Jenkins deserves particular scrutiny because it carries the highest operational burden. It offers "
      "pipeline-as-code, parallel stages and an `input` step for approvals (Jenkins, n.d.), but the "
      "controller must be patched and its plugins kept current, and every plugin widens the attack "
      "surface. The design limits this risk with a small plugin set, builds inside disposable containers and, "
      "in AWS, an EC2 instance profile scoped to the project's resources so that no long-lived keys exist. "
      "For this project Jenkins 2.580.3 runs as a container on the workstation, defined entirely by "
      "Jenkins Configuration as Code and reachable only on localhost. Its two lab compromises, no login and "
      "a root controller driving the host's Docker socket, are acceptable only because the instance is "
      "local. If the team lacked capacity to operate Jenkins, AWS CodePipeline would be preferable "
      "despite deeper vendor lock-in."),

# ======================================================= 5 ARCHITECTURE
("h1", "5. System Architecture"),
("h2", "5.1 Overview"),
("p", "Figure 1 shows the deployment architecture in the London region (eu-west-2), chosen for UK "
      "data residency. A virtual private cloud spans two Availability Zones. Only the Application Load "
      "Balancer (ALB) and a NAT gateway sit in public subnets; all containers and the database run in "
      "private subnets without public IP addresses. The ALB applies path-based rules: `/api/users*` and "
      "`/api/auth*` go to the user-service target group, `/api/slots*` and `/api/bookings*` to the "
      "booking-service, `/api/notifications*` to the notification-service and everything else to the "
      "frontend. Each service runs as an ECS service of at least two Fargate tasks."),
("fig", D + "01-system-architecture.png", "Designed system architecture (deployed deviations in Table 9)", 16.5),
("h2", "5.2 Service communication"),
("p", "Figure 2 traces a booking. The user-service issues a signed JSON Web Token (JWT); the other "
      "services verify the signature locally, so authentication does not create a runtime dependency on "
      "the user-service. The booking-service then calls the notification-service over HTTP, resolved "
      "through ECS Service Connect by the same name used in Docker Compose (AWS, n.d.d). This call is "
      "synchronous, which Jamshidi et al. (2018) and Newman (2021) identify as a source of cascading "
      "failure. The implementation therefore applies a two-second timeout and degrades gracefully: if "
      "the notification fails, the booking still succeeds and a WARNING log line feeds a CloudWatch metric "
      "and alarm. The weakness is that a lost notification is not retried; an Amazon SQS queue would add "
      "guaranteed delivery and is proposed in Section 12."),
("fig", D + "03-service-communication.png", "Booking request sequence across services", 15),
("h2", "5.3 Data management and consistency"),
("p", "Each service owns a separate logical database on one RDS instance. This preserves ownership "
      "boundaries in code and credentials while avoiding the cost of three instances; the trade-off is a "
      "shared failure domain and shared capacity, which is acceptable at this scale but would be revisited "
      "if load grew. Because data is split, there are no cross-service transactions. Consistency between a "
      "booking and its notification is eventual, while the critical invariant, that a slot is never booked "
      "twice, is enforced inside a single database by an atomic conditional `UPDATE` (Listing 1). This "
      "avoids the read-then-write race that would otherwise appear when two tasks serve concurrent requests."),
("h2", "5.4 Security, scalability, resilience and maintainability"),
("p", "Security follows defence in depth. Security groups allow traffic only from the Internet to the "
      "ALB, from the ALB to the tasks and from the tasks to PostgreSQL. Passwords are stored as salted "
      "PBKDF2 hashes, inputs are validated by Pydantic schemas, users can access only their own records, "
      "and notification creation requires an internal service key. Secrets are generated by Terraform, "
      "stored in AWS Secrets Manager and injected by ECS at start-up, addressing the embedded-secrets risk "
      "highlighted in NIST SP 800-190 (Souppaya et al., 2017). Two weaknesses are accepted "
      "and recorded: the ALB listens on HTTP only because no domain or certificate is available, and a "
      "shared HS256 signing key means any service holding it could mint tokens."),
("p", "The design scales through target-tracking autoscaling (two to six tasks per service) and resists "
      "failure through two Availability Zones and health checks that test the database, not just the "
      "process; one NAT gateway and a single-AZ database remain cost-driven single points of failure, and "
      "no availability percentage is claimed. Maintainability benefits from independent deployability "
      "(Newman, 2021), but Waseem et al. (2020) show that microservices shift complexity into "
      "testing, monitoring and operations; for a three-service domain a modular monolith would be "
      "simpler to run, and the microservice design is justified mainly by the brief and by the need to "
      "demonstrate independent delivery."),
("h2", "5.5 Risk assessment"),
("p", "Table 8 records the principal delivery and operational risks, their mitigations and the residual "
      "risk that remains after mitigation."),
("table", "Risk assessment (L = likelihood, I = impact; H/M/L)",
 ["Risk", "L", "I", "Mitigation", "Residual"],
 [["Faulty release reaches users", "M", "H", "Test gates, rolling update with health checks, circuit breaker, alarm rollback, smoke tests", "L"],
  ["Service outage or task crash", "M", "M", "Two tasks in two AZs, ECS replaces unhealthy tasks, unhealthy-host alarm", "L"],
  ["Database failure", "L", "H", "Automated backups (7 days), deletion protection, optional Multi-AZ", "M (single-AZ default)"],
  ["Incorrect environment configuration", "M", "M", "Terraform plan review, validated configuration, same image in every environment", "L"],
  ["Credential leakage", "L", "H", "Secrets Manager, no static AWS keys, secrets excluded from Git and images", "L"],
  ["Vulnerable image or dependency", "H", "M", "pip-audit, Trivy gate, ECR scan on push, rebuild on base-image updates", "M (new CVEs appear daily)"],
  ["Unauthorised data access", "M", "H", "JWT checks, ownership checks, private subnets, security groups", "M (HTTP only, shared JWT key)"],
  ["Failed integration between services", "M", "M", "Full-stack integration tests before every push to ECR", "L"],
  ["Breaking database migration", "M", "H", "Backward-compatible (expand/contract) changes; migrations not auto-reverted", "M"],
  ["Undetected degradation", "M", "M", "Structured logs, metric filters, latency/5xx alarms, dashboard", "L"],
  ["Notification dependency failure", "M", "L", "Timeout, graceful degradation, failure metric and alarm", "L (no retry yet)"]],
 [4.0, 0.7, 0.7, 8.4, 3.0]),

("h2", "5.6 Deployed environment and its constraints"),
("p", "The design was deployed on 1 December 2026 to an AWS Academy Learner Lab account, whose restrictions "
      "forced four documented deviations (Table 9). Each is controlled by a Terraform variable, so the same "
      "code still provisions the full design in an unrestricted account; the deviations weaken resilience "
      "and least privilege, not the delivery mechanism being evaluated."),
("table", "Designed versus deployed configuration",
 ["Aspect", "Design", "Deployed (Learner Lab)", "Reason and consequence"],
 [["Region", "eu-west-2 (London)", "us-east-1", "Lab regions are restricted; UK data residency not demonstrated"],
  ["IAM roles", "Least-privilege execution, task and deployer roles", "Provided LabRole for all tasks", "Lab cannot create roles; broader permissions than designed"],
  ["Service-to-service call", "ECS Service Connect (Cloud Map)", "Through the ALB path rule with the internal key", "Cloud Map denied (first apply failed); extra hop via NAT"],
  ["Capacity", "2 tasks per service, autoscaling 2-6", "1 task per service, no autoscaling", "Lab cost and service-linked-role limits; no AZ redundancy for tasks"],
  ["Database", "db.t4g.micro, optional Multi-AZ", "db.t3.micro, Single-AZ", "Lab instance-class limits"]],
 [2.6, 4.0, 4.0, 6.2]),

# ======================================================= 6 PIPELINE
("h1", "6. DevOps Pipeline"),
("h2", "6.1 Stages and triggers"),
("p", "Figure 3 and Table 10 describe the Jenkins pipeline. In production a GitHub webhook triggers it; "
      "the local Jenkins instead scans the repository every minute, which started builds #4 and #5 without "
      "manual action. Every branch runs the CI stages; only `main` continues to ECR, approval, deployment "
      "and smoke tests, and only when the global `DEPLOY_ENABLED` flag is set, so the AWS stages are "
      "skipped until an account is authorised. Any failed gate stops the run and leaves the running "
      "version untouched."),
("fig", D + "02-cicd-pipeline.png", "Jenkins CI/CD pipeline from commit to monitoring", 16.5),
("table", "Pipeline stages, tools and failure behaviour",
 ["#", "Stage", "Tool / action", "Runs on", "On failure"],
 [["1", "Checkout and version", "Git; short SHA becomes image tag and APP_VERSION", "All branches", "Stop"],
  ["2", "Detect changed services", "scripts/changed_services.sh (git diff against last successful build)", "All branches", "Stop"],
  ["3", "Lint, SAST and unit tests", "ruff, Bandit, pip-audit, pytest with 80% coverage gate, in parallel per service; deploy-script tests against a stub AWS CLI", "All branches", "Stop; JUnit report published"],
  ["4", "Build images", "docker compose build with build argument APP_VERSION", "All branches", "Stop"],
  ["5", "Image vulnerability scan", "Trivy, fail on fixable HIGH/CRITICAL", "All branches", "Stop"],
  ["6", "Integration tests", "Full Compose stack + pytest through the gateway", "All branches", "Stop; logs archived"],
  ["7", "Push to Amazon ECR", "Immutable Git-SHA tags, changed services only", "main + DEPLOY_ENABLED", "Stop"],
  ["8", "Approval", "Jenkins input step, 30-minute timeout", "main + DEPLOY_ENABLED", "Abort, nothing deployed"],
  ["9", "Rolling deployment", "scripts/deploy_service.sh, one service at a time", "main + DEPLOY_ENABLED", "ECS auto-rollback; build fails"],
  ["10", "Smoke tests", "pytest -m smoke against the ALB", "main + DEPLOY_ENABLED", "Pipeline rollback of deployed services"]],
 [0.7, 3.4, 6.6, 2.2, 3.9]),
("h2", "6.2 Handling multiple microservices"),
("p", "The change-detection script compares the commit with the last successful build and selects only "
      "services whose directories changed; shared inputs such as the Jenkinsfile select every service. "
      "Unit tests, scanning, pushing and deployment are then limited to the selection, so a change to the "
      "notification-service never redeploys the user-service. Each service is tested in its own disposable "
      "container to keep dependencies isolated, and each build uses a unique Compose project name so that "
      "concurrent builds cannot collide. A feature branch's first build compares against its merge-base "
      "with `main`; in build #5 a notification-only commit selected only that service (Figure 10). "
      "The integration stage deliberately assembles the whole stack, "
      "because the most likely regression in an independently deployed service is an incompatible "
      "interface with the services that did not change. Deployments run back-end first and one service at "
      "a time, so a failure halts the release before further services are touched."),
("h2", "6.3 Image management and secrets"),
("p", "Images are built once, tagged with the Git SHA and pushed to ECR repositories with immutable tags, "
      "so a tag always identifies one artefact and a rollback target cannot be silently overwritten. "
      "Lifecycle rules retain twenty images per service. Jenkins never handles application secrets: they "
      "are injected into containers by ECS from Secrets Manager, and the pipeline's own AWS permissions "
      "come from an instance role limited to ECR pushes, task-definition registration, service updates and "
      "passing the two ECS roles."),
("h2", "6.4 Low-downtime deployment strategy"),
("p", "Table 11 compares the three common strategies. Rolling updates were selected and configured with "
      "a minimum healthy percent of 100 and a maximum percent of 200, so ECS starts replacement tasks before "
      "stopping any existing ones (AWS, n.d.a). New tasks receive traffic only after two consecutive "
      "health-check passes, and old tasks are drained for 30 seconds to finish in-flight requests "
      "(Figure 4). ECS now also supports native blue/green deployments, but rolling updates were preferred "
      "because CloudWatch-alarm-based failure detection, used here for rollback, is documented only for "
      "the rolling deployment controller (AWS, n.d.c), and because blue/green doubles capacity for longer. "
      "Measured on AWS, a probe sending requests every half-second recorded 2,776 successes and no "
      "failures while build #17 replaced all four services, although during build #15 one request in "
      "514 timed out, so the update is near, not provably, zero-downtime."),
("table", "Comparison of deployment strategies",
 ["Strategy", "How it works", "Strengths", "Weaknesses", "Decision"],
 [["Rolling update", "Replace tasks gradually behind the load balancer", "No extra environment, simple, native circuit breaker and alarm rollback", "Old and new versions serve traffic together; rollback is another rollout", "Selected"],
  ["Blue/green", "Run a full new environment, then switch traffic", "Instant switch-back while blue is retained, clean testing of green", "Double capacity during release, more configuration", "Future option for risky releases"],
  ["Canary", "Shift a small share of traffic first, then increase", "Limits blast radius, real-user validation", "Needs mature metrics and traffic splitting to be meaningful", "Not justified at current traffic"]],
 [2.4, 3.6, 3.9, 3.9, 3.0]),
("fig", D + "04-deployment-workflow.png", "Rolling deployment workflow for one service", 15),
("p", "Rolling deployment has a consequence that is easy to overlook: for several minutes two versions run "
      "at once against the same database. Bass et al. (2015) therefore stress backward "
      "compatibility during upgrades. Schema changes must follow an expand-and-contract sequence, adding "
      "columns in one release and removing old ones only after no running version uses them. The prototype "
      "creates tables at start-up, which is adequate for a fixed schema but is a recorded limitation; "
      "versioned migrations run as a separate pipeline step are proposed in Section 12."),
("h2", "6.5 Monitoring and logging"),
("p", "Every service writes one JSON log line per request, including a correlation identifier "
      "propagated between services, and the `awslogs` driver ships the output to CloudWatch Logs with "
      "30-day retention. Container Insights provides per-task CPU and memory metrics. Alarms cover target "
      "5xx errors, unhealthy hosts, 95th-percentile latency and failed notifications, and notify the team "
      "through SNS. These map to the golden signals (Beyer et al., 2016), although distributed tracing is "
      "absent, which limits diagnosis of latency that crosses services. In a live test, stopping the "
      "notification-service left bookings succeeding while six warnings reached CloudWatch Logs and the "
      "failure alarm fired within a minute (Figure 15). The first attempt was invalid: tasks that ECS "
      "reported as stopped were still draining and answering, a reminder that orchestration state and "
      "user-visible state differ."),
("h2", "6.6 Rollback"),
("p", "Rollback operates at three layers (Figure 5). First, the ECS deployment circuit breaker fails a "
      "deployment whose tasks cannot start or pass health checks and returns the service to the last "
      "completed deployment (AWS, n.d.b). Second, a per-service 5xx alarm attached to the deployment fails "
      "and rolls back releases that start successfully but return errors (AWS, n.d.c). Third, Jenkins "
      "records the previous task definition before each deployment and restores it if smoke tests fail, "
      "while a parameterised job supports manual rollback for defects found later. Rollback restores code, "
      "not data: a destructive migration or corrupted records cannot be undone by reverting a task "
      "definition, which is why backward-compatible migrations and database backups remain essential."),
("p", "The layers were tested on AWS by deploying releases with a fault-injection switch enabled "
      "(Figure 16). A release whose health checks failed was rolled back automatically by the circuit "
      "breaker after three failed tasks, while users received 236 successful responses and no errors. A "
      "release that passed health checks but returned HTTP 500 was not rolled back: ECS completed it after "
      "a bake period of about two and a half minutes, whereas the alarm reached its threshold roughly "
      "three minutes after errors began, even when shortened to a one-minute evaluation. Load-balancer "
      "metrics arrive too late for the rolling bake window at this traffic level, so alarm-based rollback "
      "is not a dependable safety net here. Manual rollback restored service in 159 and 158 seconds. "
      "Faults that health checks cannot see therefore need smoke tests on user-facing paths and blue/green "
      "or canary releases with a configurable bake time."),
("fig", D + "05-rollback-process.png", "Layered rollback decision process", 14),

# ===================================================== 7 IMPLEMENTATION
("h1", "7. Implementation"),
("h2", "7.1 Repository and services"),
("p", "The repository (Appendix A) separates services, frontend, infrastructure, pipeline scripts, tests "
      "and documentation. Each service is a self-contained FastAPI application with its own requirements, "
      "Dockerfile and tests, which keeps it independently buildable at the cost of a small amount of "
      "duplicated logging code. Configuration follows twelve-factor practice: the same image reads its "
      "database address, keys and version from environment variables in every environment. Listing 1 "
      "shows the atomic slot reservation discussed in Section 5.3."),
("code", '''def _claim_slot(db: Session, slot_id: int) -> None:
    """Atomically mark a slot as booked (single conditional UPDATE)."""
    result = db.execute(update(models.Slot)
                        .where(models.Slot.id == slot_id, models.Slot.is_booked.is_(False))
                        .values(is_booked=True))
    if result.rowcount != 1:          # someone else got there first, or no such slot
        db.rollback()
        if db.get(models.Slot, slot_id) is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Slot not found")
        raise HTTPException(status.HTTP_409_CONFLICT, "Slot already booked")''',
 "Listing 1: Double-booking prevention in booking-service (services/booking-service/app/main.py)"),
("h2", "7.2 Containers and local environment"),
("p", "Dockerfiles use multi-stage builds, so compilers and caches never reach the runtime image, apply "
      "operating-system security updates, run as an unprivileged user and declare a health check that "
      "calls the same endpoint as the load balancer. These choices follow the image-hardening "
      "recommendations of NIST SP 800-190 (Souppaya et al., 2017). Docker Compose starts "
      "PostgreSQL, the four application containers and an NGINX gateway that reproduces the ALB path "
      "rules, so that the integration tests exercise the same URLs locally and in AWS (Appendix C)."),
("h2", "7.3 Pipeline and infrastructure code"),
("p", "The Jenkinsfile (Appendix D) uses a declarative structure with scripted parallel branches "
      "generated from the list of changed services (Listing 2). The Terraform configuration (Appendix E) "
      "defines the VPC, security groups, ALB, ECR, RDS, Secrets Manager, IAM roles, ECS services, "
      "autoscaling and CloudWatch resources from one map of services, so adding a service requires one "
      "entry rather than copied blocks. Listing 3 shows the deployment controls. The `ignore_changes` rule "
      "resolves a real ownership conflict: Jenkins registers new task-definition revisions, and without it "
      "the next Terraform apply would silently revert production to the original image."),
("code", '''def branches = changed.collectEntries { svc -> [(svc): {
    docker.image('python:3.12-slim').inside('-u root') {
        dir("services/${svc}") {
            sh \'\'\'pip install -q -r requirements-dev.txt pip-audit
                   ruff check --config ../../ruff.toml . && bandit -q -r app -ll
                   pip-audit -r requirements.txt
                   python -m pytest --junitxml=reports/junit.xml --cov=app --cov-fail-under=80\'\'\'
        }
    }
}] }
branches['deploy-scripts'] = { /* stub-AWS tests of deploy/rollback scripts */ }
parallel branches''', "Listing 2: Parallel per-service quality gates (Jenkinsfile, abridged)"),
("code", '''deployment_minimum_healthy_percent = 100   # never drop below current capacity
deployment_maximum_percent         = 200   # start new tasks before stopping old ones
deployment_circuit_breaker { enable = true, rollback = true }
alarms {                                   # roll back on application errors (5xx)
  alarm_names = [aws_cloudwatch_metric_alarm.target_5xx[each.key].alarm_name]
  enable      = true
  rollback    = true
}
lifecycle { ignore_changes = [task_definition, desired_count] }''',
 "Listing 3: Zero-downtime and rollback settings of each ECS service (infra/terraform/ecs.tf, abridged)"),
("h2", "7.4 Defects found by the gates"),
("p", "Table 12 lists every defect that an automated gate or a real deployment exposed. Several could not "
      "have been found on a workstation: the start-up race needed an empty database, the stale security "
      "layer needed time to pass, and the bake-period and clean-up-ordering faults appeared only on the "
      "first live deployment. Each supports the argument of Forsgren et al. (2018) that automation moves "
      "discovery earlier, and also shows that a pipeline is itself software that needs testing."),
("table", "Defects exposed by gates and deployments, with fixes",
 ["#", "Found by", "Defect", "Fix"],
 [["1", "pip-audit (local)", "Published advisories in pinned Starlette and PyJWT", "Upgraded pins"],
  ["2", "Trivy (local)", "Fixable HIGH/CRITICAL OS packages in old NGINX base", "Newer base, apk/apt upgrade"],
  ["3", "Integration tests (local)", "Gateway cached addresses of recreated containers (HTTP 404)", "Docker DNS re-resolution"],
  ["4", "Jenkins #1", "Lint import order differed by working directory", "Explicit first-party packages"],
  ["5", "Jenkins #2", "Two workers created tables at once on an empty database", "PostgreSQL advisory lock"],
  ["6", "gitleaks (history)", "Test tokens printed in a captured failure log", "Redacted; reviewed findings recorded"],
  ["7", "Terraform apply #1", "Learner Lab denies Cloud Map, so Service Connect fails", "Configurable ALB fallback"],
  ["8", "Jenkins #14 (Trivy)", "Seven new HIGH libxml2 CVEs: cached upgrade layer was a week old", "Daily cache-buster and --pull"],
  ["9", "Jenkins #15 (AWS)", "Alarm bake period (IN_PROGRESS) misread as a rollback", "Wait for COMPLETED/FAILED (test S06)"],
  ["10", "Jenkins #15 (AWS)", "Workspace deleted before the failure handler, so rollback scripts were missing", "cleanWs() moved to post/cleanup"],
  ["11", "Jenkins #16", "Corrupted package downloads (network)", "Environmental; re-run as #17"]],
 [0.7, 3.0, 7.4, 5.7], 8),

# ======================================================== 8 TESTING
("h1", "8. Testing and Test Report"),
("p", "Table 13 summarises the test report; the full matrix is in `docs/TEST_REPORT.md`. Every result "
      "comes from an actual execution. Thirty-five unit tests passed with statement coverage of 88% "
      "(user-service), 88% (booking-service) and 85% (notification-service), all above the 80% gate; six tests verified the "
      "deployment scripts against a stub; and seven integration tests passed both locally and against "
      "the AWS deployment, where the database is RDS PostgreSQL. A browser walkthrough exercised every "
      "CRUD and status operation locally and on AWS. On AWS, deployment, circuit-breaker rollback, manual "
      "rollback and the notification-failure alarm passed; alarm-based rollback failed twice."),
("p", "Coverage figures overstate assurance in some respects. Unit tests use SQLite, whose locking "
      "differs from PostgreSQL, so the concurrency guarantee in Listing 1 is only argued, not proven "
      "under parallel load; the integration tests mitigate but do not close this gap. There are no "
      "automated frontend, performance or penetration tests, and the rollback tests can only be executed "
      "against the cloud environment. When a test fails, the pipeline stops, publishes the JUnit report "
      "and archives container logs; a deliberately broken branch confirmed that nothing is then built "
      "(Figure 9)."),
("table", "Test matrix and results (summary of docs/TEST_REPORT.md)",
 ["Test ID", "Category", "Test action", "Expected result", "Actual result / evidence", "Status"],
 [["U01-U09", "Unit / API, authentication", "user-service: registration, validation, login, token checks, profile CRUD and ownership", "Correct 2xx/4xx; hash never returned", "9/9 passed (local, Jenkins #3-#4)", "Passed"],
  ["B01-B18", "Unit / API, CRUD, status", "booking-service: slot CRUD, roles, double-booking, reschedule, cancel, completed/no-show rules, fault-injection switch", "Business rules enforced", "18/18 passed (local, Jenkins #17)", "Passed"],
  ["B10", "Service failure", "Book while notification-service is unreachable", "201; WARNING logged", "Passed", "Passed"],
  ["N01-N08", "Unit / API, authorisation", "notification-service: internal key, ownership, read/delete, unread filter", "401/404/422 as designed", "8/8 passed (local, Jenkins #5)", "Passed"],
  ["S01-S06", "Pipeline scripts", "Deploy/rollback/change-detection scripts with a stub AWS CLI, incl. bake period", "Correct decisions and exit codes", "6/6 passed (logic only)", "Passed"],
  ["SEC01-SEC04", "Security", "ruff + Bandit; pip-audit; Trivy HIGH/CRITICAL; gitleaks", "No findings", "pip-audit and Trivy failed first, then 0 after fixes; gitleaks clean", "Passed"],
  ["I01-I04", "Integration", "Health, cross-service booking journey, external notification POST, version check", "As designed", "7/7 passed locally, in Jenkins and against AWS", "Passed"],
  ["UI01", "End-to-end (browser)", "Publish slots, book, reschedule, cancel, mark completed (local and AWS)", "UI and database agree", "Passed; Figures 12-13", "Passed"],
  ["D01-D02", "Containers", "Compose up; three starts on an empty database", "All healthy", "Passed after advisory-lock fix", "Passed"],
  ["P01-P04", "Pipeline", "Green build; automatic trigger; selective build; failing test blocks build", "As designed", "Builds #3, #4/#5, #5, demo branch (Figures 6-10)", "Passed"],
  ["DEP01", "Deployment (AWS)", "Jenkins #17: ECR push, approval, rolling update of 4 services", "Capacity kept, no failed requests", "SUCCESS; probe 2,776 OK / 0 failed (#15: 513 / 1)", "Passed"],
  ["DEP02", "Smoke tests (AWS)", "pytest -m smoke against the ALB after deployment", "All pass", "4/4 passed", "Passed"],
  ["RB01", "Rollback: circuit breaker", "Release with failing health checks", "ECS rolls back by itself", "Rolled back after 3 failed tasks; 236 OK / 0 failed", "Passed"],
  ["RB02", "Rollback: CloudWatch alarm", "Release returning HTTP 500 with healthy health checks (2 attempts)", "Alarm triggers rollback", "Not rolled back; alarm fired after the bake period (104 and 76 errors)", "Failed"],
  ["RB03", "Rollback: manual", "rollback_service.sh to the previous revision", "Previous version serving", "Restored in 159 s and 158 s", "Passed"],
  ["MON01", "Monitoring", "Stop notification-service, create bookings", "Bookings succeed; alarm fires", "6 bookings 201; 6 warnings logged; ALARM within a minute", "Passed (2nd attempt)"]],
 [1.8, 2.3, 4.4, 2.8, 3.6, 1.9], 7.5),

# ============================================== 9 DEPLOYMENT EVIDENCE
("h1", "9. Deployment Evidence"),
("p", "Figures 6 to 17 are unedited evidence: captures of Jenkins and of the application on AWS taken "
      "by a script that drives Google Chrome, and graphs rendered by CloudWatch itself through its API. "
      "Console screenshots were replaced by API records of ECS, ALB, ECR and alarm state, with the "
      "account identifier redacted, because the Learner Lab environment was destroyed after testing. "
      "Table 14 maps the evidence to requirements; `docs/evidence/EVIDENCE_REGISTER.md` lists every file."),
("ph", "**GitHub repository (private; access granted to the marker on request):** https://github.com/sp-santosh/campus-appointments"),
("evidence", None),

# ===================================================== 10 GANTT
("h1", "10. Gantt Chart"),
("p", "Figure 18 is an illustrative fifteen-week schedule aligned with the Week 7 group proposal and the "
      "Week 15 submission on 11 December 2026; it is a plan, not a record of historical activity, and "
      "should be updated with the group's actual dates. Dependencies follow the delivery chain: "
      "architecture design precedes implementation, the pipeline depends on containerised services, AWS "
      "deployment depends on a working pipeline, and rollback testing depends on a deployed environment. "
      "Report writing overlaps development deliberately so that evidence is captured as it is produced."),
("fig", D + "06-gantt.png", "Illustrative project Gantt chart (Weeks 1-15)", 16.5),
]
