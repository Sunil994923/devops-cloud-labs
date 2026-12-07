// 02 - Parameters, environment variables and conditions.
// First run: Jenkins reads the parameters block (the build may just register them).
// Then use "Build with Parameters".
//
// Learn: parameters, environment (global + per stage), when { }, string interpolation rules.
pipeline {
    agent any

    parameters {
        choice(name: 'TARGET_ENV', choices: ['dev', 'qa', 'prod'], description: 'Where to "deploy"')
        string(name: 'VERSION', defaultValue: '1.0.0', description: 'Version to deploy')
        booleanParam(name: 'RUN_TESTS', defaultValue: true, description: 'Run the test stage?')
    }

    environment {
        APP_NAME = 'jenkins-demo-app'            // available to every stage and shell step
        DEPLOY_ID = "${APP_NAME}-${params.VERSION}"
    }

    stages {
        stage('Show inputs') {
            steps {
                echo "Deploying ${params.VERSION} to ${params.TARGET_ENV}"
                // Groovy "double quotes" interpolate in Groovy; 'single quotes' pass $VAR to the shell.
                sh 'echo "Shell sees APP_NAME=$APP_NAME and DEPLOY_ID=$DEPLOY_ID"'
            }
        }
        stage('Test') {
            when { expression { params.RUN_TESTS } }
            steps { echo 'Running tests...' }
        }
        stage('Prod safety check') {
            when { expression { params.TARGET_ENV == 'prod' } }
            environment { CHANGE_TICKET = 'CHG-0001' }      // stage-scoped variable
            steps { echo "Prod deployment requires change ticket ${env.CHANGE_TICKET}" }
        }
        stage('Deploy') {
            steps { echo "Deployed ${env.DEPLOY_ID} to ${params.TARGET_ENV}" }
        }
    }
}
