// =============================================================================
// Campus Appointments - CI/CD pipeline (Jenkins declarative pipeline)
//
// Feature branches / pull requests : CI only (lint, SAST, unit tests, build,
//                                    image scan, integration tests).
// main branch                      : CI + push to Amazon ECR + approval +
//                                    rolling deployment to ECS Fargate +
//                                    smoke tests + automatic rollback.
//
// Only services whose files changed are tested, scanned, pushed and deployed,
// so a change to the Notification Service never redeploys the User Service.
//
// Agent requirements: Docker, AWS CLI v2, jq, Trivy. AWS credentials come
// from the Jenkins EC2 instance profile (IAM role) - no static access keys.
// Required plugins: Pipeline, Git, Docker Pipeline, JUnit, Timestamper,
//                   Workspace Cleanup.
// =============================================================================

def ALL_SERVICES = ['user-service', 'booking-service', 'notification-service', 'frontend']
def changed = []          // services selected by scripts/changed_services.sh
def deployed = [:]        // service -> previous task definition ARN (for rollback)

pipeline {
    agent { label 'docker' }

    options {
        timestamps()
        disableConcurrentBuilds()                       // one deployment at a time
        buildDiscarder(logRotator(numToKeepStr: '30'))
        timeout(time: 60, unit: 'MINUTES')
    }

    parameters {
        booleanParam(name: 'FORCE_ALL_SERVICES', defaultValue: false,
                     description: 'Build/test/deploy every service, not only changed ones')
    }

    environment {
        AWS_REGION    = 'eu-west-2'
        ECS_CLUSTER   = 'campus-prod'
        // ECR_REGISTRY (e.g. 123456789012.dkr.ecr.eu-west-2.amazonaws.com) and
        // ALB_URL are set as global environment variables in Jenkins, not in Git.
        COMPOSE_PROJECT_NAME = "campus-ci-${env.BUILD_NUMBER}"   // build isolation
    }

    stages {
        stage('Checkout & version') {
            steps {
                checkout scm
                script {
                    env.GIT_SHA = sh(returnStdout: true, script: 'git rev-parse --short=12 HEAD').trim()
                    currentBuild.displayName = "#${env.BUILD_NUMBER} ${env.GIT_SHA}"
                }
            }
        }

        stage('Detect changed services') {
            steps {
                script {
                    def base = params.FORCE_ALL_SERVICES ? '' : (env.GIT_PREVIOUS_SUCCESSFUL_COMMIT ?: '')
                    def out = sh(returnStdout: true, script: "scripts/changed_services.sh '${base}'").trim()
                    changed = out ? out.split('\\s+') as List : []
                    echo "Services selected for this build: ${changed ?: 'none'}"
                }
            }
        }

        stage('Lint, SAST & unit tests') {
            when { expression { changed } }
            steps {
                script {
                    // One parallel branch per changed service; each runs in its own
                    // throw-away container, so dependencies never leak between services.
                    parallel changed.collectEntries { svc -> [(svc): {
                        if (svc == 'frontend') {
                            sh "docker run --rm -v \$PWD/frontend/nginx.conf:/etc/nginx/conf.d/default.conf:ro nginxinc/nginx-unprivileged:1.29-alpine nginx -t"
                            return
                        }
                        docker.image('python:3.12-slim').inside('-u root') {
                            dir("services/${svc}") {
                                sh '''
                                    pip install --quiet --no-cache-dir -r requirements-dev.txt pip-audit
                                    ruff check --config ../../ruff.toml .
                                    bandit -q -r app -ll
                                    pip-audit -r requirements.txt
                                    python -m pytest --junitxml=reports/junit.xml \
                                        --cov=app --cov-report=xml:reports/coverage.xml \
                                        --cov-fail-under=80
                                '''
                            }
                        }
                    }] }
                }
            }
            post { always { junit allowEmptyResults: true, testResults: 'services/*/reports/junit.xml' } }
        }

        stage('Build images') {
            when { expression { changed } }
            steps {
                // The whole stack is built (Docker layer caching makes unchanged
                // services almost free) because the integration tests need it;
                // only changed services are later scanned, pushed and deployed.
                sh "APP_VERSION=${env.GIT_SHA} docker compose build"
            }
        }

        stage('Image vulnerability scan') {
            when { expression { changed } }
            steps {
                script {
                    changed.each { svc ->
                        // Fail the build on fixable HIGH/CRITICAL CVEs.
                        sh "trivy image --exit-code 1 --severity HIGH,CRITICAL --ignore-unfixed " +
                           "--format table campus/${svc}:${env.GIT_SHA}"
                    }
                }
            }
        }

        stage('Integration tests') {
            when { expression { changed } }
            steps {
                sh """
                    APP_VERSION=${env.GIT_SHA} docker compose up -d --wait
                    docker run --rm --network ${env.COMPOSE_PROJECT_NAME}_default \
                        -v \$PWD/tests:/tests -v \$PWD/pytest.ini:/pytest.ini:ro -w / \
                        -e BASE_URL=http://gateway:8080 \
                        -e EXPECTED_VERSION=${env.GIT_SHA} python:3.12-slim \
                        sh -c 'pip install --quiet pytest httpx && python -m pytest -c /pytest.ini /tests/integration --junitxml=/tests/integration-junit.xml'
                """
            }
            post {
                always {
                    junit allowEmptyResults: true, testResults: 'tests/integration-junit.xml'
                    sh 'docker compose logs --no-color > compose-logs.txt || true'
                    archiveArtifacts artifacts: 'compose-logs.txt', allowEmptyArchive: true
                    sh 'docker compose down -v --remove-orphans || true'
                }
            }
        }

        stage('Push to Amazon ECR') {
            when { allOf { branch 'main'; expression { changed } } }
            steps {
                sh 'aws ecr get-login-password --region $AWS_REGION | docker login --username AWS --password-stdin $ECR_REGISTRY'
                script {
                    changed.each { svc ->
                        // Tags are the immutable Git SHA; the ECR repositories reject
                        // overwrites, so a tag always identifies exactly one build.
                        sh "docker tag campus/${svc}:${env.GIT_SHA} \$ECR_REGISTRY/campus/${svc}:${env.GIT_SHA}"
                        sh "docker push \$ECR_REGISTRY/campus/${svc}:${env.GIT_SHA}"
                    }
                }
            }
        }

        stage('Approve production deployment') {
            when { allOf { branch 'main'; expression { changed } } }
            steps {
                timeout(time: 30, unit: 'MINUTES') {
                    input message: "Deploy ${changed} at ${env.GIT_SHA} to production?", ok: 'Deploy'
                }
            }
        }

        stage('Deploy to ECS (rolling)') {
            when { allOf { branch 'main'; expression { changed } } }
            steps {
                script {
                    // Back-end services first, frontend last, one at a time, so that a
                    // failure stops the release before later services are touched.
                    (ALL_SERVICES.findAll { it in changed }).each { svc ->
                        def prev = sh(returnStdout: true,
                            script: "scripts/deploy_service.sh ${svc} ${env.GIT_SHA}").trim().readLines().last()
                        deployed[svc] = prev
                    }
                }
            }
        }

        stage('Post-deployment smoke tests') {
            when { allOf { branch 'main'; expression { changed } } }
            steps {
                sh """
                    docker run --rm -v \$PWD/tests:/tests -v \$PWD/pytest.ini:/pytest.ini:ro -w / \
                        -e BASE_URL=\$ALB_URL python:3.12-slim \
                        sh -c 'pip install --quiet pytest httpx && python -m pytest -c /pytest.ini -m smoke /tests/integration'
                """
            }
        }
    }

    post {
        failure {
            script {
                // Pipeline-level rollback: anything deployed in this run goes back to
                // the task definition that was serving traffic before the run started.
                // (ECS also rolls back on its own via the circuit breaker / alarms.)
                deployed.each { svc, prevTaskDef ->
                    sh "scripts/rollback_service.sh ${svc} ${prevTaskDef} || true"
                }
            }
            echo 'Build failed - see stage logs. Team notified via the Jenkins e-mail/Slack integration.'
        }
        always {
            sh 'docker compose down -v --remove-orphans || true'
            cleanWs()
        }
    }
}
