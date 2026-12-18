"""Compare raw model decisions on a small, manually written Indonesian challenge set."""
import json
import numpy as np
import tensorflow as tf
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import MultiLabelBinarizer
from tensorflow.keras.preprocessing.text import tokenizer_from_json

from src.augment import generate, normalized
from src.data_loader import LABELS, ROOT, load_go_emotions
from src.evaluate import metrics
from src.preprocessing import prepare_texts
from src.thresholds import classify
from src.translation import IndonesianTranslator


def predict(folder, name, texts):
    metadata = json.loads((folder / f"{name}_metadata.json").read_text())
    assert metadata["labels"] == LABELS
    tokenizer = tokenizer_from_json((folder / f"{name}_tokenizer.json").read_text(encoding="utf8"))
    model = tf.keras.models.load_model(folder / f"{name}.keras", compile=False)
    x, _ = prepare_texts(texts, max_len=metadata["max_len"], tokenizer=tokenizer)
    scores = model(x, training=False).numpy()
    thresholds = [metadata["thresholds"][label] for label in LABELS]
    return classify(scores, thresholds), scores


def main():
    translator = IndonesianTranslator()
    rows = []
    for line in (ROOT / "config/context_test.tsv").read_text(encoding="utf-8-sig").splitlines():
        tags, text = line.split("\t")
        rows.append(dict(text=text, translation=translator.translate(text), expected=tags.split()))
    texts = [r["translation"] for r in rows]
    examples = [
        "hari ini nilai ujianku memuaskan",
        "hari ini nilai ujianku tidak memuaskan",
        "hari ini nilai ujianku kurang memuaskan",
        "aku mencintai suamiku, tapi dia tega mengkhianatiku",
        "aku mencintai suamiku, dia tidak pernah mengkhianatiku",
        "aku senang lulus tapi sedih harus berpisah",
        "aku salting banget digombalin",
        "salting bangettt hari ini",
        "hari ini aku dikasih bunga sama cowoku, jadi salting",
        "aku tidak pernah merasa dicintai",
        "aku sudah berusaha keras, tapi tetap gagal",
        "aku tidak bahagia",
        "aku sangat bahagia",
    ]
    probes = [dict(text=t, translation=translator.translate(t)) for t in examples]
    probes += [dict(text=t, translation=t) for t in [
        "I am not happy with my grade.", "He betrayed me.",
        "I was devastated when he betrayed me.", "I love him, but he betrayed me.",
        "I love him, he never betrayed me.", "I am sad today.", "I am not sad today.",
        "I am happy with my results.", "I am not happy with my results.",
    ]]
    data = load_go_emotions()
    extra = generate(data)
    train = [r["text"] for r in data["train"]] + [text for text, _ in extra]
    seen = set(map(normalized, train))
    for probe in probes:
        probe["seen_in_training"] = normalized(probe["translation"]) in seen
    assert not set(map(normalized, texts)).intersection(map(normalized, train))
    matrix = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5)).fit_transform(train + texts)
    similarity = matrix[len(train):] @ matrix[:len(train)].T
    nearest = similarity.max(axis=1).toarray().ravel()
    for row, value in zip(rows, nearest):
        row["nearest_train_cosine"] = round(float(value), 4)

    actual = MultiLabelBinarizer(classes=LABELS).fit_transform([r["expected"] for r in rows])
    multi = actual.sum(axis=1) > 1
    hurt = actual[:, LABELS.index("love")] & actual[:, LABELS.index("sadness")]
    report = dict(total=len(rows), multilabel=int(multi.sum()), love_sadness=int(hurt.sum()))
    for name in ["bilstm", "gru"]:
        for version, folder in [("before", ROOT / "models/pre_attention"), ("after", ROOT / "models")]:
            key = f"{name}_{version}"
            flags, scores = predict(folder, name, texts + [p["translation"] for p in probes])
            pred = flags[:len(texts)]
            for probe, mask, values in zip(probes, flags[len(texts):], scores[len(texts):]):
                probe[key] = dict(labels=np.array(LABELS)[mask].tolist(),
                                  scores=dict(zip(LABELS, map(float, values))))
            exact = np.all(pred == actual, axis=1)
            report[key] = dict(**metrics(actual, pred), exact=int(exact.sum()),
                               multi_exact=int(exact[multi].sum()), hurt_exact=int(exact[hurt.astype(bool)].sum()))
            for row, flags in zip(rows, pred):
                row[key] = np.array(LABELS)[flags].tolist()
    print(report, "max similarity", float(nearest.max()))
    (ROOT / "results/context.json").write_text(
        json.dumps(dict(summary=report, examples=rows, probes=probes), indent=2, ensure_ascii=False), encoding="utf8")


if __name__ == "__main__":
    main()
