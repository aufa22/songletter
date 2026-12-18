"""Isolated paired-example experiment. Does not overwrite production models."""
import json
import random

import numpy as np
import tensorflow as tf
from sklearn.preprocessing import MultiLabelBinarizer
from tensorflow.keras.preprocessing.text import tokenizer_from_json

from src.augment import normalized, pairs
from src.data_loader import ROOT, LABELS, load_go_emotions, rows_to_xy
from src.evaluate import metrics
from src.preprocessing import prepare_texts
from src.thresholds import classify
from src.translation import IndonesianTranslator


def main():
    tf.config.threading.set_intra_op_parallelism_threads(6)
    tf.config.threading.set_inter_op_parallelism_threads(2)
    data = load_go_emotions()
    texts, tags = rows_to_xy(data["train"])
    official, truth = rows_to_xy(data["test"])
    context = json.loads((ROOT / "results/context.json").read_text(encoding="utf8"))["examples"]
    translated = [r["translation"] for r in context]
    probes = ["hari ini nilai ujianku " + word + "memuaskan" for word in ["", "tidak ", "kurang "]]
    probes += ["aku mencintai suamiku, tapi dia tega mengkhianatiku",
               "aku mencintai suamiku, dia tidak pernah mengkhianatiku",
               "aku senang lulus tapi sedih harus berpisah", "aku salting banget digombalin"]
    translator = IndonesianTranslator()
    examples = [translator.translate(t) for t in probes]
    reserved = {normalized(t) for t in official + translated + examples}
    extra = [(t, y) for t, y in pairs() if normalized(t) not in reserved]
    replay = random.Random(42).sample(list(zip(texts, tags)), 6500)
    train_x, train_y = zip(*(extra + replay))
    encoder = MultiLabelBinarizer(classes=LABELS).fit(tags)
    y = encoder.transform(train_y).astype("float32")
    folder = ROOT / "models"
    report = {"extra": len(extra), "replay": len(replay)}
    for name in ["bilstm", "gru"]:
        tf.keras.utils.set_random_seed(42)
        model = tf.keras.models.load_model(folder / f"{name}.keras", compile=False)
        meta = json.loads((folder / f"{name}_metadata.json").read_text())
        tokenizer = tokenizer_from_json((folder / f"{name}_tokenizer.json").read_text(encoding="utf8"))
        levels = [meta["thresholds"][label] for label in LABELS]
        weights = np.array([meta["positive_weights"][label] for label in LABELS], dtype="float32")

        def loss(actual, predicted):
            bce = tf.keras.ops.binary_crossentropy(actual, predicted)
            return tf.reduce_mean(bce * (1 + actual * (weights - 1)), axis=-1)

        x, _ = prepare_texts(train_x, max_len=32, tokenizer=tokenizer)
        test, _ = prepare_texts(examples + translated + official, max_len=32, tokenizer=tokenizer)
        model.compile(optimizer=tf.keras.optimizers.Adam(0.0008), loss=loss)
        for version in ["before", "after"]:
            if version == "after":
                model.fit(x, y, epochs=5, batch_size=128, verbose=2)
            scores = model.predict(test, batch_size=256, verbose=0)
            selected = classify(scores, levels)
            start = len(examples)
            end = start + len(context)
            result = {
                "official": metrics(encoder.transform(truth), selected[end:]),
                "context": metrics(encoder.transform([r["expected"] for r in context]), selected[start:end]),
                "probes": [dict(text=t, translation=en, labels=np.array(LABELS)[flags].tolist(),
                                scores=dict(zip(LABELS, map(float, p))))
                           for t, en, flags, p in zip(probes, examples, selected, scores)]
            }
            report[name + "_" + version] = result
            print(name, version, result["official"], result["context"], flush=True)
    (ROOT / "results/negation_trial.json").write_text(json.dumps(report, indent=2), encoding="utf8")


if __name__ == "__main__":
    main()
