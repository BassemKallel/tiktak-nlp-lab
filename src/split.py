from sklearn.model_selection import train_test_split


def normalize(texts):
    """Clé de comparaison : casse et espaces ignorés."""
    return texts.str.lower().str.split().str.join(" ")


def deduplicate(df):
    """Retire les textes aux labels contradictoires puis les doublons (casse et espaces ignorés)."""
    key = normalize(df["text"])
    conflicting = df.groupby(key)["label"].transform("nunique") > 1
    keep = ~conflicting & ~key.duplicated()
    clean = df[keep].reset_index(drop=True)
    stats = {
        "raw_rows": len(df),
        "conflicting_texts": int(key[conflicting].nunique()),
        "conflicting_rows": int(conflicting.sum()),
        "duplicate_rows": int((~conflicting & key.duplicated()).sum()),
        "rows": len(clean),
    }
    return clean, stats


def stratified_split(df, seed=42):
    """Découpage 70/15/15 stratifié sur la colonne label."""
    train, rest = train_test_split(df, test_size=0.3, stratify=df["label"], random_state=seed)
    validation, test = train_test_split(rest, test_size=0.5, stratify=rest["label"], random_state=seed)
    return {"train": train, "validation": validation, "test": test}
