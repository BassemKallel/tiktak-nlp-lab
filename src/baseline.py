from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

# Exporté dans results.json.
BASELINE_PARAMS = {"analyzer": "char_wb", "ngram_range": (2, 5), "C": 1.0, "max_iter": 1000}


def train_baseline(texts, labels):
    """TF-IDF sur n-grammes de caractères (adapté à l'arabizi) + régression logistique."""
    model = make_pipeline(
        TfidfVectorizer(analyzer=BASELINE_PARAMS["analyzer"], ngram_range=BASELINE_PARAMS["ngram_range"]),
        LogisticRegression(C=BASELINE_PARAMS["C"], max_iter=BASELINE_PARAMS["max_iter"]),
    )
    return model.fit(list(texts), list(labels))
