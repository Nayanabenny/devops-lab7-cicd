// Jenkins pipeline: Checkout -> Build -> Test -> Deploy -> Smoke test
pipeline {
  agent any
  environment {
    IMAGE   = "canteen-rush:${env.BUILD_NUMBER}"
    VERSION = "1.0.${env.BUILD_NUMBER}"
    APP_URL = "http://host.docker.internal:8090"   // host port of the staging container
  }
  options { timeout(time: 10, unit: 'MINUTES') }

  stages {
    stage('Checkout') {
      steps {
        checkout scm
        sh 'git log -1 --oneline'
      }
    }
    stage('Build') {
      steps {
        sh 'docker build --build-arg VERSION=$VERSION -t $IMAGE -t canteen-rush:latest app'
      }
    }
    stage('Test') {
      steps {
        sh 'python3 -m unittest discover -s tests -v'
      }
    }
    stage('Deploy') {
      steps {
        // replace the running staging container with the new image
        sh '''
          docker rm -f canteen-staging || true
          docker run -d --name canteen-staging -p 8090:8080 \
            -e TITLE="Canteen Rush (Jenkins)" $IMAGE
        '''
      }
    }
    stage('Smoke test') {
      steps {
        retry(5) {
          sleep 2
          sh 'curl -sf $APP_URL/healthz'
        }
        sh 'curl -s $APP_URL/api/info | grep "\\"version\\": \\"$VERSION\\""'
      }
    }
  }

  post {
    success { echo "Deployed ${env.IMAGE} to ${env.APP_URL}" }
    failure { echo 'Pipeline failed - staging keeps the previous container if Deploy did not run' }
  }
}
