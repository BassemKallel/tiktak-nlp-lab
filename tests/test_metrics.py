import pytest

from src.metrics import classification_metrics


def test_perfect_predictions():
    m = classification_metrics(["a", "b", "c"], ["a", "b", "c"])

    for key in ("accuracy", "f1_macro", "f1_weighted", "precision_macro", "recall_macro"):
        assert m[key] == 1.0
    assert m["report"]["b"]["support"] == 1


def test_class_never_predicted_counts_as_zero():
    # "b" : F1 = 0. "a" : précision 2/4, rappel 1, F1 = 2/3.
    m = classification_metrics(["a", "a", "b", "b"], ["a", "a", "a", "a"])

    assert m["report"]["b"]["f1-score"] == 0.0
    assert m["precision_macro"] == pytest.approx(0.25)
    assert m["recall_macro"] == pytest.approx(0.5)
    assert m["f1_macro"] == pytest.approx(1 / 3)


def test_imbalanced_classes_separate_accuracy_macro_and_weighted():
    # 9 "a", 1 "b", tout prédit "a" : F1(a) = 18/19, F1(b) = 0.
    m = classification_metrics(["a"] * 9 + ["b"], ["a"] * 10)

    assert m["accuracy"] == pytest.approx(0.9)
    assert m["f1_weighted"] == pytest.approx(0.9 * 18 / 19)
    assert m["f1_macro"] == pytest.approx(9 / 19)
