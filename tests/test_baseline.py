from src.baseline import train_baseline


def test_baseline_learns_and_predicts_known_labels():
    texts = ["9adeh soum", "b9adeh hedha", "chnowa soum", "salam khouya", "aslema", "salam alikom"]
    labels = ["ASK_PRICE"] * 3 + ["GREETING"] * 3

    model = train_baseline(texts, labels)
    predictions = model.predict(["9adeh soum hedha", "salam", "xyz 123"])

    assert set(predictions) <= {"ASK_PRICE", "GREETING"}
    assert list(predictions[:2]) == ["ASK_PRICE", "GREETING"]
