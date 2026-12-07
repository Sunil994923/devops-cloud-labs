// 03 - Agents, labels, stash/unstash.
// Requires the inbound agent from docs/03 (label "python").
//
// Learn: agent none + per-stage agents, labels, moving files between executors with stash.
pipeline {
    agent none                                   // no global executor - each stage chooses

    stages {
        stage('Build on the agent') {
            agent { label 'python' }             // any node carrying the label "python"
            steps {
                sh 'echo "Running on $NODE_NAME ($(hostname))"'
                sh 'mkdir -p out && python3 -c "print(\'artifact built on agent\')" > out/result.txt'
                stash name: 'build-output', includes: 'out/**'     // save files for later stages
            }
        }
        stage('Publish on the controller') {
            agent { label 'built-in' }           // the controller's own executors
            steps {
                unstash 'build-output'
                sh 'echo "Running on $NODE_NAME" && cat out/result.txt'
                archiveArtifacts artifacts: 'out/result.txt', fingerprint: true
            }
        }
    }
}
