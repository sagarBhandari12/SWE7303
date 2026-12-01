// =============================================================================
// Campus Appointments - CI/CD pipeline (Jenkins declarative pipeline)
//
// Every branch            : CI (change detection, lint, SAST, dependency audit,
//                           unit tests + coverage gate, image build, Trivy scan,
//                           full-stack integration tests).
// main + DEPLOY_ENABLED   : push to Amazon ECR, approval, rolling deployment to
//                           ECS Fargate, smoke tests, automatic rollback.
//
// Only services whose files changed are tested, scanned, pushed and deployed,
// so a change to the Notification Service never redeploys the User Service.
//
// Agent requirements: Docker CLI + Compose plugin; AWS CLI v2 and jq for the
// deploy stages. AWS credentials come from an IAM role (EC2 instance profile)
// or Jenkins credentials - never from this file.
// Plugins: Pipeline, Git, Docker Pipeline, JUnit, Timestamper, Workspace Cleanup.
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
        ECS_CLUSTER = 'campus-prod'
        // AWS_REGION, DEPLOY_ENABLED, ECR_REGISTRY and ALB_URL are global
        // Jenkins environment variables (jenkins/local/casc.yaml), not in Git.
        COMPOSE_PROJECT_NAME = "campus-ci-${env.BUILD_NUMBER}"   // build isolation
        COMPOSE_FILE = 'docker-compose.yml:docker-compose.ci.yml' // no host ports in CI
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
                    if (!base && !params.FORCE_ALL_SERVICES && env.BRANCH_NAME != 'main') {
                        // First build of a feature branch: compare with where it left main,
                        // otherwise every service would be rebuilt unnecessarily.
                        base = sh(returnStdout: true, script: '''
                            git fetch -q --no-tags origin +refs/heads/main:refs/remotes/origin/main &&
                            git merge-base HEAD origin/main || true''').trim()
                    }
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
                    def branches = changed.collectEntries { svc -> [(svc): {
                        if (svc == 'frontend') {
                            sh 'docker run --rm -v "$WORKSPACE/frontend/nginx.conf:/etc/nginx/conf.d/default.conf:ro" nginxinc/nginx-unprivileged:1.29-alpine nginx -t'
                            return
                        }
                        docker.image('python:3.12-slim').inside('-u root') {
                            dir("services/${svc}") {
                                sh '''
                                    pip install --quiet --no-cache-dir --root-user-action=ignore -r requirements-dev.txt pip-audit
                                    ruff check --config ../../ruff.toml .
                                    bandit -q -r app -ll
                                    pip-audit -r requirements.txt
                                    python -m pytest -p no:cacheprovider --junitxml=reports/junit.xml \
                                        --cov=app --cov-report=term --cov-report=xml:reports/coverage.xml \
                                        --cov-fail-under=80
                                '''
                            }
                        }
                    }] }
                    // Deploy/rollback script logic is tested on every build against a
                    // stub AWS CLI (tests/scripts/fake_aws.py) - no AWS access needed.
                    branches['deploy-scripts'] = {
                        docker.image('python:3.12-slim').inside('-u root') {
                            sh '''
                                apt-get update -qq && apt-get install -y -qq jq git >/dev/null
                                pip install --quiet --root-user-action=ignore pytest
                                git config --global --add safe.directory '*'
                                python -m pytest -p no:cacheprovider tests/scripts --junitxml=tests/scripts-junit.xml
                            '''
                        }
                    }
                    parallel branches
                }
            }
            post { always { junit allowEmptyResults: true, testResults: 'services/*/reports/junit.xml,tests/scripts-junit.xml' } }
        }

        stage('Build images') {
            when { expression { changed } }
            steps {
                // The whole stack is built (Docker layer caching makes unchanged
                // services almost free) because the integration tests need it;
                // only changed services are later scanned, pushed and deployed.
                // --pull refreshes base images; the daily SECURITY_PATCH_DATE forces the
                // OS-upgrade layer to rebuild instead of reusing a stale cached one.
                sh 'APP_VERSION=$GIT_SHA SECURITY_PATCH_DATE=$(date +%F) docker compose build --pull'
            }
        }

        stage('Image vulnerability scan') {
            when { expression { changed } }
            steps {
                script {
                    changed.each { svc ->
                        // Fail the build on fixable HIGH/CRITICAL CVEs.
                        sh "docker run --rm -v /var/run/docker.sock:/var/run/docker.sock " +
                           "-v trivy-cache:/root/.cache aquasec/trivy:0.58.1 image --quiet " +
                           "--exit-code 1 --severity HIGH,CRITICAL --ignore-unfixed campus/${svc}:${env.GIT_SHA}"
                    }
                }
            }
        }

        stage('Integration tests') {
            when { expression { changed } }
            steps {
                sh '''
                    APP_VERSION=$GIT_SHA docker compose up -d --wait
                    docker run --rm --network "${COMPOSE_PROJECT_NAME}_default" \
                        -v "$WORKSPACE/tests:/tests" -v "$WORKSPACE/pytest.ini:/pytest.ini:ro" -w / \
                        -e BASE_URL=http://gateway:8080 -e EXPECTED_VERSION=$GIT_SHA python:3.12-slim \
                        sh -c 'pip install --quiet --root-user-action=ignore pytest httpx && python -m pytest -p no:cacheprovider -c /pytest.ini /tests/integration -v --junitxml=/tests/integration-junit.xml'
                '''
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
            when { allOf { branch 'main'; environment name: 'DEPLOY_ENABLED', value: 'true'; expression { changed } } }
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
            when { allOf { branch 'main'; environment name: 'DEPLOY_ENABLED', value: 'true'; expression { changed } } }
            steps {
                timeout(time: 30, unit: 'MINUTES') {
                    input message: "Deploy ${changed} at ${env.GIT_SHA} to production?", ok: 'Deploy'
                }
            }
        }

        stage('Deploy to ECS (rolling)') {
            when { allOf { branch 'main'; environment name: 'DEPLOY_ENABLED', value: 'true'; expression { changed } } }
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
            when { allOf { branch 'main'; environment name: 'DEPLOY_ENABLED', value: 'true'; expression { changed } } }
            steps {
                sh '''
                    docker run --rm -v "$WORKSPACE/tests:/tests" -v "$WORKSPACE/pytest.ini:/pytest.ini:ro" -w / \
                        -e BASE_URL=$ALB_URL python:3.12-slim \
                        sh -c 'pip install --quiet --root-user-action=ignore pytest httpx && python -m pytest -p no:cacheprovider -c /pytest.ini -m smoke /tests/integration'
                '''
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
            echo 'Build failed - see stage logs.'
        }
        success {
            echo "Build ${env.GIT_SHA} passed for: ${changed}. Deploy stages ran: ${env.BRANCH_NAME == 'main' && env.DEPLOY_ENABLED == 'true'}"
        }
        always {
            sh 'docker compose down -v --remove-orphans || true'
        }
        cleanup {
            // cleanup runs AFTER failure{}; in build #15 cleanWs() sat in always{},
            // which runs first, so the rollback scripts were already deleted.
            cleanWs()
        }
    }
}
