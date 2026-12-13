import pandas as pd

from src.split import deduplicate, stratified_split


def test_deduplicate_removes_copies_and_contradictions():
    df = pd.DataFrame(
        {
            "text": ["B9adeh  hedha", "b9adeh hedha ", "salam", "ok", "OK"],
            "label": ["ASK_PRICE", "ASK_PRICE", "GREETING", "CONFIRM_DENY", "NOISE"],
        }
    )

    clean, stats = deduplicate(df)

    # "ok" a deux labels : les deux lignes sortent.
    assert clean["text"].tolist() == ["B9adeh  hedha", "salam"]
    assert stats == {"raw_rows": 5, "conflicting_texts": 1, "conflicting_rows": 2, "duplicate_rows": 1, "rows": 2}


def test_split_is_stratified_disjoint_and_reproducible():
    df = pd.DataFrame({"text": [f"msg {i}" for i in range(200)], "label": ["a"] * 160 + ["b"] * 40})

    parts = stratified_split(df, seed=42)

    assert {name: len(p) for name, p in parts.items()} == {"train": 140, "validation": 30, "test": 30}
    assert {name: int((p["label"] == "b").sum()) for name, p in parts.items()} == {"train": 28, "validation": 6, "test": 6}
    assert len(set().union(*(p["text"] for p in parts.values()))) == 200
    assert stratified_split(df, seed=42)["test"]["text"].tolist() == parts["test"]["text"].tolist()
