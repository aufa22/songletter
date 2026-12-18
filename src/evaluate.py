"""Compare saved checkpoints on the official test split using Songletter's decision rule."""
import argparse
import json

import numpy as np
import tensorflow as tf
from sklearn.metrics import accuracy_score, classification_report, hamming_loss
from sklearn.preprocessing import MultiLabelBinarizer
from tensorflow.keras.preprocessing.text import tokenizer_from_json

from src.data_loader import ROOT, LABELS, load_go_emotions, rows_to_xy
from src.preprocessing import prepare_texts

EXAMPLES = [
    "I love you so much, thank you for being here!",
    "I'm so happy but scared about tomorrow.",
    "I am so sad and angry that you lied to me.",
    "I'm scared and nervous about my exam.",
    "I feel excited but also a little nervous about tomorrow...",
]


def classify(probs, threshold):
    selected = probs >= threshold
    empty = ~selected.any(axis=1)
    selected[empty, probs[empty].argmax(axis=1)] = True
    return selected


def metrics(actual, predicted):
    report = classification_report(actual, predicted, target_names=LABELS,
                                   output_dict=True, zero_division=0)
    micro = report["micro avg"]
    return dict(micro_f1=micro["f1-score"], macro_f1=report["macro avg"]["f1-score"],
                precision=micro["precision"], recall=micro["recall"],
                exact_match=accuracy_score(actual, predicted),
                hamming_loss=hamming_loss(actual, predicted))


def evaluate(name, data):
    base = ROOT / "models"
    meta = json.loads((base / f"{name}_metadata.json").read_text())
    tokenizer = tokenizer_from_json((base / f"{name}_tokenizer.json").read_text(encoding="utf8"))
    model = tf.keras.models.load_model(base / f"{name}.keras", compile=False)
    assert meta["labels"] == LABELS
    texts, tags = rows_to_xy(data["test"])
    actual = MultiLabelBinarizer(classes=LABELS).fit_transform(tags)
    x, _ = prepare_texts(texts + EXAMPLES, max_len=meta["max_len"], tokenizer=tokenizer)
    probs = model.predict(x, batch_size=256, verbose=0)
    assert np.isfinite(probs).all()
    selected = classify(probs, meta["threshold"])
    pred = selected[:len(texts)]
    seen = {r["text"].lower().strip() for r in data["train"]}
    fresh = np.array([t.lower().strip() not in seen for t in texts])
    multi = actual.sum(axis=1) > 1
    report = classification_report(actual, pred, target_names=LABELS,
                                   output_dict=True, zero_division=0)
    result = dict(model=name, **meta, **metrics(actual, pred),
                  per_label={label: report[label] for label in LABELS},
                  test_count=len(texts), unseen_count=int(fresh.sum()),
                  unseen=metrics(actual[fresh], pred[fresh]),
                  multilabel_count=int(multi.sum()),
                  multilabel_exact=int((actual[multi] == pred[multi]).all(axis=1).sum()),
                  fallback_count=int((probs[:len(texts)].max(axis=1)<meta["threshold"]).sum()),
                  examples={text:dict(zip(LABELS, map(float, p))) for text,p in
                            zip(EXAMPLES, probs[len(texts):])})
    folder = ROOT / "results"
    folder.mkdir(exist_ok=True)
    (folder / f"{name}.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    print(name, metrics(actual, pred))
    print(classification_report(actual, pred, target_names=LABELS, zero_division=0))
    for text, flags in zip(EXAMPLES, selected[len(texts):]):
        print(text, np.array(LABELS)[flags])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", choices=["bilstm", "gru", "both"], default="both")
    args = parser.parse_args()
    dataset = load_go_emotions()
    for choice in (["bilstm", "gru"] if args.model == "both" else [args.model]):
        evaluate(choice, dataset)
