import argparse
import json
import os
import numpy as np
import tensorflow as tf
from sklearn.preprocessing import MultiLabelBinarizer
from src.data_loader import load_go_emotions
from src.preprocessing import prepare_texts
from src.model import build_model

LABELS = [
    "admiration","amusement","anger","annoyance","approval","caring","confusion",
    "curiosity","desire","disappointment","disapproval","disgust","embarrassment",
    "excitement","fear","gratitude","grief","joy","love","nervousness","optimism",
    "pride","realization","relief","remorse","sadness","surprise","neutral"
]

def rows_to_xy(split):
    texts, tags = [], []
    for row in split:
        texts.append(row["text"])
        # GoEmotions label values are integer IDs into the dataset's ClassLabel feature.
        tags.append([LABELS[i] for i in row["labels"]])
    return texts, tags

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", choices=["bilstm", "gru"], default="bilstm")
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--max-len", type=int, default=50)
    args = parser.parse_args()

    dataset = load_go_emotions()
    train_text, train_tags = rows_to_xy(dataset["train"])
    val_text, val_tags = rows_to_xy(dataset["validation"])

    mlb = MultiLabelBinarizer(classes=LABELS)
    y_train = mlb.fit_transform(train_tags).astype("float32")
    y_val = mlb.transform(val_tags).astype("float32")

    x_train, tokenizer = prepare_texts(train_text, max_len=args.max_len)
    x_val, _ = prepare_texts(val_text, max_len=args.max_len, tokenizer=tokenizer)

    model = build_model(args.model, len(tokenizer.word_index) + 1, len(LABELS), args.max_len)
    model.fit(x_train, y_train, validation_data=(x_val, y_val),
              epochs=args.epochs, batch_size=128,
              callbacks=[tf.keras.callbacks.EarlyStopping(
                  monitor="val_loss", patience=2, restore_best_weights=True
              )])

    os.makedirs("models", exist_ok=True)
    model.save(f"models/{args.model}.keras")
    with open(f"models/{args.model}_tokenizer.json", "w", encoding="utf-8") as f:
        f.write(tokenizer.to_json())
    with open(f"models/{args.model}_metadata.json", "w", encoding="utf-8") as f:
        json.dump({"labels": LABELS, "max_len": args.max_len, "threshold": 0.30}, f, indent=2)
    print(f"Saved models/{args.model}.keras")

if __name__ == "__main__":
    main()
