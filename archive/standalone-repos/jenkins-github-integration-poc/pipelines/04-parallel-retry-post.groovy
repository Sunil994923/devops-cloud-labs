// 04 - Parallel stages, retry, timeout and post conditions.
//
// Learn: speed up pipelines with parallel, handle flaky steps, react to results.
pipeline {
    agent any
    options { timestamps() }

    stages {
        stage('Quality checks') {
            parallel {                                   // these branches run at the same time
                stage('Lint')      { steps { sh 'sleep 3 && echo lint ok' } }
                stage('Unit tests') { steps { sh 'sleep 5 && echo tests ok' } }
                stage('Security')  { steps { sh 'sleep 2 && echo scan ok' } }
            }
        }
        stage('Flaky download') {
            steps {
                retry(3) {                               // re-run up to 3 times on failure
                    // A first line starting with #! picks the interpreter ($RANDOM needs bash, not sh/dash)
                    sh '''#!/bin/bash
                        if [ $((RANDOM % 2)) -eq 0 ]; then echo "simulated network error"; exit 1; fi
                        echo "download ok"
                    '''
                }
            }
        }
        stage('Bounded wait') {
            steps {
                timeout(time: 30, unit: 'SECONDS') {     // fail instead of hanging forever
                    sh 'sleep 2 && echo done waiting'
                }
            }
        }
    }

    post {                                               // runs after all stages
        always   { echo "Result: ${currentBuild.currentResult}, duration: ${currentBuild.durationString}" }
        success  { echo 'Notify: build is green' }
        unstable { echo 'Notify: tests failed (UNSTABLE)' }
        failure  { echo 'Notify: build is red - page the team / send email / Slack' }
        changed  { echo 'Result changed compared to the previous build' }
    }
}
