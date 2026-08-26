# Déploiement Automatisé d'une Application Web de Gestion des Tâches

Projet DevOps & Intégration Continue — Université Hassan 2, Faculté des sciences Aïn Chock,
Département Mathématiques & Informatique.

Application web de type "Trello minimaliste" (TODO list), déployée automatiquement via un
pipeline CI/CD Jenkins sur un cluster Kubernetes, avec une infrastructure provisionnée et
configurée par Ansible.

## 1. Architecture du projet

```
todo-app-devops/
├── README.md                 # Ce fichier
├── .gitignore
├── Vagrantfile                # Provisionne 2 VM locales (jenkins-vm, k8s-vm)
├── ansible/                   # Infrastructure as Code (configuration)
│   ├── inventory.ini
│   ├── playbook.yml
│   └── roles/
│       ├── common/            # Prérequis système, Git
│       ├── docker/            # Installation Docker
│       ├── kubernetes/        # Installation kubectl + Minikube (VM k8s)
│       ├── postgresql/        # Base de données PostgreSQL
│       └── nginx/             # Serveur web / reverse proxy
├── app/                        # Application Web (Flask)
│   ├── app.py
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── templates/index.html
│   ├── static/style.css
│   └── tests/test_app.py
├── Jenkinsfile                 # Pipeline CI/CD
└── k8s/                        # Manifests Kubernetes
    ├── namespace.yaml
    ├── secret.yaml
    ├── postgres-pvc.yaml
    ├── postgres-deployment.yaml
    ├── deployment.yaml
    └── service.yaml
```

## 2. Infrastructure as Code (Ansible)

Deux machines virtuelles sont provisionnées avec **Vagrant** (`Vagrantfile`) :

| VM | Rôle | IP (locale) |
|---|---|---|
| `jenkins-vm` | Serveur Jenkins (CI/CD) | 192.168.56.10 |
| `k8s-vm` | Cluster Kubernetes (Minikube) | 192.168.56.11 |

Vagrant délègue ensuite la configuration à **Ansible** (`ansible/playbook.yml`), organisé en rôles :

- **common** : mises à jour système, installation de Git et des prérequis
- **docker** : installation et configuration de Docker sur les deux VM
- **kubernetes** : installation de `kubectl` + Minikube (ou kubeadm) sur `k8s-vm`
- **postgresql** : installation et configuration de PostgreSQL (base de données de l'app)
- **nginx** : installation d'un reverse-proxy NGINX devant l'application

### Lancer le provisioning

```bash
vagrant up               # crée les 2 VM et lance automatiquement Ansible
# ou, si les VM existent déjà :
ansible-playbook -i ansible/inventory.ini ansible/playbook.yml
```

> Sur une plateforme cloud publique (AWS/Azure/GCP), remplacer le `Vagrantfile` par un
> équivalent Terraform (2 instances) et pointer `ansible/inventory.ini` vers leurs IP publiques ;
> les rôles Ansible restent identiques.

## 3. Application Web

Petite application **Python Flask** (TODO list minimaliste) dans `app/` :

- Ajouter / lister / cocher / supprimer des tâches
- Persistance en PostgreSQL (via `DATABASE_URL`, injecté par un `Secret` Kubernetes)
- Tests unitaires avec `pytest` (`app/tests/test_app.py`)

### Lancer en local

```bash
cd app
pip install -r requirements.txt
python app.py        # http://localhost:5000
```

### Construire l'image Docker

```bash
docker build -t <votre-dockerhub-user>/todo-app:latest ./app
docker run -p 5000:5000 <votre-dockerhub-user>/todo-app:latest
```

## 4. Pipeline CI/CD (Jenkins)

Le `Jenkinsfile` à la racine définit un pipeline déclaratif avec les étapes suivantes :

1. **Checkout** — clone le dépôt Git
2. **Install & Unit Tests** — installe les dépendances et exécute `pytest`
3. **Build Docker Image** — construit l'image `todo-app:<BUILD_NUMBER>`
4. **Push to DockerHub** — pousse l'image vers DockerHub (credentials Jenkins `dockerhub-creds`)
5. **Deploy to Kubernetes** — applique les manifests `k8s/` avec `kubectl` (credentials `kubeconfig`)

### Configuration Jenkins requise

- Plugins : *Docker Pipeline*, *Kubernetes CLI*, *Git*
- Credentials Jenkins :
  - `dockerhub-creds` : identifiants DockerHub (username/password)
  - `kubeconfig` : fichier kubeconfig du cluster (secret file)
- Variable d'environnement `DOCKERHUB_REPO` = `<votre-dockerhub-user>/todo-app`

## 5. Configuration Git

Structure recommandée du dépôt (déjà en place ici) :

```
main        # branche de production, protégée
dev         # branche d'intégration, toutes les features y sont mergées
feature/*   # branches de développement
```

### Workflow proposé

```bash
git checkout -b dev
git checkout -b feature/todo-form dev
# ... développement ...
git push origin feature/todo-form
# Ouvrir une Pull Request feature/todo-form -> dev sur GitHub/GitLab
# Après revue et validation (CI verte), merger dans dev
# Périodiquement, PR dev -> main pour release
```

Le fichier `.gitignore` exclut les fichiers non versionnables (venv, `__pycache__`,
`.vagrant`, secrets locaux, etc.).

## 6. Déploiement Kubernetes

Les manifests dans `k8s/` couvrent tout le référentiel d'évaluation :

| Fichier | Rôle |
|---|---|
| `namespace.yaml` | Namespace dédié `todo-app` |
| `secret.yaml` | Secret pour les identifiants PostgreSQL / `DATABASE_URL` |
| `postgres-pvc.yaml` | Volume persistant (PVC) pour les données PostgreSQL |
| `postgres-deployment.yaml` | Déploiement + Service PostgreSQL |
| `deployment.yaml` | Déploiement de l'application TODO (3 réplicas) |
| `service.yaml` | Service d'exposition de l'app (NodePort) |

### Déployer manuellement

```bash
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/secret.yaml
kubectl apply -f k8s/postgres-pvc.yaml
kubectl apply -f k8s/postgres-deployment.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml

kubectl get all -n todo-app
minikube service todo-app-service -n todo-app   # ouvre l'app dans le navigateur
```

## 7. Correspondance avec le barème

| Compétence évaluée | Où la trouver |
|---|---|
| Provisionnement infra (Ansible/Terraform) | `Vagrantfile`, `ansible/` |
| Application Web fonctionnelle | `app/` |
| Pipeline Jenkins complet | `Jenkinsfile` |
| Déploiement Kubernetes | `k8s/` |
| Gestion Git (structure, branches, PR) | section 5 ci-dessus, `.gitignore` |
| Documentation | ce `README.md` |

## Auteur

Projet réalisé dans le cadre du module DevOps & Intégration Continue — Université Hassan 2.
