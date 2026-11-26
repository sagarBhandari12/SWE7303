"""Sections 11-12, references, evidence register and appendix metadata."""

EVIDENCE = [
    # (title, what it must show, where to obtain it, requirement demonstrated, report section)
    ("GitHub repository", "Repository root, branch list and commit history with meaningful messages from each member",
     "github.com > repository > Code and Insights > Commits", "Git source control, team contribution", "3, 6.1"),
    ("Jenkins dashboard", "Multibranch pipeline job with main and feature branches and recent build status",
     "Jenkins > Dashboard", "Jenkins CI/CD in place", "6.1"),
    ("Jenkins pipeline stages", "Stage view with all ten stages and parallel per-service branches",
     "Jenkins > job > main > Stage View (or Blue Ocean)", "Automated, multi-service pipeline", "6.1, 6.2"),
    ("Successful Jenkins build", "Console output ending 'Finished: SUCCESS', showing image tags and the deploy script result",
     "Jenkins > build > Console Output", "End-to-end CI/CD run", "6"),
    ("Automated test results", "JUnit test result trend and per-service test counts",
     "Jenkins > build > Test Result", "Automated testing", "8"),
    ("Docker images", "docker images output with campus/* images tagged with the Git SHA",
     "Terminal on Jenkins agent or laptop", "Containerisation", "7.2"),
    ("Docker containers", "docker compose ps showing all six containers healthy",
     "Terminal: docker compose ps", "Local multi-container environment", "7.2"),
    ("Amazon ECR", "The four repositories, immutable tags and scan-on-push results",
     "AWS console > ECR > Repositories", "Container registry, image management", "6.3"),
    ("ECS services and tasks", "Cluster campus-prod with four services, 2/2 running tasks each, deployment events",
     "AWS console > ECS > Clusters > campus-prod", "Cloud deployment on Fargate", "5.1, 6.4"),
    ("ALB target health", "Each target group with healthy targets and the path-based listener rules",
     "AWS console > EC2 > Target Groups / Load Balancers > Listeners", "Load balancing and health checks", "5.1, 6.4"),
    ("Running web application", "Browser at the ALB DNS name showing slots, bookings and notifications",
     "Browser: http://<alb-dns-name>", "Working application, CRUD", "2"),
    ("CloudWatch dashboard", "campus-prod dashboard with requests, 5xx, p95 latency, CPU and notification failures",
     "AWS console > CloudWatch > Dashboards", "Monitoring", "6.5"),
    ("CloudWatch logs", "Logs Insights query over /ecs/campus-prod/* filtering by request_id across services",
     "AWS console > CloudWatch > Logs Insights", "Logging and traceability", "6.5"),
    ("Rollback evidence", "ECS service events showing a failed deployment and automatic rollback, plus the Jenkins log",
     "AWS console > ECS > service > Deployments/Events; Jenkins console", "Rollback mechanism", "6.6"),
]

REFLECTION = [
("h1", "11. Personal Reflection and Individual Role"),
("ph", "**ILLUSTRATIVE DRAFT - EDIT BEFORE SUBMISSION.** This reflection is written for the assumed role "
       "of DevOps and CI/CD engineer (Member B). The technical events it describes (the failed dependency "
       "audit, the image-scan failures and the stale-DNS defect) did occur while the prototype was built "
       "and are logged in docs/evidence/. Statements about personal feelings, team discussions and time "
       "management are placeholders: replace every passage marked [CONFIRM] with your genuine experience, "
       "because the reflection must describe your own role and learning."),
("p", "Gibbs' (1988) reflective cycle structures this reflection because its progression from "
      "description through analysis to an action plan suits a technical project in which the most useful "
      "learning came from things that went wrong."),
("h2", "11.1 Description: role and contribution"),
("p", "My role was DevOps and CI/CD engineer. I wrote the Dockerfiles and the Compose environment, the "
      "Jenkinsfile and its change-detection, deployment and rollback scripts, and I agreed the ECS "
      "deployment settings with the cloud engineer. I proposed the monorepo with selective builds and the "
      "rule that every gate must fail the build rather than warn. [CONFIRM: list the commits, pull "
      "requests and decisions that are genuinely yours.]"),
("h2", "11.2 Feelings"),
("p", "[CONFIRM] At the start I was confident about containers but uncertain about AWS networking, and "
      "I underestimated how much of the work would be about failure rather than success paths. When the "
      "security gates failed builds that had passed every functional test, my first reaction was "
      "frustration that the tools were obstructing progress; that reaction changed once I understood what "
      "they had found."),
("h2", "11.3 Evaluation"),
("p", "What went well was the decision to make the local environment mirror AWS. Because the gateway "
      "reproduced the load balancer's path rules, the same integration tests could later serve as "
      "post-deployment smoke tests, and defects surfaced on a laptop rather than in the cloud. Less "
      "successful was my initial treatment of dependency versions as a one-off choice: the first "
      "pip-audit run failed on published advisories in pinned Starlette and PyJWT versions, and the first "
      "Trivy scan reported fixable HIGH and CRITICAL vulnerabilities in an outdated NGINX base image. "
      "Neither was visible in functional tests."),
("h2", "11.4 Analysis"),
("p", "The most instructive defect was the stale-address problem. After the back-end containers were "
      "recreated, the gateway kept routing to their former IP addresses and every API call returned 404, "
      "although each container reported itself healthy. Diagnosing it required comparing container "
      "start times with the gateway's, and it revealed a general principle: health checks prove that a "
      "component is alive, not that the path to it is correct. This is precisely why the pipeline ends "
      "with smoke tests through the real entry point, and it gave practical meaning to the claim of "
      "Waseem et al. (2020) that microservices move complexity into the network and operations. "
      "Similarly, the scan failures showed that supply-chain security is continuous: an image that was "
      "clean last month is not clean today, so scheduled rebuilds matter as much as the scan itself."),
("p", "I also learned that cloud features constrain one another. I had planned to use blue/green "
      "deployment, but reading the AWS documentation showed that alarm-based rollback is supported only "
      "with the rolling controller, which led me to argue for rolling updates with full capacity "
      "retention. Teamwork lessons were similar: the Terraform-versus-Jenkins conflict over task "
      "definitions was solved not by either tool but by agreeing who owns which attribute. [CONFIRM: "
      "describe how this was actually discussed and how communication, stand-ups and time pressure worked "
      "in your group.]"),
("h2", "11.5 Conclusion and limitations"),
("p", "My approach favoured automation breadth over operational depth. The pipeline is complete as code, "
      "but at the time of writing it has been exercised locally rather than on a live Jenkins server and "
      "AWS account, so its timing, permissions and rollback behaviour are not yet proven. I would also "
      "have introduced versioned database migrations earlier instead of accepting start-up schema "
      "creation. [CONFIRM: add any personal time-management issues.]"),
("h2", "11.6 Action plan"),
("ul", ["Run the cloud tests in Table 11 before the demonstration and record real timings for deployment and rollback.",
        "Introduce Alembic migrations with an expand-and-contract checklist in the pull-request template.",
        "Add a weekly scheduled pipeline run so images are rebuilt and re-scanned even without code changes.",
        "In future projects, agree tool ownership boundaries (for example Terraform versus pipeline) in the first sprint.",
        "Develop my AWS networking knowledge through a structured course before the next cloud project."]),
]

CONCLUSION = [
("h1", "12. Conclusion and Future Scope"),
("p", "This report has presented a Campus Appointment Scheduling Platform built as three FastAPI "
      "microservices and a web frontend, with a Jenkins pipeline that tests, scans, builds and deploys only "
      "the services that change, rolling updates that retain full capacity, layered rollback and "
      "CloudWatch monitoring. Against LO1, the solution is planned, constructed and implemented as code; "
      "against LO2, deployment, data, rollback and security strategies were compared and their residual "
      "risks stated; against LO3, each tool was evaluated against credible alternatives."),
("p", "The evidence must be read precisely. The application, containers, unit and integration tests, "
      "static analysis, dependency and image scanning, and Terraform validation have been implemented and "
      "executed locally. The Jenkins run, ECR push, ECS deployment, ALB health checks, CloudWatch alarms "
      "and rollback are implemented as code but await execution and screenshots. The design is therefore "
      "credible and testable, but it is not yet proven in AWS."),
("p", "Future work, in priority order, is to: execute and evidence the cloud tests; add HTTPS with an AWS "
      "Certificate Manager certificate; replace the shared JWT key with asymmetric keys or Amazon Cognito; "
      "introduce versioned migrations; add an SQS queue between booking and notification; enable RDS "
      "Multi-AZ and per-AZ NAT gateways for production; add load tests and AWS X-Ray tracing; and "
      "evaluate blue/green or canary releases once traffic and metrics justify them. Additional services, "
      "such as calendar integration and e-mail delivery through Amazon SES, would test whether the "
      "selective pipeline scales as intended."),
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
