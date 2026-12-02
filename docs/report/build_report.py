"""Builds docs/report/SWE7303_Report.docx from the content modules.

    python docs/report/build_report.py        (run from the repository root)

Requires python-docx. Re-run after editing content_main.py / content_end.py.
"""
import os
import re
import subprocess
from pathlib import Path

from content_end import CONCLUSION, GENUINE, REFERENCES, REFLECTION, VERIFICATION
from content_main import MAIN
from docx_builder import ReportBuilder

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
os.chdir(HERE)


def words(text: str) -> int:
    text = re.sub(r"[*`]", "", text)
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’./%-]*", text))


def render(b: ReportBuilder, blocks, counter):
    for blk in blocks:
        kind = blk[0]
        if kind == "h1":
            b.heading(blk[1], 1)
        elif kind == "h2":
            b.heading(blk[1], 2)
        elif kind == "p":
            b.para(blk[1])
            counter.append(words(blk[1]))
        elif kind == "ul":
            b.bullets(blk[1])
            counter.extend(words(x) for x in blk[1])
        elif kind == "ph":
            b.placeholder(blk[1])
        elif kind == "fig":
            b.figure(blk[1], blk[2], blk[3] if len(blk) > 3 else 16)
        elif kind == "table":
            b.table(blk[1], blk[2], blk[3], blk[4] if len(blk) > 4 else None,
                    blk[5] if len(blk) > 5 else 9)
        elif kind == "code":
            b.code(blk[1], blk[2])
        elif kind == "evidence":
            rows = [[str(i + 6), os.path.basename(f), req] for i, (f, _, req) in enumerate(GENUINE)]
            rows += [["-", "docs/evidence/aws/*.txt (ECS, ALB, ECR, alarms, Logs Insights, test logs)",
                      "Deployment state, rollback and monitoring tests (account ID redacted)"],
                     ["-", "docs/evidence/github-repository.txt and the repository itself", "Git source control"]]
            b.table(f"Deployment evidence register (Figures 6-{5 + len(GENUINE)})",
                    ["Fig.", "Evidence file", "Requirement shown"], rows, [1.0, 9.6, 6.2], 8)
            for f, cap, _ in GENUINE:
                b.figure(f, cap, 15.5)


def src(rel):
    return (ROOT / rel).read_text()


def tree():
    out = subprocess.run(
        ["find", ".", "-path", "./.git", "-prune", "-o", "-path", "./docs/diagrams/png", "-prune", "-o",
         "-path", "*/__pycache__", "-prune", "-o", "-path", "*/.pytest_cache", "-prune", "-o",
         "-type", "f", "-print"], cwd=ROOT, capture_output=True, text=True).stdout
    files = sorted(p[2:] for p in out.split() if not p.endswith((".docx", ".DS_Store")))
    lines = ["campus-appointments/"]
    for f in files:
        depth = f.count("/")
        lines.append("    " * depth + "|-- " + f.split("/")[-1] if depth else "|-- " + f)
    # compact readable listing
    return "\n".join(["campus-appointments/"] + ["  " + f for f in files])


def build():
    b = ReportBuilder()
    count = []

    # ------------------------------------------------------- title page
    for _ in range(3):
        b.para("", single=True)
    b.para("**[INSERT PROGRAMME NAME - e.g. MSc Computer Science]**", align="center")
    b.para("**SWE7303 - DevOps**", align="center", size=16)
    b.para("Assessment 1: Functioning and Documented Solution", align="center", size=14)
    b.para("Portfolio coursework (100%)", align="center")
    b.para("*Campus Appointment Scheduling Platform: a cloud-native microservices application with a "
           "Jenkins CI/CD pipeline on AWS*", align="center")
    b.para("", single=True)
    b.para("Name: **Sagar**", align="center")
    b.para("Role: Cloud Infrastructure and Deployment (Member 3)", align="center")
    b.para("College ID: **[INSERT COLLEGE ID]**", align="center")
    b.para("Module tutor: Hany Chatha", align="center")
    b.para("Submission date: 11 December 2026", align="center")
    b.para("Word count (main report): see end of Section 12", align="center", size=11)
    b.page_break()

    # ------------------------------------------------------- front matter
    b.toc("Table of Contents", 'TOC \\o "1-2" \\h \\z \\u',
          "Right-click here and choose 'Update Field' (or press Ctrl+A then F9) to build the table of contents.")
    b.page_break()
    b.toc("List of Figures", 'TOC \\h \\z \\c "Figure"',
          "Right-click and choose 'Update Field' to build the list of figures.")
    b.toc("List of Tables", 'TOC \\h \\z \\c "Table"',
          "Right-click and choose 'Update Field' to build the list of tables.")
    b.page_break()

    # ------------------------------------------------------- body
    render(b, MAIN, count)
    render(b, REFLECTION, count)
    render(b, CONCLUSION, count)
    total = sum(count)
    b.para(f"**Word count:** {total:,} words (Sections 1-12, excluding the title page, contents lists, "
           "references, figures, tables, evidence placeholders and appendices).")
    b.page_break()

    # ------------------------------------------------------- references
    b.heading("References", 1)
    for r in REFERENCES:
        p = b.para(r, single=True)
        p.paragraph_format.left_indent = p.paragraph_format.first_line_indent = None
    b.page_break()

    # ------------------------------------------------------- appendices
    b.heading("Appendices", 1)
    b.para("Appendices are excluded from the word count. Source code is not reproduced in this report; the "
           "complete, commented code is in the GitHub repository and the submitted source archive. The "
           "appendices below index the files and state what each one does.", single=True)

    def index(title, rows):
        b.table(title, ["File", "Purpose"], rows, [6.0, 10.8], 8.5)

    b.heading("Appendix A: Repository structure", 2)
    b.code(tree())

    b.heading("Appendix B: Application source files", 2)
    index("Application source files", [
        ["services/user-service/app/", "Registration, login (JWT issuing), profile CRUD, PBKDF2 password hashing"],
        ["services/booking-service/app/main.py", "Slot and booking CRUD, atomic slot reservation, reschedule, cancel, completed/no-show status"],
        ["services/booking-service/app/notifier.py", "Calls notification-service; a failure is logged and never blocks a booking"],
        ["services/notification-service/app/", "Stores and serves in-app notifications behind an internal service key"],
        ["services/*/app/db.py", "Database creation and schema set-up guarded by a PostgreSQL advisory lock"],
        ["services/*/app/logging_config.py", "Structured JSON logs with a request ID carried across services"],
        ["frontend/public/", "HTML and JavaScript user interface"]])

    b.heading("Appendix C: Container configuration", 2)
    index("Dockerfiles and Compose files", [
        ["services/*/Dockerfile", "Multi-stage, non-root Python image with OS updates and a health check"],
        ["frontend/Dockerfile", "Unprivileged NGINX image serving the user interface"],
        ["docker-compose.yml", "PostgreSQL, three services, frontend and gateway for local runs"],
        ["docker-compose.ci.yml", "CI override that removes host ports so parallel builds do not clash"],
        ["gateway/nginx.conf", "Local stand-in for the ALB path rules"]])

    b.heading("Appendix D: Jenkins pipeline and scripts", 2)
    index("Pipeline files and scripts", [
        ["Jenkinsfile", "Multibranch pipeline: change detection, parallel quality gates, image build and scan, integration tests, approval, deploy, smoke tests"],
        ["jenkins/Jenkinsfile.rollback", "Parameterised manual rollback job"],
        ["jenkins/local/", "Lab Jenkins image, plugin list and configuration as code"],
        ["scripts/changed_services.sh", "Selects only the services touched by a commit"],
        ["scripts/deploy_service.sh", "Registers a task definition, updates the ECS service and waits for the rollout result"],
        ["scripts/rollback_service.sh", "Restores the previous or a named task-definition revision"],
        ["scripts/rollback_test.sh, inject_fault.sh", "Controlled rollback experiments recorded as evidence"]])

    b.heading("Appendix E: AWS deployment configuration (Terraform)", 2)
    b.para("All Terraform files are in infra/terraform/ and pass terraform validate and fmt -check "
           "(docs/evidence/terraform-validate-local.txt).", single=True)
    index("Terraform files", [
        ["network.tf, security.tf", "VPC across two availability zones, subnets, NAT gateway, security groups"],
        ["alb.tf", "Application Load Balancer, target groups and path-based routing rules"],
        ["ecr.tf", "Image repositories with immutable tags and scan on push"],
        ["ecs.tf", "Fargate cluster, task definitions and services with rolling deployment, circuit breaker and alarm rollback"],
        ["rds.tf, secrets.tf", "PostgreSQL instance and Secrets Manager entries for credentials and keys"],
        ["iam.tf", "Task execution and task roles (replaced by LabRole in the Learner Lab)"],
        ["cloudwatch.tf", "Log groups, metric filter, alarms, dashboard and SNS topic"],
        ["variables.tf, outputs.tf", "Inputs, including the Learner Lab switches, and outputs such as the ALB URL"]])

    b.heading("Appendix F: Automated test files", 2)
    index("Test files", [
        ["services/*/tests/", "Unit and API tests U01-U09, B01-B18, N01-N08"],
        ["tests/integration/test_end_to_end.py", "Cross-service tests I01-I04 and smoke tests, run locally and against the ALB"],
        ["tests/scripts/test_deploy_scripts.py", "Deploy and rollback script logic S01-S06 against a stub AWS CLI"]])

    b.heading("Appendix G: Diagram sources", 2)
    b.para("The figures were rendered with mermaid-cli 11.4.2 from the sources in docs/diagrams/*.mmd.",
           single=True)

    b.heading("Appendix H: Evidence register and AWS test timeline", 2)
    b.para("The full register (screenshots, CloudWatch graphs and raw logs with capture times) is "
           "docs/evidence/EVIDENCE_REGISTER.md. AWS timeline on 1 December 2026 (UTC):", single=True)
    b.table("AWS deployment and test timeline (1 December 2026, UTC)",
            ["Time", "Event", "Result"],
            [["14:49", "Terraform: ECR created, 4 images pushed", "OK"],
             ["14:59", "Terraform apply #1", "Failed: Cloud Map denied by Learner Lab"],
             ["15:01", "Terraform apply #2 (ALB fallback)", "OK: 87 resources in total"],
             ["15:02", "Integration tests against the ALB", "7/7 passed"],
             ["15:05", "Jenkins #14", "Blocked by Trivy (7 HIGH libxml2)"],
             ["15:33-15:48", "Jenkins #15, approved by the student", "3 services deployed; false failure on bake period; probe 513/1"],
             ["16:48-17:05", "Jenkins #17, approved by the student", "4 services deployed; smoke 4/4; probe 2,776/0"],
             ["17:06-17:14", "RB01 circuit breaker", "Rolled back automatically; 236 OK / 0 failed"],
             ["17:18-17:23", "RB02 alarm rollback, attempt 1", "Not rolled back; 104 errors"],
             ["17:19-17:21", "MON01 notification outage", "Alarm fired; bookings unaffected"],
             ["17:23-17:26", "RB03 manual rollback", "Restored in 159 s"],
             ["17:32-17:37", "RB02 attempt 2 (1-minute alarm)", "Not rolled back; 76 errors"],
             ["17:37-17:40", "RB03 manual rollback", "Restored in 158 s"],
             ["17:41", "terraform destroy", "See docs/evidence/terraform-destroy-aws.log"]],
            [2.4, 7.0, 7.4], 8)

    b.heading("Appendix I: Reference verification record", 2)
    b.table("Reference verification record (audit aid, completed 26 November 2026)",
            ["No.", "Reference", "Source type", "DOI / ISBN / URL", "Verification source", "Status"],
            VERIFICATION, [0.8, 3.4, 2.6, 3.6, 4.2, 2.2], 7.5)
    b.para("Summary: 20 sources - 8 books (requirement: at least 5), 6 refereed journal articles "
           "(requirement: at least 4), 1 NIST standard and 5 official documentation pages. Every source is "
           "cited in the text, and every citation appears in the reference list.", single=True)

    b.heading("Appendix J: Declaration of AI and software use", 2)
    b.para("Generative AI (Anthropic Claude, used through Claude Code between 26 November and 1 December "
           "2026) was used under my direction to generate the application code, configuration files, "
           "infrastructure code and diagrams, to run the tests, builds and AWS deployment, to draft sections "
           "of this report and to check references against Crossref and publisher records. "
           "PROJECT_EXECUTION_LOG.md records which actions were carried out by the AI agent and which by me. "
           "I reviewed and approved the work, and I take responsibility for its accuracy. Software used: "
           "Python, FastAPI, Docker, Jenkins, Terraform, AWS, mermaid-cli and Microsoft Word.")

    b.heading("Appendix K: Assessment compliance matrix", 2)
    b.table("Compliance matrix against the brief and format guide",
            ["Assessment requirement", "Report section", "Evidence", "Classification"],
            COMPLIANCE, [4.6, 2.4, 6.0, 3.8], 8)

    b.heading("Appendix L: Local execution evidence (summary)", 2)
    b.para("Full logs: docs/evidence/. Executed on the development workstation on 26 November 2026; "
           "these runs did not use Jenkins or AWS.", single=True)
    ev = (ROOT / "docs/evidence/integration-tests-local.txt").read_text()
    b.code("\n".join(l for l in ev.splitlines() if "::" in l or "passed" in l), "L.1 Integration tests")
    ut = (ROOT / "docs/evidence/unit-tests-and-static-analysis-local.txt").read_text()
    b.code("\n".join(l for l in ut.splitlines()
                     if re.search(r"^(##|TOTAL|=+ \d+ passed)|All checks|No known|No issues", l)),
           "L.2 Unit tests, coverage and static analysis")
    b.code("""Build  Branch                    Trigger    Services selected                         Result
#1     main                      indexing   all 4                                     FAILED  (ruff I001, lint config)
#2     main                      indexing   all 4                                     FAILED  (start-up race on empty DB)
#3     main                      indexing   all 4                                     SUCCESS (AWS stages skipped)
#4     main                      auto scan  all 4 (Jenkinsfile changed)               SUCCESS
#5     main                      auto scan  notification-service only                 SUCCESS
#6-#9  main                      auto scan  none (documentation-only commits)         SUCCESS
#10-13 main                      auto scan  all 4 / none                              SUCCESS
#14    main  (AWS enabled)       auto scan  all 4                                     FAILED  (Trivy: 7 HIGH libxml2, stale layer)
#15    main  (AWS enabled)       auto scan  all 4                                     FAILED  (bake period misread; 3 services deployed)
#16    main  (AWS enabled)       auto scan  all 4                                     FAILED  (corrupted pip downloads)
#17    main  (AWS enabled)       manual     all 4                                     SUCCESS (deployed to ECS, smoke 4/4)
#1     demo/failing-unit-test    auto scan  booking-service only (merge-base)         FAILED  (B06, regression blocked)""",
           "L.0 Jenkins builds (logs in docs/evidence/jenkins-*.log)")
    tv = (ROOT / "docs/evidence/trivy-scan-local.txt").read_text()
    b.code("\n".join(l for l in tv.splitlines() if l.startswith(("##", "Total"))), "L.3 Trivy image scan after remediation")

    out = HERE / "SWE7303_Report.docx"
    b.save(out)
    print(f"Saved {out}  |  main-report word count: {total}")


IV, NV, DN, AU = ("Implemented and verified", "Implemented, not independently verified",
                  "Documented, not implemented in AWS", "Awaiting user action")
COMPLIANCE = [
    ["LO1: plan, construct, implement a DevOps solution", "1-10", "Code, Jenkins runs, Terraform deployment on AWS", IV],
    ["LO2: evaluate implementation strategies", "4-6", "Tables 8, 9 and 11; measured rollback results", "Addressed with evidence"],
    ["LO3: evaluate tools", "4.4, 6, 11", "Table 7; Jenkins and CloudWatch critique from real behaviour", "Addressed with evidence"],
    ["Cloud-native microservices app with CRUD and status management", "2, 5, 7", "Unit/integration tests; browser walkthrough locally and on AWS", IV],
    ["Git source control with meaningful commits", "6, App. A", "Private GitHub repository; commits as work happened", IV],
    ["Jenkins pipeline", "6", "17 builds incl. AWS deployments; screenshots and logs", IV + " (local lab Jenkins)"],
    ["Pipeline handles multiple microservices independently", "6.2", "Build #5 selected one service; per-service deploys", IV],
    ["Automated testing and failure gates", "8", "35 unit, 6 script, 7 integration tests; blocked regression and CVEs", IV],
    ["Docker containerisation", "7.2", "Images in ECR, running on Fargate", IV],
    ["AWS services (ECR, ECS Fargate, ALB, RDS, Secrets Manager, CloudWatch)", "5, 6", "Deployed with Terraform, then destroyed", IV + " (Learner Lab deviations, Table 9)"],
    ["Minimal-downtime deployment", "6.4", "Build #17 probe: 2,776 OK / 0 failed", IV],
    ["Monitoring and logging", "6.5", "CloudWatch Logs, metric filter, alarm test MON01", IV],
    ["Rollback: circuit breaker and manual", "6.6", "RB01, RB03 on AWS", IV],
    ["Rollback: CloudWatch-alarm triggered", "6.6", "RB02 failed twice (metric delay > bake period)", "Implemented, NOT verified (failed test)"],
    ["Documentation, scripts and configuration", "App. A-H, docs/", "README, RUNBOOK, API, TEST_REPORT", IV],
    ["Test report", "8, docs/TEST_REPORT.md", "Actual results, including failures", IV],
    ["Deployment evidence (screenshots)", "9", "12 figures + AWS API records", IV + " (no console screenshots)"],
    ["Gantt chart", "10", "Figure 18 (illustrative plan)", "Included; confirm dates"],
    ["Task / work division", "3", "Table 6 (group allocation)", "Completed"],
    ["Personal reflection and role (20%)", "11", "Gibbs cycle, grounded in the execution log", "Completed; student to check"],
    ["Formatting: Arial 12, double spacing, page numbers, lists", "Whole document", "Generated to specification", IV],
    ["Anonymity (College ID only)", "Title page", "Name included at the student's request; account ID redacted", AU + " (check the anonymous-marking rule; insert College ID)"],
    ["Approx. 4,000 words +/-10%", "End of Section 12", "Counted automatically", IV],
    ["15-20 sources; >=5 books; >=4 journals; UGM Harvard", "References, App. I", "20 sources: 8 books, 6 journals", IV],
    ["Software/GAI declaration", "App. J", "Completed", "Completed"],
    ["Practical demonstration (20%)", "-", "Local stack and Jenkins demonstrable; AWS can be redeployed with Terraform", AU + " (rehearse)"],
]

if __name__ == "__main__":
    build()
