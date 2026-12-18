pipeline {
    agent { label 'fa23-bse-038-linux' }
    options { skipDefaultCheckout(true); disableConcurrentBuilds() }
    triggers { pollSCM('* * * * *') }
    stages {
        stage('Checkout') {
            steps {
                deleteDir()
                script {
                    def revision = checkout scm
                    env.GIT_URL = revision.GIT_URL
                    env.GIT_BRANCH = revision.GIT_BRANCH
                    env.GIT_COMMIT = revision.GIT_COMMIT
                }
                sh 'git log -1 --oneline'
            }
        }
        stage('Environment Check') {
            steps { echo "Job ${env.JOB_NAME} #${env.BUILD_NUMBER} on ${env.NODE_NAME} in ${env.WORKSPACE}" }
        }
        stage('Install Dependencies') {
            steps {
                sh 'python3 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt'
            }
        }
        stage('Test') {
            steps {
                catchError(buildResult: 'FAILURE', stageResult: 'FAILURE') {
                    sh 'RESULT_FILE=results.json .venv/bin/python run_tests.py'
                }
            }
        }
        stage('Generate Report') {
            steps { sh 'python3 -m json.tool results.json ci-report.json && cat ci-report.json' }
        }
        stage('Archive Artifacts') {
            steps {
                catchError(buildResult: 'FAILURE', stageResult: 'FAILURE') {
                    archiveArtifacts artifacts: 'ci-report.json,results.json', fingerprint: true
                }
            }
        }
        stage('Send Report') {
            steps {
                retry(3) {
                    sh 'curl --fail --max-time 15 -H "Content-Type: application/json" --data-binary @ci-report.json http://host.docker.internal:5001/report'
                }
            }
        }
    }
}
