pipeline {
    agent any

    options {
        skipDefaultCheckout(true)
        disableConcurrentBuilds()
    }

    triggers { githubPush() }

    stages {
        stage('Code Linting') {
            steps {
                checkout scm
                sh '''
                    rm -rf reports
                    mkdir -p reports
                    python3 -m venv venv
                    venv/bin/pip install -q flake8
                    venv/bin/flake8 app tests --max-line-length=100 --tee --output-file=reports/flake8.txt
                '''
            }
        }

        stage('Code Build') {
            steps {
                sh '''
                    venv/bin/pip install -q -r app/requirements.txt
                    venv/bin/python -m compileall -q app
                '''
            }
        }

        stage('Containerized Deployment') {
            steps {
                script {
                    docker.build('notes-app:latest', 'app')
                }
                sh '''
                    docker compose up -d
                    curl --fail --retry 10 --retry-delay 3 --retry-all-errors http://localhost:5000/health
                    docker ps
                '''
            }
        }

        stage('Selenium Testing') {
            steps {
                script {
                    docker.build('notes-tests:latest', 'tests')
                }
                sh '''
                    docker run --rm --network notes-net \
                        -e APP_URL=http://notes-web:5000 \
                        -v "$WORKSPACE/reports:/reports" \
                        notes-tests:latest
                '''
            }
        }
    }

    post {
        always {
            junit testResults: 'reports/report.xml', allowEmptyResults: true
            archiveArtifacts artifacts: 'reports/*', allowEmptyArchive: true
            emailext(
                to: 'hibazahoor24@gmail.com',
                subject: "${env.JOB_NAME} #${env.BUILD_NUMBER}: ${currentBuild.currentResult}",
                body: "Build number: ${env.BUILD_NUMBER}\nStatus: ${currentBuild.currentResult}\nURL: ${env.BUILD_URL}",
                attachmentsPattern: 'reports/report.xml'
            )
        }
    }
}
