pipeline {
    agent any

    environment {
        // Répertoire de travail Python
        PYTHONPATH = "${WORKSPACE}"
        // Nom du projet SonarQube
        SONAR_PROJECT_KEY = "boutique-produits"
    }

    stages {

        // ─── Étape 1 : Installation des dépendances ────────────────────────
        stage('Install dependencies') {
            steps {
                echo '📦 Installation des dépendances Python...'
                sh '''
                    python3 -m pip install --upgrade pip
                    pip install -r requirements.txt
                '''
            }
        }

        // ─── Étape 2 : Lint (vérification du style de code) ───────────────
        stage('Lint') {
            steps {
                echo '🔍 Vérification du style de code avec flake8...'
                sh '''
                    pip install flake8
                    flake8 app/ tests/ --max-line-length=120 --ignore=E501,W503 || true
                '''
            }
        }

        // ─── Étape 3 : Exécution des tests pytest ─────────────────────────
        stage('Run tests') {
            steps {
                echo '🧪 Exécution des tests automatisés avec pytest...'
                sh '''
                    pytest tests/ \
                        --verbose \
                        --tb=short \
                        --junitxml=reports/junit.xml \
                        -v
                '''
            }
            post {
                always {
                    junit 'reports/junit.xml'
                }
            }
        }

        // ─── Étape 4 : Rapport de couverture de code ──────────────────────
        stage('Coverage') {
            steps {
                echo '📊 Mesure de la couverture de code avec coverage.py...'
                sh '''
                    mkdir -p reports
                    coverage run -m pytest tests/
                    coverage report --fail-under=80
                    coverage xml -o reports/coverage.xml
                    coverage html -d reports/htmlcov
                '''
            }
            post {
                always {
                    publishHTML(target: [
                        allowMissing: false,
                        alwaysLinkToLastBuild: true,
                        keepAll: true,
                        reportDir: 'reports/htmlcov',
                        reportFiles: 'index.html',
                        reportName: 'Coverage Report'
                    ])
                }
            }
        }

        // ─── Étape 5 : Analyse de la complexité cyclomatique (radon) ──────
        stage('Code complexity') {
            steps {
                echo '🔢 Analyse de la complexité cyclomatique avec radon...'
                sh '''
                    pip install radon
                    echo "=== Complexité cyclomatique (Radon CC) ==="
                    radon cc app/ -s -a

                    echo ""
                    echo "=== Indice de maintenabilité (Radon MI) ==="
                    radon mi app/ -s

                    echo ""
                    echo "=== Métriques brutes (Radon RAW) ==="
                    radon raw app/ -s
                '''
            }
        }

        // ─── Étape 6 : Analyse SonarQube ──────────────────────────────────
        stage('SonarQube analysis') {
            steps {
                echo '🔬 Analyse qualité avec SonarQube...'
                withSonarQubeEnv('SonarQube') {
                    sh '''
                        sonar-scanner \
                            -Dsonar.projectKey=${SONAR_PROJECT_KEY} \
                            -Dsonar.sources=app \
                            -Dsonar.tests=tests \
                            -Dsonar.python.coverage.reportPaths=reports/coverage.xml \
                            -Dsonar.python.xunit.reportPath=reports/junit.xml
                    '''
                }
            }
        }

        // ─── Étape 7 : Quality Gate SonarQube ─────────────────────────────
        stage('Quality Gate') {
            steps {
                echo '🚦 Vérification de la Quality Gate SonarQube...'
                timeout(time: 5, unit: 'MINUTES') {
                    waitForQualityGate abortPipeline: true
                }
            }
        }

    }

    post {
        success {
            echo '✅ Pipeline terminé avec succès !'
        }
        failure {
            echo '❌ Le pipeline a échoué. Veuillez consulter les logs.'
        }
        always {
            echo '📁 Archivage des rapports...'
            archiveArtifacts artifacts: 'reports/**/*', allowEmptyArchive: true
            cleanWs()
        }
    }
}
