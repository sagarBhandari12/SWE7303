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
      "to restore service, is associated with better organisational outcomes, and that speed and stability "
      "are not a trade-off. Leite et al. (2019) caution, however, that DevOps is frequently reduced to "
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
("p", "To keep claims honest, the report distinguishes three levels of evidence. **Implemented and "
      "tested locally** means that the code exists in the repository and was executed on a development "
      "workstation, with logs stored in `docs/evidence/`. **Implemented, awaiting cloud evidence** means "
      "the configuration exists and has been statically validated, but has not yet been run against an "
      "AWS account or a Jenkins server. **Proposed** means design only. Section 2 describes the application, "
      "Section 3 the team organisation, Sections 4 to 7 the methodology, architecture, pipeline and "
      "implementation, Sections 8 to 10 testing, evidence and scheduling, and Sections 11 and 12 the "
      "reflection and conclusions."),

# ======================================================= 2 PROJECT OVERVIEW
("h1", "2. Project Overview"),
("h2", "2.1 Application, stakeholders and users"),
("p", "The platform lets members of staff publish appointment slots and lets students register, browse "
      "free slots, book, reschedule and cancel appointments, and read notifications about each change. "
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
 [["FR1", "A user can register as student or staff and sign in, receiving a time-limited token", "user-service", "Implemented, tested locally"],
  ["FR2", "A user can read, update and delete only their own profile", "user-service", "Implemented, tested locally"],
  ["FR3", "Staff can create, list and delete appointment slots", "booking-service", "Implemented, tested locally"],
  ["FR4", "Students can book a free slot; a slot can never be booked twice", "booking-service", "Implemented, tested locally"],
  ["FR5", "Students can reschedule or cancel their own booking; cancelled slots become free", "booking-service", "Implemented, tested locally"],
  ["FR6", "Every booking change creates a notification visible to the student", "notification-service", "Implemented, tested locally"],
  ["FR7", "Users can mark notifications as read and delete them", "notification-service", "Implemented, tested locally"]],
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
  ["booking-service (FastAPI)", "Slots and bookings, double-booking prevention", "POST/GET/DELETE /api/slots; POST (C), GET (R), PUT (U), DELETE (cancel) /api/bookings[/{id}]", "bookings_db: slots, bookings"],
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
  ["Member B - DevOps / CI-CD engineer (author's assumed role)", "Dockerfiles, Compose, Jenkinsfile, change detection, deploy and rollback scripts", "Jenkinsfile, scripts/, docker-compose.yml", "Jenkins stage view, build logs, commits"],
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
      "surface. The design limits this risk by using a small plugin set, running builds inside disposable "
      "containers and giving Jenkins AWS access only through an EC2 instance profile scoped to the "
      "project's repositories and services, so no long-lived access keys exist. If the team lacked capacity "
      "to operate Jenkins, AWS CodePipeline would be the better choice despite deeper vendor lock-in."),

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
("fig", D + "01-system-architecture.png", "System architecture of the Campus Appointment Scheduling Platform on AWS", 16.5),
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
("p", "Scalability is provided by target-tracking autoscaling between two and six tasks per service at "
      "60% average CPU. Resilience comes from spreading tasks across two Availability Zones, ALB health "
      "checks that remove failing tasks and health checks that test the database, not just the process. "
      "Two cost-driven single points of failure remain: one NAT gateway and a single-AZ database by "
      "default, with Multi-AZ available through a Terraform variable. No availability percentage is "
      "claimed because none has been measured. Maintainability benefits from independent deployability "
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

# ======================================================= 6 PIPELINE
("h1", "6. DevOps Pipeline"),
("h2", "6.1 Stages and triggers"),
("p", "Figure 3 and Table 9 describe the Jenkins pipeline. A GitHub webhook triggers it on every push and "
      "pull request. Branches other than `main` stop after the integration tests, giving reviewers fast "
      "feedback; `main` continues to ECR, approval, deployment and smoke tests. Any failed gate stops the "
      "run, marks the build failed and leaves the running production version untouched."),
("fig", D + "02-cicd-pipeline.png", "Jenkins CI/CD pipeline from commit to monitoring", 16.5),
("table", "Pipeline stages, tools and failure behaviour",
 ["#", "Stage", "Tool / action", "Runs on", "On failure"],
 [["1", "Checkout and version", "Git; short SHA becomes image tag and APP_VERSION", "All branches", "Stop"],
  ["2", "Detect changed services", "scripts/changed_services.sh (git diff against last successful build)", "All branches", "Stop"],
  ["3", "Lint, SAST and unit tests", "ruff, Bandit, pip-audit, pytest with 80% coverage gate, in parallel per service", "All branches", "Stop; JUnit report published"],
  ["4", "Build images", "docker compose build with build argument APP_VERSION", "All branches", "Stop"],
  ["5", "Image vulnerability scan", "Trivy, fail on fixable HIGH/CRITICAL", "All branches", "Stop"],
  ["6", "Integration tests", "Full Compose stack + pytest through the gateway", "All branches", "Stop; logs archived"],
  ["7", "Push to Amazon ECR", "Immutable Git-SHA tags, changed services only", "main", "Stop"],
  ["8", "Approval", "Jenkins input step, 30-minute timeout", "main", "Abort, nothing deployed"],
  ["9", "Rolling deployment", "scripts/deploy_service.sh, one service at a time", "main", "ECS auto-rollback; build fails"],
  ["10", "Smoke tests", "pytest -m smoke against the ALB", "main", "Pipeline rollback of deployed services"]],
 [0.7, 3.4, 6.6, 2.2, 3.9]),
("h2", "6.2 Handling multiple microservices"),
("p", "The change-detection script compares the commit with the last successful build and selects only "
      "services whose directories changed; shared inputs such as the Jenkinsfile select every service. "
      "Unit tests, scanning, pushing and deployment are then limited to the selection, so a change to the "
      "notification-service never redeploys the user-service. Each service is tested in its own disposable "
      "container to keep dependencies isolated, and each build uses a unique Compose project name so that "
      "concurrent builds cannot collide. The integration stage deliberately assembles the whole stack, "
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
("p", "Table 10 compares the three common strategies. Rolling updates were selected and configured with "
      "a minimum healthy percent of 100 and a maximum percent of 200, so ECS starts replacement tasks before "
      "stopping any existing ones (AWS, n.d.a). New tasks receive traffic only after two consecutive "
      "health-check passes, and old tasks are drained for 30 seconds to finish in-flight requests "
      "(Figure 4). ECS now also supports native blue/green deployments, but rolling updates were preferred "
      "because CloudWatch-alarm-based failure detection, used here for rollback, is documented only for "
      "the rolling deployment controller (AWS, n.d.c), and because blue/green doubles capacity for longer."),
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
      "absent, which limits diagnosis of latency that crosses services."),
("h2", "6.6 Rollback"),
("p", "Rollback operates at three layers (Figure 5). First, the ECS deployment circuit breaker fails a "
      "deployment whose tasks cannot start or pass health checks and returns the service to the last "
      "completed deployment (AWS, n.d.b). Second, a per-service 5xx alarm attached to the deployment fails "
      "and rolls back releases that start successfully but return errors (AWS, n.d.c). Third, Jenkins "
      "records the previous task definition before each deployment and restores it if smoke tests fail, "
      "while a parameterised job supports manual rollback for defects found later. Rollback restores code, "
      "not data: a destructive migration or corrupted records cannot be undone by reverting a task "
      "definition, which is why backward-compatible migrations and database backups remain essential."),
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
("code", '''parallel changed.collectEntries { svc -> [(svc): {
    docker.image('python:3.12-slim').inside('-u root') {
        dir("services/${svc}") {
            sh \'\'\'pip install -q -r requirements-dev.txt pip-audit
                   ruff check --config ../../ruff.toml . && bandit -q -r app -ll
                   pip-audit -r requirements.txt
                   python -m pytest --junitxml=reports/junit.xml --cov=app --cov-fail-under=80\'\'\'
        }
    }
}] }''', "Listing 2: Parallel per-service quality gates (Jenkinsfile, abridged)"),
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
("h2", "7.4 Problems found by the gates during implementation"),
("p", "Three defects were caught during local execution, and each is recorded in `docs/evidence/`. "
      "pip-audit failed the initial dependency pins because of published advisories affecting Starlette and "
      "PyJWT, which were upgraded and re-tested. Trivy then failed the images on fixable HIGH and CRITICAL "
      "operating-system vulnerabilities, mainly in an older NGINX base image, which was replaced and "
      "patched until the scan returned zero findings. Finally, integration tests returned HTTP 404 after "
      "the back-end containers were recreated, because NGINX had cached their old addresses; the gateway "
      "now re-resolves names through Docker's DNS. These failures illustrate the argument of Forsgren et "
      "al. (2018) that automated gates move the discovery of problems earlier, when they are cheap to fix."),

# ======================================================== 8 TESTING
("h1", "8. Testing and Test Report"),
("p", "Table 11 is the test report. Status values distinguish **Passed (local)**, executed on the "
      "development workstation on 26 November 2026 with output stored in `docs/evidence/`, from "
      "**Awaiting execution**, which requires the Jenkins server or the AWS account. No result in the "
      "second category has been claimed. Locally, 29 unit tests passed with statement coverage of 96% "
      "(user-service), 93% (booking-service) and 95% (notification-service), and all seven integration "
      "tests passed against the PostgreSQL-backed Compose stack."),
("p", "Coverage figures overstate assurance in some respects. Unit tests use SQLite, whose locking "
      "differs from PostgreSQL, so the concurrency guarantee in Listing 1 is only argued, not proven "
      "under parallel load; the integration tests mitigate but do not close this gap. There are no "
      "automated frontend, performance or penetration tests, and the rollback tests can only be executed "
      "against the cloud environment. When any automated test fails, the pipeline stops, publishes the "
      "JUnit report and archives the container logs, so the failing commit never reaches ECR."),
("table", "Test matrix and results",
 ["Test ID", "Category", "Test action", "Expected result", "Actual result / evidence", "Status"],
 [["U01-U09", "Unit / API, auth", "user-service: health, registration, duplicate e-mail, validation, wrong password, missing and tampered token, access to another profile, update and delete", "Correct 2xx/4xx codes; password hash never returned", "9 of 9 passed; unit-tests-and-static-analysis-local.txt", "Passed (local)"],
  ["B01-B13", "Unit / API, CRUD", "booking-service: slot CRUD, role checks, invalid times, booking, double-booking, reschedule, cancel, ownership, unknown slot, staff view", "Business rules enforced; 409 on double-booking", "13 of 13 passed; same file", "Passed (local)"],
  ["B10", "Service failure", "Book while notification-service is unreachable", "Booking 201; WARNING logged", "Passed; same file", "Passed (local)"],
  ["N01-N07", "Unit / API, auth", "notification-service: internal key required, own notifications only, read/delete, validation, token checks", "401/404/422 where appropriate", "7 of 7 passed; same file", "Passed (local)"],
  ["S01", "Static analysis", "ruff and Bandit (medium+ severity) on all services", "No findings", "No findings; same file", "Passed (local)"],
  ["S02", "Dependency audit", "pip-audit on each requirements file", "No known vulnerabilities", "Initially failed (pip-audit-initial-failure.txt); passed after upgrade", "Passed (local)"],
  ["S03", "Image scan", "Trivy HIGH/CRITICAL, ignore unfixed, on four images", "Zero findings", "Initially failed (trivy-scan-initial-failure.txt); 0 after fix (trivy-scan-local.txt)", "Passed (local)"],
  ["D01", "Docker build", "docker compose up --build --wait", "All containers healthy", "All healthy (integration run)", "Passed (local)"],
  ["I01", "Health checks", "GET each service health endpoint through gateway", "HTTP 200", "4 of 4 passed; integration-tests-local.txt", "Passed (local)"],
  ["I02", "Integration, service communication", "Register, create slot, book, read notification, competing booking, cancel, re-book", "201, notification present, 409, then 201", "Passed; same file", "Passed (local)"],
  ["I03-I04", "Security / versioning", "Unauthenticated notification POST; health version equals build version", "401; versions match", "Passed; same file", "Passed (local)"],
  ["IaC01", "Infrastructure validation", "terraform validate and fmt -check", "Valid configuration", "Valid; terraform-validate-local.txt", "Passed (local)"],
  ["P01", "Pipeline", "Push valid commit to feature branch", "Stages 1-6 green, JUnit visible", "[Jenkins screenshot, Figure 8]", "Awaiting execution"],
  ["P02", "Pipeline, selectivity", "Change only notification-service", "Only that service tested, pushed, deployed", "[Jenkins log]", "Awaiting execution"],
  ["P03", "Pipeline, failing gate", "Commit a failing unit test", "Build stops at stage 3; nothing pushed", "[Jenkins screenshot]", "Awaiting execution"],
  ["DEP01", "Deployment", "Approve deployment on main", "Rolling update, no failed requests during rollout", "[ECS events, ALB metrics]", "Awaiting execution"],
  ["DEP02", "Smoke test", "pytest -m smoke against ALB", "All pass", "[Jenkins log]", "Awaiting execution"],
  ["RB01", "Rollback, circuit breaker", "Deploy an image whose health check fails", "Deployment FAILED, previous version restored automatically", "[ECS events, Figure 19]", "Awaiting execution"],
  ["RB02", "Rollback, alarm", "Deploy a version returning 5xx under test traffic", "Alarm fires, ECS rolls back", "[CloudWatch alarm history]", "Awaiting execution"],
  ["RB03", "Rollback, manual", "Run the rollback job for one service", "Previous revision serving", "[Jenkins log, /health version]", "Awaiting execution"],
  ["MON01", "Monitoring", "Stop notification-service, create bookings", "NotificationFailures alarm and SNS e-mail", "[CloudWatch screenshot]", "Awaiting execution"]],
 [1.6, 2.2, 4.4, 3.0, 3.6, 2.0], 7.5),

# ============================================== 9 DEPLOYMENT EVIDENCE
("h1", "9. Deployment Evidence"),
("p", "The repository is published at the address below. Table 12 lists the screenshots required to "
      "evidence the working solution; Figures 6 to 19 are placeholders that must be replaced with "
      "authentic captures before submission. No screenshot or cloud log has been fabricated. Appendix H "
      "gives step-by-step capture instructions."),
("ph", "**GitHub repository:** [INSERT GITHUB REPOSITORY URL - e.g. https://github.com/<organisation>/campus-appointments]"),
("evidence", None),

# ===================================================== 10 GANTT
("h1", "10. Gantt Chart"),
("p", "Figure 20 is an illustrative fifteen-week schedule aligned with the Week 7 group proposal and the "
      "Week 15 submission on 11 December 2026; it is a plan, not a record of historical activity, and "
      "should be updated with the group's actual dates. Dependencies follow the delivery chain: "
      "architecture design precedes implementation, the pipeline depends on containerised services, AWS "
      "deployment depends on a working pipeline, and rollback testing depends on a deployed environment. "
      "Report writing overlaps development deliberately so that evidence is captured as it is produced."),
("fig", D + "06-gantt.png", "Illustrative project Gantt chart (Weeks 1-15)", 16.5),
]
