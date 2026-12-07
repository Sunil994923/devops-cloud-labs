// 05 - Using credentials safely.
// Create first (Manage Jenkins -> Credentials -> System -> Global -> Add Credentials):
//   * Kind "Secret text",               ID: demo-api-token, Secret: anything
//   * Kind "Username with password",    ID: github-pat (see docs/04)
//
// Learn: credentials() helper, withCredentials, automatic masking, what NOT to do.
pipeline {
    agent any

    environment {
        // For "Username with password" credentials() creates three variables:
        //   GITHUB = "user:password", GITHUB_USR = user, GITHUB_PSW = password
        GITHUB = credentials('github-pat')
    }

    stages {
        stage('credentials() helper') {
            steps {
                sh 'echo "GitHub user is $GITHUB_USR"'
                sh 'echo "Token is $GITHUB_PSW"'                     // printed as ****
                // Real use: call the GitHub API with the token (single quotes -> no Groovy interpolation)
                sh '''
                    curl -s -o /dev/null -w "GitHub API: HTTP %{http_code}\\n" \\
                      -H "Authorization: Bearer $GITHUB_PSW" https://api.github.com/user
                '''
            }
        }
        stage('withCredentials block') {
            steps {
                withCredentials([string(credentialsId: 'demo-api-token', variable: 'API_TOKEN')]) {
                    sh 'echo "Calling an API with token $API_TOKEN"'   // masked as ****
                    sh 'test -n "$API_TOKEN" && echo "token is set"'
                }
                // API_TOKEN no longer exists here
            }
        }
    }
}

// Anti-patterns (do NOT do this):
//   sh "echo ${GITHUB_PSW}"   -> Groovy interpolation puts the secret into the command line
//                                (Jenkins warns: "A secret was passed to sh using Groovy String interpolation")
//   writeFile text: GITHUB_PSW  -> secret ends up in the workspace
//   Hard-coding tokens in the Jenkinsfile -> stored in Git forever
