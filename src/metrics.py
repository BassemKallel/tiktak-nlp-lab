from sklearn.metrics import accuracy_score, classification_report


def classification_metrics(y_true, y_pred):
    """Métriques globales et rapport par classe (dict) à partir des labels et prédictions."""
    report = classification_report(y_true, y_pred, output_dict=True, zero_division=0)
    accuracy = accuracy_score(y_true, y_pred)
    report.pop("accuracy", None)
    macro = report.pop("macro avg")
    weighted = report.pop("weighted avg")
    return {
        "accuracy": float(accuracy),
        "f1_macro": macro["f1-score"],
        "f1_weighted": weighted["f1-score"],
        "precision_macro": macro["precision"],
        "recall_macro": macro["recall"],
        "report": report,
    }
