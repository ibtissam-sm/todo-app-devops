pipeline {
    agent any

    environment {
        DOCKERHUB_REPO   = "assiaitrag/todo-app"
        IMAGE_TAG        = "${env.BUILD_NUMBER}"
        DOCKERHUB_CREDS  = credentials('dockerhub-creds') // configuré dans Jenkins > Credentials
        KUBECONFIG_CRED  = 'kubeconfig'                   // secret file credential
    }

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    stages {

        stage('Checkout') {
            steps {
                echo 'Clonage du dépôt Git...'
                checkout scm
            }
        }

        stage('Install & Unit Tests') {
            steps {
                dir('app') {
                    sh '''
                        python3 -m venv venv
                        . venv/bin/activate
                        pip install --upgrade pip
                        pip install -r requirements.txt
                        pytest -v --junitxml=test-results.xml
                    '''
                }
            }
            post {
                always {
                    junit 'app/test-results.xml'
                }
            }
        }

        stage('Build Docker Image') {
            steps {
                dir('app') {
                    sh "docker build -t ${DOCKERHUB_REPO}:${IMAGE_TAG} -t ${DOCKERHUB_REPO}:latest ."
                }
            }
        }

        stage('Push to DockerHub') {
            steps {
                sh '''
                    echo "$DOCKERHUB_CREDS_PSW" | docker login -u "$DOCKERHUB_CREDS_USR" --password-stdin
                    docker push ${DOCKERHUB_REPO}:${IMAGE_TAG}
                    docker push ${DOCKERHUB_REPO}:latest
                '''
            }
        }

        stage('Deploy to Kubernetes') {
            steps {
                withCredentials([file(credentialsId: "${KUBECONFIG_CRED}", variable: 'KUBECONFIG')]) {
                    sh '''
                        kubectl apply -f k8s/namespace.yaml
                        kubectl apply -f k8s/secret.yaml
                        kubectl apply -f k8s/postgres-pvc.yaml
                        kubectl apply -f k8s/postgres-deployment.yaml
                        kubectl apply -f k8s/deployment.yaml
                        kubectl apply -f k8s/service.yaml
                        kubectl set image deployment/todo-app todo-app=${DOCKERHUB_REPO}:${IMAGE_TAG} -n todo-app
                        kubectl rollout status deployment/todo-app -n todo-app
                    '''
                }
            }
        }
    }

    post {
        success {
            echo "✅ Pipeline terminé avec succès — image ${DOCKERHUB_REPO}:${IMAGE_TAG} déployée."
        }
        failure {
            echo "❌ Le pipeline a échoué. Consultez les logs ci-dessus."
        }
        always {
            sh 'docker logout || true'
        }
    }
}
