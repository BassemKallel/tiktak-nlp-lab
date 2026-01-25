# 🤝 Guide de Contribution

Bienvenue dans le guide de contribution du projet **TikTak NLP Lab**.
Pour maintenir la qualité du code et assurer une collaboration fluide, nous suivons un workflow Git strict. Merci de lire attentivement ces règles avant de contribuer.

## 🌳 Stratégie de Branches (Gitflow Simplifié)

Nous utilisons une structure à deux branches principales :

1.  **`main`** 🔴 (INTERDIT D'ÉCRITURE DIRECTE)
    *   C'est la branche de **production**.
    *   Elle contient uniquement du code stable, testé et validé.
    *   **On ne push JAMAIS directement sur main.** Il est uniquement mis à jour via des Pull Requests (PR) depuis `dev`.

2.  **`dev`** 🟡 (Branche d'intégration)
    *   C'est la branche de **développement principale**.
    *   Tout le nouveau code doit atterrir ici avant d'aller en production.
    *   C'est le point de départ de toutes vos nouvelles branches.

---

## 🛠️ Comment Contribuer ?

### 1. Créer une branche
Ne travaillez jamais directement sur `dev` ou `main`. Créez toujours une branche spécifique pour votre tâche à partir de `dev`.

**Convention de nommage :**

*   **Nouvelle fonctionnalité :** `feature/nom-de-la-feature`
    *   Exemple : `feature/ajout-preprocessing-regex`
*   **Correction de bug :** `fix/nom-du-bug`
    *   Exemple : `fix/correction-encodage-csv`
*   **Documentation :** `docs/ajout-readme`

```bash
# 1. Assurez-vous d'être à jour sur dev
git checkout dev
git pull origin dev

# 2. Créez votre branche
git checkout -b feature/ma-super-feature
```

### 2. Commiter vos changements
Faites des commits atomiques (une tâche = un commit) avec des messages clairs.

```bash
git add .
git commit -m "feat: ajout du script de nettoyage des numéros de téléphone"
```

**Types de commits recommandés :**
*   `feat`: Nouvelle fonctionnalité
*   `fix`: Correction de bug
*   `docs`: Documentation
*   `refactor`: Nettoyage de code sans changement de fonctionnalité

### 3. Pousser et créer une Pull Request (PR)

Une fois votre travail terminé :

```bash
git push origin feature/ma-super-feature
```

1.  Allez sur GitHub et ouvrez une **Pull Request**.
2.  **Important :** La destination de la PR doit être la branche **`dev`** (et non `main`).
3.  Demandez une revue de code si nécessaire.
4.  Une fois validée, la PR sera mergée dans `dev`.

---

## 🚫 Règles d'Or

1.  **TOUCHER À MAIN INTERDIT** : Tout push direct sera rejeté.
2.  **PAS DE COMMIT SUR DEV** : Utilisez toujours une branche `feature/*` ou `fix/*`.
3.  **TESTEZ AVANT DE PUSHER** : Assurez-vous que votre code (et les notebooks) tourne sans erreur.

Merci de votre contribution ! 🚀
