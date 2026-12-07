// 01 - Hello World: the smallest useful Declarative Pipeline.
// Jenkins: New Item -> "01-hello-world" -> Pipeline -> paste into "Pipeline script" -> Build Now
//
// Learn: pipeline / agent / stages / stage / steps, echo vs sh, built-in env variables.
pipeline {
    agent any
    stages {
        stage('Greet') {
            steps {
                echo 'Hello from Jenkins!'          // Jenkins step: printed by Jenkins itself
                sh 'echo "Hello from the shell on $(hostname)"'   // runs a shell command on the executor
            }
        }
        stage('Built-in variables') {
            steps {
                echo "Job: ${env.JOB_NAME}, build #${env.BUILD_NUMBER}"
                echo "Build URL: ${env.BUILD_URL}"
                echo "Workspace: ${env.WORKSPACE}"
                sh 'printenv | sort | grep -E "^(BUILD|JOB|JENKINS|NODE|WORKSPACE)"'
            }
        }
        stage('Tools available') {
            steps {
                sh 'python3 --version && docker --version && git --version'
            }
        }
    }
}
