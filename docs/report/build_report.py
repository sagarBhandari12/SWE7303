"""Builds docs/report/SWE7303_Report.docx from the content modules.

    python docs/report/build_report.py        (run from the repository root)

Requires python-docx. Re-run after editing content_main.py / content_end.py.
"""
import os
import re
import subprocess
from pathlib import Path

from content_end import CONCLUSION, EVIDENCE, REFERENCES, REFLECTION, VERIFICATION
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
            b.table("Deployment evidence register (Figures 6-19)",
                    ["Fig.", "Screenshot", "What it must show", "Where to obtain it", "Requirement shown", "Section"],
                    [[str(i + 6), *e] for i, e in enumerate(EVIDENCE)],
                    [1.0, 2.6, 4.6, 3.8, 3.0, 1.6], 8)
            for i, e in enumerate(EVIDENCE):
                b.figure_placeholder(
                    f"{e[0]} [placeholder - authentic screenshot required]",
                    f"[INSERT AUTHENTIC SCREENSHOT HERE: {e[0].upper()}] - must show: {e[1]}. "
                    f"Capture from: {e[2]}.")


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
           "references, figures, tables, code listings, evidence placeholders and appendices).")
    b.page_break()

    # ------------------------------------------------------- references
    b.heading("References", 1)
    for r in REFERENCES:
        p = b.para(r, single=True)
        p.paragraph_format.left_indent = p.paragraph_format.first_line_indent = None
    b.page_break()

    # ------------------------------------------------------- appendices
    b.heading("Appendices", 1)
    b.para("Appendices are excluded from the word count. The complete, commented source code is in the "
           "GitHub repository; the most important files are reproduced here for the marker's convenience.",
           single=True)

    b.heading("Appendix A: Repository structure", 2)
    b.code(tree())

    b.heading("Appendix B: Application source code (selected files)", 2)
    b.code(src("services/booking-service/app/main.py"), "B.1 services/booking-service/app/main.py")
    b.code(src("services/booking-service/app/notifier.py"), "B.2 services/booking-service/app/notifier.py")
    b.code(src("services/user-service/app/security.py"), "B.3 services/user-service/app/security.py")
    b.code(src("services/user-service/app/logging_config.py"), "B.4 services/*/app/logging_config.py")

    b.heading("Appendix C: Dockerfiles and Docker Compose configuration", 2)
    b.code(src("services/booking-service/Dockerfile"), "C.1 services/booking-service/Dockerfile (identical pattern for all back-end services)")
    b.code(src("frontend/Dockerfile"), "C.2 frontend/Dockerfile")
    b.code(src("docker-compose.yml"), "C.3 docker-compose.yml")
    b.code(src("gateway/nginx.conf"), "C.4 gateway/nginx.conf (local stand-in for the ALB)")

    b.heading("Appendix D: Jenkins pipeline and scripts", 2)
    b.code(src("Jenkinsfile"), "D.1 Jenkinsfile")
    b.code(src("jenkins/Jenkinsfile.rollback"), "D.2 jenkins/Jenkinsfile.rollback")
    b.code(src("scripts/changed_services.sh"), "D.3 scripts/changed_services.sh")
    b.code(src("scripts/deploy_service.sh"), "D.4 scripts/deploy_service.sh")
    b.code(src("scripts/rollback_service.sh"), "D.5 scripts/rollback_service.sh")

    b.heading("Appendix E: AWS deployment configuration (Terraform)", 2)
    b.para("All Terraform files are in infra/terraform/ and pass terraform validate and fmt -check "
           "(docs/evidence/terraform-validate-local.txt). The core files are reproduced below; network.tf, "
           "security.tf, ecr.tf, rds.tf, secrets.tf and iam.tf are in the repository.", single=True)
    for f in ("variables.tf", "alb.tf", "ecs.tf", "cloudwatch.tf"):
        b.code(src(f"infra/terraform/{f}"), f"E. infra/terraform/{f}")

    b.heading("Appendix F: Automated testing scripts", 2)
    b.code(src("services/booking-service/tests/test_bookings.py"), "F.1 services/booking-service/tests/test_bookings.py")
    b.code(src("tests/integration/test_end_to_end.py"), "F.2 tests/integration/test_end_to_end.py")

    b.heading("Appendix G: Diagram sources (Mermaid)", 2)
    b.para("Rendered with mermaid-cli 11.4.2; sources in docs/diagrams/ can be edited and re-rendered.",
           single=True)
    for f in sorted((ROOT / "docs/diagrams").glob("*.mmd")):
        b.code(f.read_text(), f"G. docs/diagrams/{f.name}")

    b.heading("Appendix H: Deployment evidence checklist and capture instructions", 2)
    steps = [
        "Push the repository to GitHub and enable branch protection on main (Figure 6).",
        "Install Jenkins on an EC2 instance with an instance role; install the Pipeline, Git, Docker Pipeline, "
        "JUnit, Timestamper and Workspace Cleanup plugins; install Docker, AWS CLI v2, jq and Trivy on the agent "
        "labelled 'docker'. Set ECR_REGISTRY and ALB_URL as global environment variables (Figures 7-10).",
        "From infra/terraform: copy terraform.tfvars.example to terraform.tfvars, run terraform init, plan "
        "and apply with -target=aws_ecr_repository.svc first, push one image per service, then apply fully. "
        "Run scripts/bootstrap_databases.sh once.",
        "Run the main-branch pipeline and approve deployment; capture ECR, ECS, ALB and the running "
        "application (Figures 13-16).",
        "Generate traffic through the UI; capture the CloudWatch dashboard and a Logs Insights query such "
        "as: fields @timestamp, service, path, status, request_id | sort @timestamp desc (Figures 17-18).",
        "Rollback test: change the booking-service health endpoint to return 503 on a branch, merge, deploy "
        "and capture the ECS 'rolled back' service event and the failed Jenkins build (Figure 19). Revert "
        "the change afterwards.",
        "Update Table 11 with actual results, replace every placeholder and refresh all fields in Word.",
        "Destroy or scale down AWS resources after the demonstration to avoid charges (terraform destroy; "
        "RDS deletion protection must first be disabled).",
    ]
    b.bullets(steps, numbered=True)

    b.heading("Appendix I: Reference verification record", 2)
    b.table("Reference verification record (audit aid, completed 26 November 2026)",
            ["No.", "Reference", "Source type", "DOI / ISBN / URL", "Verification source", "Status"],
            VERIFICATION, [0.8, 3.4, 2.6, 3.6, 4.2, 2.2], 7.5)
    b.para("Summary: 20 sources - 8 books (requirement: at least 5), 6 refereed journal articles "
           "(requirement: at least 4), 1 NIST standard and 5 official documentation pages. Every source is "
           "cited in the text, and every citation appears in the reference list.", single=True)

    b.heading("Appendix J: Declaration of AI and software use", 2)
    b.placeholder(
        "**Complete honestly according to the University's current GAI policy and the module's assessment "
        "category before submission.** Draft wording: Generative AI (Anthropic Claude, accessed through "
        "Claude Code on 26 November 2026) was used to [EDIT: e.g. generate an initial version of the "
        "application code, configuration files and diagrams; draft sections of this report; check "
        "references against Crossref and publisher records]. All AI-generated material was reviewed, "
        "executed, tested and edited by me, and I take responsibility for its accuracy. The personal "
        "reflection in Section 11 describes my own experience. [EDIT: list any other tools, e.g. "
        "Grammarly, GitHub Copilot.] Software used: Python, FastAPI, Docker, Jenkins, Terraform, AWS, "
        "mermaid-cli, Microsoft Word.")

    b.heading("Appendix K: Assessment compliance matrix", 2)
    b.table("Compliance matrix against the brief and format guide",
            ["Assessment requirement", "Report section", "Evidence included or required", "Compliance"],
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
    tv = (ROOT / "docs/evidence/trivy-scan-local.txt").read_text()
    b.code("\n".join(l for l in tv.splitlines() if l.startswith(("##", "Total"))), "L.3 Trivy image scan after remediation")

    out = HERE / "SWE7303_Report.docx"
    b.save(out)
    print(f"Saved {out}  |  main-report word count: {total}")


COMPLIANCE = [
    ["LO1: plan, construct, implement a DevOps solution", "1-10", "Code, Compose, Jenkinsfile, Terraform; local test logs", "Implemented; cloud run awaiting evidence"],
    ["LO2: evaluate implementation strategies", "4, 5, 6", "Deployment, data, rollback and security comparisons; Tables 8, 10", "Addressed"],
    ["LO3: evaluate tools", "4.4, 6, 11", "Table 7 with alternatives; Jenkins critique", "Addressed"],
    ["Cloud-native microservices application with CRUD", "2, 5, 7", "Three services + frontend; Table 5; tests U/B/N", "Implemented, tested locally"],
    ["Pipeline uses Git, Jenkins, Docker and AWS services", "4.4, 6", "Jenkinsfile; ECR/ECS/RDS/CloudWatch Terraform; CodeCommit/CodeBuild/Beanstalk evaluated", "Implemented; Jenkins/AWS run awaiting evidence"],
    ["Pipeline handles multiple microservices", "6.2", "changed_services.sh, parallel stages", "Implemented; Jenkins run awaiting evidence (P02)"],
    ["Automated testing", "8", "29 unit + 7 integration tests passed locally; Jenkins gates", "Tested locally; Jenkins evidence required"],
    ["Minimal-downtime deployment", "6.4", "Rolling 100/200, health checks, draining", "Implemented as code; DEP01 awaiting"],
    ["Monitoring and logging", "6.5", "JSON logs, alarms, dashboard in Terraform", "Implemented as code; MON01 awaiting"],
    ["Rollback process", "6.6", "Circuit breaker, alarm rollback, scripts, manual job", "Implemented as code; RB01-RB03 awaiting"],
    ["Well documented, easy to maintain", "5-7, App. A-G", "Commented code, diagrams, single service map in Terraform", "Addressed"],
    ["Design document, scripts and configuration files", "5-7, App. C-E", "Repository and appendices", "Included"],
    ["Test report", "8", "Table 11 separating local results from pending", "Included"],
    ["Deployment evidence (screenshots)", "9, App. H", "Figures 6-19 placeholders; capture steps", "REQUIRED from student"],
    ["GitHub link in report", "9", "Placeholder", "REQUIRED from student"],
    ["Gantt chart", "10", "Figure 20 (illustrative)", "Included; confirm dates"],
    ["Task / work division", "3", "Table 6 (illustrative)", "Confirm against group proposal"],
    ["Personal reflection and role (20%)", "11", "Gibbs-structured draft", "REQUIRES personal editing ([CONFIRM] markers)"],
    ["Title page, TOC, lists of figures and tables", "Front matter", "Word fields", "Included; update fields in Word"],
    ["Arial 12, double spacing, page numbers", "Whole document", "Body text Arial 12 double-spaced; tables/code single-spaced", "Included"],
    ["Anonymity (College ID only)", "Title page", "No name included", "Insert College ID"],
    ["Approx. 4,000 words (+/-10%)", "End of Section 12", "Counted automatically", "Within range (see statement)"],
    ["15-20 sources; >=5 books; >=4 journals; UGM Harvard", "References, App. I", "20 sources: 8 books, 6 journals", "Verified"],
    ["Software/GAI declaration", "App. J", "Draft declaration", "REQUIRES student completion"],
    ["Practical demonstration (20%)", "-", "Local stack demonstrable now; AWS demo after deployment", "Prepare live demo"],
]

if __name__ == "__main__":
    build()
