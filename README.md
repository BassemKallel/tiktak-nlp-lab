# 🧪 TikTak NLP Lab (PoC)

Bienvenue dans le laboratoire de R&D pour le projet **TikTak Bot**.
Ce dépôt est dédié à l'expérimentation, au nettoyage des données et au Fine-Tuning du modèle **TunBERT**.

## 🎯 Objectif
Créer un modèle de classification d'intention (Intent Classification) capable de comprendre le **dialecte tunisien (Arabizi)** dans un contexte E-commerce.

**Pipeline Scientifique :**
1.  **Bootstrap :** Entraînement initial sur un petit dataset manuel (Cold Start).
2.  **Active Learning :** Utilisation du modèle V0 pour pré-étiqueter les données réelles de l'entreprise.
3.  **Fine-Tuning Final :** Entraînement robuste sur le dataset fusionné et nettoyé.

## 📂 Structure du Projet

```text
tiktak-nlp-lab/
│
├── 📂 data/ (Non versionné)
│   ├── raw/           # Données brutes de l'entreprise (CSV sale)
│   ├── manual/        # Données de démarrage écrites à la main (Propre)
│   └── processed/     # Dataset final (Gold Standard) après nettoyage
│
├── 📂 models/ (Non versionné)
│   ├── v0_bootstrap/  # Modèle prototype (faible précision)
│   └── v1_final/      # Modèle de production (haute précision)
│
├── 📂 notebooks/
│   ├── 01_bootstrap.ipynb  # Création du V0
│   ├── 02_labeling.ipynb   # Nettoyage & Active Learning
│   ├── 03_training.ipynb   # Création du V1
│   └── 04_testing.ipynb    # Validation & Crash Test
│
└── 📂 src/
    └── cleaning.py    # Scripts d'anonymisation (RGPD) et nettoyage regex
```

## 🚀 Installation & Démarrage

### 1. Préparer l'environnement
Assurez-vous d'avoir Python 3.9+ installé sur votre machine.

```bash
# Créer un environnement virtuel (optionnel mais recommandé)
python -m venv venv
source venv/bin/activate  # Sur Windows : venv\Scripts\activate

# Installer les dépendances
pip install -r requirements.txt
```

### 2. Lancer le Labo
Vous pouvez ouvrir les notebooks via Jupyter Lab ou directement dans votre IDE (PyCharm/VSCode).

```bash
jupyter lab
```

### 3. Lancer l'API (FastAPI)
Pour lancer le serveur d'inférence :

```bash
.\.venv\Scripts\uvicorn src.api:app --reload
```

L'API sera accessible sur http://127.0.0.1:8000/docs


## ⚙️ Workflow (Ordre d'exécution)
Pour reproduire les résultats, suivez strictement cet ordre :

### Étape 0 : Préparation
Placez le fichier brut de l'entreprise `tiktak.csv` dans le dossier `data/raw/`.

Placez vos fichiers JSON manuels dans `data/manual/`.

### Étape 1 : Le Bootstrap
Exécutez `notebooks/01_bootstrap.ipynb`.

**Objectif :** Créer un "premier cerveau" (Modèle V0) capable de comprendre les intentions de base.

### Étape 2 : Active Learning & Nettoyage
Exécutez `notebooks/02_labeling.ipynb`.

**Objectif :** Le script nettoie le CSV et utilise le Modèle V0 pour pré-étiqueter les données.

> ⚠️ **ACTION REQUISE :** Un fichier JSON sera généré dans `data/processed/`. Vous devez l'ouvrir et corriger manuellement les labels marqués comme `CHECK_ME` ou erronés. Sauvegardez le résultat sous `tiktak_gold.json`.

### Étape 3 : Entraînement Final
Exécutez `notebooks/03_training.ipynb`.

**Objectif :** Fusionner les données manuelles et réelles pour entraîner le modèle final (V1).

### Étape 4 : Validation
Exécutez `notebooks/04_testing.ipynb`.

**Objectif :** Tester le modèle sur des phrases pièges et valider sa robustesse avant le déploiement.

## 🛡️ Confidentialité & RGPD
Ce projet manipule des données clients réelles. Un module de sécurité (`src/cleaning.py`) est intégré pour l'anonymisation automatique.

Le script masque automatiquement :
*   📞 Les numéros de téléphone (Formats tunisiens : 8 chiffres, +216, espacés...).
*   📍 Les adresses et noms de villes (Tunis, Sousse, Sfax, etc.).
*   👤 Les informations personnelles identifiables (PII) détectées par motifs.

## 🛠️ Technologies Utilisées
*   Hugging Face Transformers (TunBERT)
*   PyTorch
*   Pandas & Scikit-learn
*   Datasets (Hugging Face)

---
*Projet PFE - Année Universitaire 2026*