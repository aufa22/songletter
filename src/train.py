import argparse
import json
import time
import numpy as np
from src.augment import generate
from src.contrast import make_pairs, batches, contrastive_loss, MARGIN, STRENGTH
from src.thresholds import tune_thresholds
import tensorflow as tf
from sklearn.preprocessing import MultiLabelBinarizer
from src.data_loader import load_go_emotions, LABELS, ROOT, rows_to_xy
from src.preprocessing import prepare_texts
from src.model import build_model


def train(name, epochs, max_len, contrast=False):
    tf.keras.backend.clear_session()
    tf.keras.utils.set_random_seed(42)
    dataset = load_go_emotions()
    train_text, train_tags = rows_to_xy(dataset["train"])
    extra = generate(dataset)
    pairs = make_pairs(dataset, extra) if contrast else []
    paired = [item for pair in pairs for item in pair]
    train_text = [t for t, _ in paired] + train_text
    train_tags = [tags for _, tags in paired] + train_tags
    for sentence, tags in extra:
        train_text.append(sentence)
        train_tags.append(tags)
    val_text, val_tags = rows_to_xy(dataset["validation"])
    encoder = MultiLabelBinarizer(classes=LABELS)
    y_train = encoder.fit_transform(train_tags).astype("float32")
    y_val = encoder.transform(val_tags).astype("float32")
    x_train, tokenizer = prepare_texts(train_text, max_words=15000, max_len=max_len)
    x_val, _ = prepare_texts(val_text, max_len=max_len, tokenizer=tokenizer)
    vocab = min(tokenizer.num_words, len(tokenizer.word_index) + 1)
    model = build_model(name, vocab, len(LABELS), max_len, embedding_dim=64)
    # Apply extra weight only to positive targets for each individual label.
    counts = y_train.sum(axis=0)
    weights = np.minimum(6.0, np.sqrt(counts.max() / np.maximum(counts, 1)))

    def weighted_bce(actual, predicted):
        losses = tf.keras.ops.binary_crossentropy(actual, predicted)
        return tf.reduce_mean(losses * (1 + actual * (weights - 1)), axis=-1)

    model.compile(optimizer="adam", loss=contrastive_loss(weighted_bce) if contrast else weighted_bce)
    folder = ROOT / "models"
    if contrast:
        folder = folder / "contrast"
        inputs = (batches(x_train, y_train, len(pairs)),)
        y_val_loss = np.pad(y_val, ((0, 0), (0, 1)))
    else:
        inputs = (x_train, y_train)
        y_val_loss = y_val
    folder.mkdir(exist_ok=True)
    print(name, x_train.shape, x_val.shape, model.count_params(), flush=True)
    start = time.perf_counter()
    history = model.fit(
        *inputs, validation_data=(x_val, y_val_loss), epochs=epochs,
        batch_size=None if contrast else 256, shuffle=not contrast, verbose=2, callbacks=[
            tf.keras.callbacks.CSVLogger(str(folder / f"{name}_history.csv")),
            tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=2,
                                             restore_best_weights=True)
        ])
    losses = history.history["val_loss"]
    meta = dict(labels=LABELS, attention_heads=4, synthetic_count=len(extra)+len(paired), max_len=max_len, threshold=0.30,
                seconds=round(time.perf_counter() - start, 2),
                best_epoch=losses.index(min(losses)) + 1, parameters=model.count_params())
    if contrast:
        meta.update(pair_count=len(pairs), margin=MARGIN, pair_weight=STRENGTH)
    val_probs = model.predict(x_val, batch_size=256, verbose=0)
    thresholds = tune_thresholds(y_val, val_probs)
    meta["thresholds"] = dict(zip(LABELS, map(float, thresholds)))
    meta["positive_weights"] = dict(zip(LABELS, map(float, weights)))
    # Save an inference checkpoint independent of the local loss function.
    model = tf.keras.Model(model.inputs[0], model.outputs[0])
    model.save(folder / f"{name}.keras")
    (folder / f"{name}_tokenizer.json").write_text(tokenizer.to_json(), encoding="utf8")
    (folder / f"{name}_metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf8")
    print(meta, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", choices=["bilstm", "gru", "both"], default="both")
    parser.add_argument("--epochs", type=int, default=8)
    parser.add_argument("--max-len", type=int, default=32)
    parser.add_argument("--contrast", action="store_true")
    args = parser.parse_args()
    tf.config.threading.set_intra_op_parallelism_threads(6)
    tf.config.threading.set_inter_op_parallelism_threads(2)
    for name in (["bilstm", "gru"] if args.model == "both" else [args.model]):
        train(name, args.epochs, args.max_len, args.contrast)
