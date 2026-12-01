"""Sections 11-12, references, evidence register and appendix metadata."""

S = "../evidence/screenshots/"

# Genuine captures shown as Figures 6-12: (file, caption, register row)
A = "../evidence/aws/"

# Genuine evidence shown as Figures 6-17: (path, caption, requirement)
GENUINE = [
    (S + "EV-J12-jenkins-stage-view-aws-deployments.png", "Jenkins stage view including the AWS deployment builds (genuine capture)",
     "Pipeline stages, gates, deployments"),
    (S + "EV-J04-jenkins-build-3-pipeline-graph.png", "Parallel per-service branches in the pipeline (genuine capture)",
     "Multiple microservices in one pipeline"),
    (S + "EV-J05-jenkins-build-3-test-results.png", "JUnit test results in Jenkins (genuine capture)", "Automated testing"),
    (S + "EV-J10-jenkins-regression-blocked-test-report.png", "Deliberate regression blocked on a feature branch (genuine capture)",
     "Failed test prevents unsafe deployment"),
    (S + "EV-J11-jenkins-build-5-selective-notification-only.png", "Build selecting only the changed service (genuine capture)",
     "Independent service builds"),
    (S + "EV-J14-jenkins-build-17-deployed-and-smoke-tested.png", "Build #17 deployed to AWS and smoke-tested (genuine capture)",
     "Continuous delivery to AWS"),
    (S + "AWS-EV-A04-student-booked-with-notification.png", "Booking with notification on the AWS deployment (genuine capture)",
     "Deployed application, CRUD, service communication"),
    (S + "AWS-EV-A07-staff-marked-appointment-completed.png", "Staff view after reschedule, cancel and completion on AWS (genuine capture)",
     "CRUD, status management on AWS"),
    (A + "cw-requests-5xx-final-20261201-1740.png", "ALB requests and target 5xx rendered by CloudWatch (genuine)",
     "Monitoring; deployment traffic"),
    (A + "cw-notification-failures-final-20261201-1740.png", "NotificationFailures log metric during the outage test (CloudWatch)",
     "Logging-based monitoring (MON01)"),
    (A + "cw-booking-rollback-tests-20261201-1740.png", "booking-service 5xx and target health during rollback tests (CloudWatch)",
     "Rollback behaviour (RB01-RB03)"),
    (A + "cw-ecs-cpu-final-20261201-1740.png", "ECS CPU utilisation per service (CloudWatch)", "Infrastructure metrics"),
]

# No remaining placeholders: console views replaced by API records in docs/evidence/aws/
EVIDENCE = []

REFLECTION = [
("h1", "11. Personal Reflection and Individual Role"),
("ph", "**DRAFT BUILT FROM THE PROJECT LOG - VERIFY AND PERSONALISE BEFORE SUBMISSION.** The implementation "
       "was carried out by an AI engineering agent (Claude) working under my direction, and "
       "PROJECT_EXECUTION_LOG.md records who did what. This reflection therefore concerns my role in "
       "specifying, directing, reviewing, approving and verifying that work. Passages marked [CONFIRM] "
       "describe things only I can attest to and must be rewritten in my own words; delete anything that "
       "did not happen."),
("p", "Gibbs' (1988) reflective cycle structures this reflection because its progression from "
      "description through analysis to an action plan suits a project in which the most useful learning "
      "came from things that went wrong."),
("h2", "11.1 Description: role and contribution"),
("p", "My role was DevOps and CI/CD coordinator. I specified the scenario, quality bar and technology "
      "constraints, commissioned the implementation through an AI engineering agent, and kept the "
      "decisions that carry risk: publishing the repository, spending money on AWS and approving "
      "deployments. The execution log separates the agent's work, which included writing the code, running "
      "the Jenkins builds and diagnosing defects, from mine: authorising commits and the private GitHub "
      "repository, approving the AWS plan after reviewing its cost, configuring the Learner Lab "
      "credentials myself, and approving the production deployments at the Jenkins gate (builds #15 "
      "and #17). [CONFIRM: add anything else you personally reviewed, re-ran or changed.]"),
("h2", "11.2 Feelings"),
("p", "[CONFIRM: describe honestly how you felt about delegating implementation, about builds #1 and #2 "
      "failing after local tests had passed, and about the cost exposure of AWS.]"),
("h2", "11.3 Evaluation"),
("p", "Coordination worked well where requirements were explicit. Insisting on graded evidence meant the "
      "pipeline was proven as far as the environment allowed: five Jenkins builds and a deliberately "
      "broken branch show the gates operating rather than merely configured. It worked less well for "
      "accountability. When implementation is delegated, understanding must be demonstrated through "
      "review and explanation rather than authorship, and the practical demonstration will test exactly "
      "that. Cloud access was also arranged late: the Learner Lab's session limit, restricted region and "
      "denied services were discovered only on deployment day, and the session timer, rather than "
      "engineering judgement, ended up dictating how much rollback testing was possible. Settling "
      "access and constraints in the first sprint would have removed that pressure."),
("h2", "11.4 Analysis"),
("p", "The defects were the richest source of learning. Build #1 failed on a lint rule that had passed "
      "locally, because the tool behaved differently in a different directory: a small instance of the "
      "'works on my machine' problem that continuous integration exists to expose. Build #2 failed because "
      "two processes created tables at once on an empty database, a race that never appeared on a "
      "workstation where tables already existed. This illustrates why Humble and Farley (2010) insist that "
      "tests run in production-like environments, and it would have struck again when several ECS tasks "
      "started together. The cost analysis was equally instructive: published London prices showed that "
      "idle components such as the NAT gateway, load balancer and database, not compute, dominate the "
      "bill, so cost is an architectural property rather than an afterthought. Finally, the AI agent's "
      "code failed the same gates that human code would; automated agents need the same review, testing "
      "and declaration as any other contributor. The first live deployment taught the sharpest lesson: "
      "two pipeline faults, a misread ECS bake period and a clean-up step that deleted the rollback "
      "scripts, had passed every local test, because the rollback path had only been exercised against a "
      "stub. A safety mechanism that has never run for real should be treated as untested. [CONFIRM: add "
      "what you concluded from reviewing these failures.]"),
("h2", "11.5 Conclusion and limitations"),
("p", "The main limitation of my approach is depth of hands-on practice. I can explain why each gate "
      "exists, but the commands were mostly executed on my behalf. Before the demonstration I must be able "
      "to run the pipeline, interpret a failed stage and perform a rollback unaided. [CONFIRM: add any "
      "time-management or teamwork issues.]"),
("h2", "11.6 Action plan"),
("ul", ["Re-run the Jenkins pipeline myself, break and repair a test, and record it in the log as my own action.",
        "Authorise AWS with a budget alert, execute the deployment and rollback tests, then destroy the environment.",
        "Walk through every Jenkinsfile stage and Terraform file until I can explain them without notes.",
        "In future projects, agree cloud access and budget in the first sprint.",
        "Treat AI-generated contributions under the same review and gates as human code, and declare them."]),
]

CONCLUSION = [
("h1", "12. Conclusion and Future Scope"),
("p", "This report has presented a Campus Appointment Scheduling Platform built as three FastAPI "
      "microservices and a web frontend, with a Jenkins pipeline that tests, scans, builds and deploys only "
      "the services that change, rolling updates that retain full capacity, layered rollback and "
      "CloudWatch monitoring. Against LO1, the solution is planned, constructed and implemented as code; "
      "against LO2, deployment, data, rollback and security strategies were compared and their residual "
      "risks stated; against LO3, each tool was evaluated against credible alternatives."),
("p", "The evidence must be read precisely. Verified: the application, containers and test suites; "
      "static, dependency, image and secret scanning; Terraform provisioning on AWS; and continuous "
      "delivery from Jenkins to ECS with no failed requests in the final rollout, circuit-breaker and "
      "manual rollback, and alarm-based monitoring. Not verified: alarm-triggered rollback, which failed "
      "because metrics lagged the bake period, and the designed region, IAM roles, Service Connect and "
      "two-task redundancy, which the lab account could not provide."),
("p", "Future work, in priority order, is to replace alarm-based rollback with blue/green or canary "
      "releases that have a configurable bake time; add HTTPS and asymmetric token signing; introduce "
      "versioned migrations; place an SQS queue between booking and notification; restore Multi-AZ "
      "redundancy; and add load testing and distributed tracing."),
]

REFERENCES = [
    "Amazon Web Services (AWS). (n.d.a) *Deploy Amazon ECS services by replacing tasks*. [Online] Available from: https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-type-ecs.html. [Accessed 26 November 2026].",
    "Amazon Web Services (AWS). (n.d.b) *How the Amazon ECS deployment circuit breaker detects failures*. [Online] Available from: https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-circuit-breaker.html. [Accessed 26 November 2026].",
    "Amazon Web Services (AWS). (n.d.c) *How CloudWatch alarms detect Amazon ECS deployment failures*. [Online] Available from: https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-alarm-failure.html. [Accessed 26 November 2026].",
    "Amazon Web Services (AWS). (n.d.d) *Use Service Connect to connect Amazon ECS services with short names*. [Online] Available from: https://docs.aws.amazon.com/AmazonECS/latest/developerguide/service-connect.html. [Accessed 26 November 2026].",
    "Bass, L., Weber, I. and Zhu, L. (2015) *DevOps: a software architect's perspective*. Upper Saddle River, NJ: Addison-Wesley.",
    "Beyer, B., Jones, C., Petoff, J. and Murphy, N.R. (eds.) (2016) *Site reliability engineering: how Google runs production systems*. Sebastopol, CA: O'Reilly Media.",
    "Ebert, C., Gallardo, G., Hernantes, J. and Serrano, N. (2016) DevOps. *IEEE Software*, [Online] 33(3), pp. 94-100. Available from: https://doi.org/10.1109/MS.2016.68. [Accessed 26 November 2026].",
    "Forsgren, N., Humble, J. and Kim, G. (2018) *Accelerate: the science of lean software and DevOps: building and scaling high performing technology organizations*. Portland, OR: IT Revolution Press.",
    "Gibbs, G. (1988) *Learning by doing: a guide to teaching and learning methods*. London: Further Education Unit.",
    "Humble, J. and Farley, D. (2010) *Continuous delivery: reliable software releases through build, test, and deployment automation*. Upper Saddle River, NJ: Addison-Wesley.",
    "Jamshidi, P., Pahl, C., Mendonça, N.C., Lewis, J. and Tilkov, S. (2018) Microservices: the journey so far and challenges ahead. *IEEE Software*, [Online] 35(3), pp. 24-35. Available from: https://doi.org/10.1109/MS.2018.2141039. [Accessed 26 November 2026].",
    "Jenkins. (n.d.) *Pipeline syntax*. [Online] Available from: https://www.jenkins.io/doc/book/pipeline/syntax/. [Accessed 26 November 2026].",
    "Kim, G., Humble, J., Debois, P., Willis, J. and Forsgren, N. (2021) *The DevOps handbook: how to create world-class agility, reliability, and security in technology organizations*. 2nd ed. Portland, OR: IT Revolution Press.",
    "Leite, L., Rocha, C., Kon, F., Milojicic, D. and Meirelles, P. (2019) A survey of DevOps concepts and challenges. *ACM Computing Surveys*, [Online] 52(6), pp. 1-35. Available from: https://doi.org/10.1145/3359981. [Accessed 26 November 2026].",
    "Newman, S. (2021) *Building microservices: designing fine-grained systems*. 2nd ed. Sebastopol, CA: O'Reilly Media.",
    "Rahman, A., Mahdavi-Hezaveh, R. and Williams, L. (2019) A systematic mapping study of infrastructure as code research. *Information and Software Technology*, [Online] 108, pp. 65-77. Available from: https://doi.org/10.1016/j.infsof.2018.12.004. [Accessed 26 November 2026].",
    "Richardson, C. (2018) *Microservices patterns: with examples in Java*. Shelter Island, NY: Manning Publications.",
    "Shahin, M., Ali Babar, M. and Zhu, L. (2017) Continuous integration, delivery and deployment: a systematic review on approaches, tools, challenges and practices. *IEEE Access*, [Online] 5, pp. 3909-3943. Available from: https://doi.org/10.1109/ACCESS.2017.2685629. [Accessed 26 November 2026].",
    "Souppaya, M., Morello, J. and Scarfone, K. (2017) *Application container security guide*. NIST Special Publication 800-190. [Online] Gaithersburg, MD: National Institute of Standards and Technology. Available from: https://doi.org/10.6028/NIST.SP.800-190. [Accessed 26 November 2026].",
    "Waseem, M., Liang, P. and Shahin, M. (2020) A systematic mapping study on microservices architecture in DevOps. *Journal of Systems and Software*, [Online] 170, 110798. Available from: https://doi.org/10.1016/j.jss.2020.110798. [Accessed 26 November 2026].",
]

# (No., short reference, type, identifier, verification source, status)
VERIFICATION = [
    ["1", "AWS (n.d.a) rolling deployments", "Official documentation", "docs.aws.amazon.com/.../deployment-type-ecs.html", "Page fetched 26/11/2026 (HTTP 200); title matched; min/max percent behaviour read", "Verified"],
    ["2", "AWS (n.d.b) circuit breaker", "Official documentation", "docs.aws.amazon.com/.../deployment-circuit-breaker.html", "Page fetched; rollback to last COMPLETED deployment confirmed", "Verified"],
    ["3", "AWS (n.d.c) CloudWatch alarms", "Official documentation", "docs.aws.amazon.com/.../deployment-alarm-failure.html", "Page fetched; rolling-controller-only support confirmed", "Verified"],
    ["4", "AWS (n.d.d) Service Connect", "Official documentation", "docs.aws.amazon.com/.../service-connect.html", "Page fetched; title matched", "Verified"],
    ["5", "Bass et al. (2015)", "Academic book", "ISBN 9780134049847", "Open Library ISBN record: title, Addison-Wesley, 2015", "Verified"],
    ["6", "Beyer et al. (2016)", "Academic/professional book", "ISBN 9781491929124", "Open Library ISBN record: O'Reilly, 2016, 1st ed.", "Verified"],
    ["7", "Ebert et al. (2016)", "Refereed journal article", "doi:10.1109/MS.2016.68", "Crossref: IEEE Software 33(3), 94-100, 2016", "Verified"],
    ["8", "Forsgren et al. (2018)", "Academic/professional book", "ISBN 9781942788331", "Open Library ISBN record: IT Revolution Press, 2018", "Verified"],
    ["9", "Gibbs (1988)", "Academic book", "ISBN 9781853380716", "Open Library record: Learning by doing, G. Gibbs, FEU, 1988", "Verified; place of publication varies between catalogues (London/Oxford) - check library record"],
    ["10", "Humble and Farley (2010)", "Academic/professional book", "ISBN 9780321601919", "Open Library ISBN record: Addison-Wesley, 2010", "Verified"],
    ["11", "Jamshidi et al. (2018)", "Refereed journal article", "doi:10.1109/MS.2018.2141039", "Crossref: IEEE Software 35(3), 24-35, 2018", "Verified"],
    ["12", "Jenkins (n.d.)", "Official documentation", "jenkins.io/doc/book/pipeline/syntax/", "Page fetched (HTTP 200); title 'Pipeline Syntax'", "Verified"],
    ["13", "Kim et al. (2021)", "Academic/professional book", "ISBN 9781950508402", "Open Library ISBN record: 2nd ed., IT Revolution Press, 2021", "Verified"],
    ["14", "Leite et al. (2019)", "Refereed journal article", "doi:10.1145/3359981", "Crossref: ACM Computing Surveys 52(6), pp. 1-35 (article 127); issued online 14/11/2019", "Verified (issue print date 2020; cited by issue year 2019 as ACM)"],
    ["15", "Newman (2021)", "Academic/professional book", "ISBN 9781492034025", "Open Library ISBN record (title, O'Reilly); record lists 2020 pre-publication date, publisher release 2021", "Verified; confirm year 2021 in library catalogue"],
    ["16", "Rahman et al. (2019)", "Refereed journal article", "doi:10.1016/j.infsof.2018.12.004", "Crossref: IST 108, 65-77, April 2019", "Verified"],
    ["17", "Richardson (2018)", "Academic/professional book", "ISBN 9781617294549", "Open Library ISBN record: Manning, 2018", "Verified"],
    ["18", "Shahin et al. (2017)", "Refereed journal article", "doi:10.1109/ACCESS.2017.2685629", "Crossref: IEEE Access 5, 3909-3943, 2017", "Verified"],
    ["19", "Souppaya et al. (2017)", "Government standard", "doi:10.6028/NIST.SP.800-190", "Crossref record and csrc.nist.gov page (HTTP 200)", "Verified"],
    ["20", "Waseem et al. (2020)", "Refereed journal article", "doi:10.1016/j.jss.2020.110798", "Crossref: JSS 170, 110798, December 2020", "Verified"],
]
