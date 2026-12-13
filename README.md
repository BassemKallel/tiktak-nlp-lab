# 🧪 TikTak NLP Lab

Classification d'intention de messages e-commerce en **dialecte tunisien (arabizi)**, par fine-tuning de [TunBERT](https://huggingface.co/tunis-ai/TunBERT).

## 🎯 Les 15 intentions

`ASK_ADVICE` · `ASK_AVAILABILITY` · `ASK_DELIVERY` · `ASK_DETAILS` · `ASK_DISCOUNT` · `ASK_LOCATION` · `ASK_PRICE` · `CANCEL_ORDER` · `COMPLAINT` · `CONFIRM_DENY` · `GREETING` · `INFORM_INFO` · `NOISE` · `ORDER_PRODUCT` · `TRACK_ORDER`

## 📏 Protocole d'évaluation

* **Déduplication avant le découpage** : casse et espaces ignorés ; les textes portant deux labels différents sont retirés.
* **Découpage stratifié 70 / 15 / 15** (graine 42) : entraînement, validation, test.
* La **validation** choisit la meilleure époque (F1 macro) ; le **test** ne sert qu'à l'évaluation finale.
* **Métriques** : accuracy, F1 macro, F1 pondéré, précision et rappel macro, rapport par classe, matrice de confusion.
* **Baseline** : TF-IDF sur n-grammes de caractères (2 à 5) et régression logistique, sur le même découpage.

Les résultats chiffrés seront publiés ici après l'exécution complète du notebook.

> Le dépôt TunBERT du Hub nomme les poids de l'encodeur `BertModel.*`, alors que `transformers` attend `bert.*`. Chargé tel quel, le modèle part d'une initialisation aléatoire. Le notebook renomme ces poids et vérifie qu'ils sont bien chargés.

## 📂 Structure

```text
tiktak-nlp-lab/
├── notebooks/
│   └── tunbert_v3_corrected.ipynb   # Entraînement et évaluation
├── src/
│   ├── cleaning/clean_real_data.py  # Nettoyage et anonymisation des messages réels
│   ├── generate_dataset.py          # Génération d'exemples synthétiques
│   ├── split.py                     # Déduplication et découpage
│   ├── metrics.py                   # Métriques
│   ├── baseline.py                  # Baseline TF-IDF
│   ├── api.py                       # API d'inférence (FastAPI)
│   └── test_api.py                  # Client de test de l'API
├── tests/                           # Tests (pytest)
├── data/                            # Non versionné
└── models/                          # Non versionné
```

## 🚀 Installation

Python 3.10 ou plus récent.

```bash
python -m venv .venv
.venv\Scripts\activate          # Linux / macOS : source .venv/bin/activate
pip install -r requirements.txt
pytest
```

## 🔁 Reproduire l'entraînement

Le jeu de données n'est pas publié (voir plus bas). Il est attendu dans `data/manual/merged_all_datasets.json`, sous la forme d'une liste d'objets `{"text": ..., "label": ...}`.

**Sur Google Colab (GPU T4)** : ouvrir le notebook, `Exécution > Tout exécuter`, puis fournir le fichier de données à la demande.

**En local** (GPU recommandé, avec une version de `torch` compatible CUDA) :

```bash
jupyter nbconvert --to notebook --execute --inplace notebooks/tunbert_v3_corrected.ipynb
```

Le modèle est enregistré dans `models/tunbert_v3/` et les résultats dans `reports/`.

### Préparation des données

```bash
# Nettoyer et anonymiser un export de messages (colonne "text")
python src/cleaning/clean_real_data.py --input data/raw/tiktak_raw_148k.csv --output data/cleaned/tiktak_cleaned.csv

# Générer des exemples synthétiques (7 des 15 intentions) dans data/manual/train_augmented.json
python src/generate_dataset.py
```

Ces deux scripts ne reconstruisent pas à eux seuls le jeu final, qui inclut aussi des exemples préparés et étiquetés hors de ce dépôt.

## 🌐 API d'inférence

Avec un modèle présent dans `models/tunbert_v3/` :

```bash
uvicorn src.api:app --reload
```

Documentation interactive : http://127.0.0.1:8000/docs

## ⚠️ Limites

* Le jeu mêle des messages réels et des exemples écrits ou générés : les scores ne garantissent pas la même performance sur du trafic réel.
* Les messages réels viennent d'une seule entreprise et d'un seul domaine (e-commerce).
* Rien ne garantit que TunBERT soit adapté à l'arabizi : la comparaison avec la baseline sert à le mesurer.

## 🛡️ Confidentialité

Les messages viennent de vrais clients : ni les données ni les modèles ne sont versionnés. Le script de nettoyage masque certains numéros de téléphone, adresses et noms à l'aide d'expressions régulières. Cette anonymisation est **partielle** : les fichiers nettoyés restent confidentiels.

---
*Projet PFE - Année universitaire 2026*
