# 🧪 TikTak NLP Lab

Classification d'intention de messages e-commerce en **dialecte tunisien (arabizi)**, comparant un fine-tuning de [TunBERT](https://huggingface.co/tunis-ai/TunBERT) à une baseline TF-IDF.

## 📊 Résultats

Sur le même jeu de test de 5 734 messages, **TunBERT dépasse la baseline TF-IDF au second essai**, après un premier essai nettement en dessous.

| Modèle | Accuracy | F1 macro | F1 pondéré |
|---|---|---|---|
| TunBERT, essai 1 (4 époques, lr 3e-5) | 73,70 % | 65,77 % | 72,53 % |
| **TunBERT, essai 2 (12 époques, lr 5e-5)** | 89,13 % | 88,10 % | 89,06 % |
| Baseline TF-IDF + régression logistique | 86,38 % | 85,82 % | 86,34 % |

**Le jeu de test a été évalué deux fois.** L'essai 2 a été décidé après avoir vu les résultats de l'essai 1 ; ses réglages ont été fixés avant son exécution et aucun autre essai n'a suivi. Son score peut donc être légèrement optimiste. Graine 42, une exécution par essai. Détail par classe, historique de validation, versions et hyperparamètres : [`reports/results.json`](reports/results.json) et [`reports/run1_results.json`](reports/run1_results.json).

![Matrice de confusion de TunBERT (essai 2) sur le test](reports/confusion_matrix.png)

Les confusions les plus fréquentes sont `INFORM_INFO` prédit `ASK_AVAILABILITY` (31 messages sur 804) et `COMPLAINT` prédit `ORDER_PRODUCT` (25 sur 196). Les classes les plus difficiles sont `COMPLAINT` (F1 71,3 %) et `NOISE` (72,4 %). TunBERT ne gagne pas partout : la baseline garde un meilleur F1 sur 7 des 15 classes, dont `ASK_LOCATION` et `ASK_DISCOUNT`.

### De l'essai 1 à l'essai 2

L'essai 1 ([matrice](reports/run1_confusion_matrix.png)) s'arrêtait après 4 époques, alors que le modèle progressait encore. L'essai 2 allonge l'entraînement et augmente le learning rate : les deux effets ne sont pas séparés. Son meilleur F1 macro de validation est atteint à la dernière époque autorisée, la 12e (87,2 %), à peine au-dessus de la 10e (87,1 %).

## 🗂️ Données

49 619 lignes au départ, 38 222 après retrait de 11 371 doublons et de 26 lignes dont le texte portait deux labels (8 textes).

| Intention | Train (26 755) | Validation (5 733) | Test (5 734) | Part |
|---|---|---|---|---|
| `ASK_ADVICE` | 724 | 155 | 155 | 2,7 % |
| `ASK_AVAILABILITY` | 3 442 | 737 | 738 | 12,9 % |
| `ASK_DELIVERY` | 1 497 | 321 | 321 | 5,6 % |
| `ASK_DETAILS` | 1 837 | 393 | 394 | 6,9 % |
| `ASK_DISCOUNT` | 582 | 125 | 124 | 2,2 % |
| `ASK_LOCATION` | 642 | 138 | 138 | 2,4 % |
| `ASK_PRICE` | 2 824 | 605 | 605 | 10,6 % |
| `CANCEL_ORDER` | 1 176 | 253 | 252 | 4,4 % |
| `COMPLAINT` | 918 | 197 | 196 | 3,4 % |
| `CONFIRM_DENY` | 1 496 | 320 | 321 | 5,6 % |
| `GREETING` | 1 374 | 294 | 295 | 5,1 % |
| `INFORM_INFO` | 3 750 | 803 | 804 | 14,0 % |
| `NOISE` | 409 | 88 | 88 | 1,5 % |
| `ORDER_PRODUCT` | 5 297 | 1 135 | 1 135 | 19,8 % |
| `TRACK_ORDER` | 787 | 169 | 168 | 2,9 % |

## 📏 Protocole d'évaluation

* **Déduplication avant le découpage** : casse et espaces ignorés ; les textes portant deux labels différents sont retirés.
* **Découpage stratifié 70 / 15 / 15** (graine 42) : entraînement, validation, test.
* La **validation** choisit la meilleure époque (F1 macro) et déclenche l'arrêt anticipé ; le **test** ne sert qu'à l'évaluation finale.
* **Métriques** : accuracy, F1 macro, F1 pondéré, précision et rappel macro, rapport par classe, matrice de confusion.
* **Baseline** : TF-IDF sur n-grammes de caractères (2 à 5) et régression logistique, sur le même découpage.

Avec l'ancien protocole (80/20 aléatoire, doublons conservés), 34,0 % des textes de test étaient déjà dans l'entraînement : ses scores n'étaient pas fiables.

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
├── reports/                         # Résultats agrégés et matrice de confusion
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

* Seuls les textes identiques sont dédupliqués : des variantes proches peuvent rester de part et d'autre du découpage.
* Une seule graine, sans recherche d'hyperparamètres.
* Le vocabulaire livré avec `tunis-ai/TunBERT` est identique à celui de `bert-base-uncased` (anglais). S'il ne correspond pas à celui du pré-entraînement, ce dernier apporte peu ; ce n'est pas vérifié.
* Le jeu mêle des messages réels et des exemples écrits ou générés : les scores ne garantissent pas la même performance sur du trafic réel.
* Les messages réels viennent d'une seule entreprise et d'un seul domaine (e-commerce).
* Rien ne garantit que TunBERT soit adapté à l'arabizi : la comparaison avec la baseline sert à le mesurer.

## 🛡️ Confidentialité

Les messages viennent de vrais clients : ni les données ni les modèles ne sont versionnés. Le script de nettoyage masque certains numéros de téléphone, adresses et noms à l'aide d'expressions régulières. Cette anonymisation est **partielle** : les fichiers nettoyés restent confidentiels.

---
*Projet PFE - Année universitaire 2026*
