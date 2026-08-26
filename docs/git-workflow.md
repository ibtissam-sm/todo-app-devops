# Workflow Git — Branches & Pull Request (simulation)

Ce document trace, pas à pas, le scénario Git attendu par le barème
("Utilisation de branches (main, dev)" + "Pull request simulée avec validation").
À exécuter une fois le dépôt poussé sur GitHub/GitLab.

## 1. Initialiser le dépôt et la branche `main`

```bash
cd todo-app-devops
git init
git add .
git commit -m "chore: initial project scaffold (infra, app, ci/cd, k8s)"
git branch -M main
git remote add origin <URL_DE_VOTRE_DEPOT>
git push -u origin main
```

## 2. Créer la branche d'intégration `dev`

```bash
git checkout -b dev
git push -u origin dev
```

## 3. Développer une fonctionnalité sur une branche dédiée

Exemple : ajout de la route API `/api/tasks`.

```bash
git checkout -b feature/api-tasks dev
# ... modifications dans app/app.py ...
git add app/app.py
git commit -m "feat: add /api/tasks JSON endpoint"
git push -u origin feature/api-tasks
```

## 4. Ouvrir la Pull Request

Sur GitHub/GitLab : **feature/api-tasks → dev**

- Titre : `feat: add /api/tasks JSON endpoint`
- Description : explique le changement, référence l'issue le cas échéant
- Vérifier que le check CI (Jenkins ou GitHub Actions miroir) est ✅ vert
- Demander une revue à un(e) collègue / au binôme de projet
- **Valider (Approve)** puis **Merger (Squash & merge)** dans `dev`

## 5. Release vers `main`

Une fois `dev` stable et testée :

```bash
# Pull Request dev -> main sur l'interface GitHub/GitLab
# Après revue + CI verte + merge :
git checkout main
git pull origin main
git tag -a v1.0.0 -m "Release v1.0.0 - Déploiement automatisé TODO app"
git push origin v1.0.0
```

## Résumé du modèle de branches

```
main   ●────────────────────●──────────●     (releases taguées, production)
        \                  /
dev      ●──●──●──●──●──●─●               (intégration continue)
              \        /
feature/*      ●──●──●                    (développement isolé par fonctionnalité)
```
