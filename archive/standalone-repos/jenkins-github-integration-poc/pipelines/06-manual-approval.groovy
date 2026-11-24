// 06 - Manual approval gate before "production".
//
// Learn: input step, who can approve, timeouts on approvals, milestone-style promotion.
pipeline {
    agent none                                    // don't hold an executor while waiting for a human

    stages {
        stage('Build & test') {
            agent any
            steps { echo 'Build and tests passed' }
        }
        stage('Deploy to QA') {
            agent any
            steps { echo 'Deployed to QA' }
        }
        stage('Approve production') {
            steps {
                timeout(time: 15, unit: 'MINUTES') {   // auto-abort if nobody answers
                    input message: 'Deploy to PRODUCTION?',
                          ok: 'Deploy',
                          submitter: 'admin',             // only these users may approve
                          parameters: [string(name: 'REASON', defaultValue: 'Release 1.0',
                                              description: 'Change reason')]
                }
            }
        }
        stage('Deploy to PROD') {
            agent any
            steps { echo 'Deployed to PROD' }
        }
    }
}
