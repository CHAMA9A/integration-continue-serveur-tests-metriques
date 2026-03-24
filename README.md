# 🛒 Boutique en ligne — API Produits

Projet DevOps de TP — Application Python complète de gestion de produits pour une boutique en ligne.

---

## 📋 Description du projet

Ce projet met en place une application web complète avec :

| Composant | Technologie | Description |
|-----------|-------------|-------------|
| **Backend** | FastAPI | API REST CRUD pour gérer les produits |
| **Frontend** | Streamlit | Interface web simple pour l'utilisateur |
| **Tests** | pytest | Tests unitaires et tests d'intégration API |
| **Couverture** | coverage.py | Mesure de la couverture de code (objectif ≥ 80 %) |
| **Complexité** | radon | Analyse de la complexité cyclomatique |
| **Qualité** | SonarQube | Analyse statique : bugs, code smells, sécurité |
| **CI/CD** | Jenkins | Pipeline d'intégration continue automatisé |
| **Conteneurs** | Docker / Docker Compose | Orchestration de tous les services |

### Modèle de données — Produit

```
id              int     Identifiant unique (auto-incrémenté)
nom             str     Nom du produit
description     str     Description détaillée
prix            float   Prix (doit être > 0)
quantite_stock  int     Quantité en stock (doit être >= 0)
```

---

## 🗂️ Structure du projet

```
boutique-produits/
│
├── app/                        # Code source du backend
│   ├── __init__.py
│   ├── main.py                 # Application FastAPI + endpoints
│   ├── models.py               # Modèles Pydantic
│   └── crud.py                 # Opérations CRUD (stockage en mémoire)
│
├── frontend/
│   └── app.py                  # Interface Streamlit
│
├── tests/
│   ├── __init__.py
│   └── test_products.py        # Tests unitaires + tests d'intégration API
│
├── reports/                    # Générés automatiquement
│   ├── junit.xml               # Rapport de tests (pytest)
│   ├── coverage.xml            # Rapport de couverture (coverage.py)
│   └── htmlcov/                # Rapport HTML de couverture
│
├── Jenkinsfile                 # Pipeline CI/CD Jenkins
├── sonar-project.properties    # Configuration SonarQube
├── docker-compose.yml          # Orchestration Docker
├── Dockerfile.backend          # Image Docker du backend
├── Dockerfile.frontend         # Image Docker du frontend
├── requirements.txt            # Dépendances Python
└── README.md                   # Ce fichier
```

---

## ⚙️ Installation

### Prérequis

- Python 3.11+
- pip
- (Optionnel) Docker & Docker Compose

### Installation des dépendances

```bash
# Cloner le projet
git clone https://github.com/<votre-username>/boutique-produits.git
cd boutique-produits

# Créer un environnement virtuel (recommandé)
python3 -m venv venv
source venv/bin/activate        # Linux / macOS
# .\venv\Scripts\activate       # Windows

# Installer les dépendances
pip install -r requirements.txt
```

---

## 🚀 Lancement du backend

```bash
# Depuis la racine du projet
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

L'API sera accessible à : **http://localhost:8000**

Documentation interactive Swagger UI : **http://localhost:8000/docs**

Documentation ReDoc : **http://localhost:8000/redoc**

### Endpoints disponibles

| Méthode | URL | Description |
|---------|-----|-------------|
| `GET` | `/` | Health check |
| `POST` | `/products` | Créer un produit |
| `GET` | `/products` | Lister tous les produits |
| `GET` | `/products/{id}` | Obtenir un produit par ID |
| `PUT` | `/products/{id}` | Modifier un produit |
| `DELETE` | `/products/{id}` | Supprimer un produit |

---

## 🖥️ Lancement du frontend

> Le backend doit être lancé avant le frontend.

```bash
# Depuis la racine du projet
streamlit run frontend/app.py
```

L'interface sera accessible à : **http://localhost:8501**

### Fonctionnalités de l'interface

- **📋 Liste des produits** — Voir tous les produits avec leurs détails
- **➕ Ajouter un produit** — Formulaire de création
- **✏️ Modifier un produit** — Mise à jour d'un produit existant
- **🗑️ Supprimer un produit** — Suppression avec confirmation

---

## 🧪 Exécution des tests

```bash
# Lancer tous les tests
pytest tests/ -v

# Avec rapport de couverture dans le terminal
pytest tests/ -v --cov=app --cov-report=term-missing

# Générer le rapport HTML de couverture
coverage run -m pytest tests/
coverage html -d reports/htmlcov
# Ouvrir reports/htmlcov/index.html dans un navigateur

# Générer le rapport XML (pour SonarQube / Jenkins)
coverage xml -o reports/coverage.xml

# Vérifier que la couverture est >= 80 %
coverage report --fail-under=80
```

### Analyse de la complexité avec radon

```bash
# Complexité cyclomatique (CC)
radon cc app/ -s -a

# Indice de maintenabilité (MI)
radon mi app/ -s

# Métriques brutes (lignes de code, etc.)
radon raw app/ -s
```

---

## 🔄 Pipeline CI — Jenkins

### Structure du pipeline (`Jenkinsfile`)

```
Install dependencies  →  Lint  →  Run tests  →  Coverage  →  Code complexity  →  SonarQube analysis  →  Quality Gate
```

| Étape | Outil | Description |
|-------|-------|-------------|
| **Install dependencies** | pip | Installe toutes les dépendances Python |
| **Lint** | flake8 | Vérifie le style et la syntaxe du code |
| **Run tests** | pytest | Exécute les tests et génère `reports/junit.xml` |
| **Coverage** | coverage.py | Mesure la couverture (échec si < 80 %) + génère `reports/coverage.xml` |
| **Code complexity** | radon | Analyse CC, MI et métriques brutes |
| **SonarQube analysis** | sonar-scanner | Envoie les résultats à SonarQube |
| **Quality Gate** | SonarQube | Bloque le pipeline si la qualité est insuffisante |

### Configuration Jenkins

1. Installer Jenkins (voir Docker Compose ci-dessous)
2. Installer les plugins : **Pipeline**, **SonarQube Scanner**, **HTML Publisher**
3. Configurer le serveur SonarQube dans **Manage Jenkins → Configure System**
4. Créer un nouveau pipeline en pointant sur ce dépôt GitHub
5. Le `Jenkinsfile` sera détecté automatiquement

---

## 🔬 Analyse SonarQube

### Configuration (`sonar-project.properties`)

```properties
sonar.projectKey=boutique-produits
sonar.sources=app
sonar.tests=tests
sonar.python.coverage.reportPaths=reports/coverage.xml
sonar.python.xunit.reportPath=reports/junit.xml
```

### Métriques analysées par SonarQube

| Métrique | Description |
|----------|-------------|
| **Bugs** | Erreurs potentielles dans le code |
| **Vulnerabilities** | Failles de sécurité |
| **Code Smells** | Mauvaises pratiques / dette technique |
| **Coverage** | Pourcentage de code couvert par les tests |
| **Complexity** | Complexité cyclomatique |
| **Duplications** | Taux de duplication du code |

### Lancement manuel de l'analyse SonarQube

```bash
# Prérequis : sonar-scanner installé et SonarQube en cours d'exécution sur localhost:9000
sonar-scanner \
  -Dsonar.host.url=http://localhost:9000 \
  -Dsonar.login=<votre-token>
```

---

## 🐳 Lancement avec Docker Compose

```bash
# Démarrer tous les services (backend, frontend, SonarQube, Jenkins)
docker-compose up -d

# Vérifier l'état des services
docker-compose ps

# Voir les logs du backend
docker-compose logs -f backend

# Arrêter tous les services
docker-compose down
```

### URLs des services Docker

| Service | URL |
|---------|-----|
| Backend API | http://localhost:8000 |
| Frontend Streamlit | http://localhost:8501 |
| SonarQube | http://localhost:9000 |
| Jenkins | http://localhost:8080 |

---

## 📊 Exemple d'utilisation de l'API

```bash
# Créer un produit
curl -X POST http://localhost:8000/products \
  -H "Content-Type: application/json" \
  -d '{"nom": "T-shirt bleu", "description": "Coton 100%", "prix": 19.99, "quantite_stock": 50}'

# Lister tous les produits
curl http://localhost:8000/products

# Obtenir un produit par ID
curl http://localhost:8000/products/1

# Modifier un produit
curl -X PUT http://localhost:8000/products/1 \
  -H "Content-Type: application/json" \
  -d '{"prix": 24.99}'

# Supprimer un produit
curl -X DELETE http://localhost:8000/products/1
```

---

## 👥 Auteurs

Projet réalisé dans le cadre du TP DevOps — Intégration Continue.

Mohamed Ali JAMMAA