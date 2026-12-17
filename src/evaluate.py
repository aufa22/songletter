import argparse, json
import numpy as np
import tensorflow as tf
from sklearn.preprocessing import MultiLabelBinarizer
from sklearn.metrics import classification_report, f1_score, precision_score, recall_score, accuracy_score
from tensorflow.keras.preprocessing.text import tokenizer_from_json
from src.data_loader import load_go_emotions
from src.train import LABELS, rows_to_xy
from src.preprocessing import prepare_texts

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", choices=["bilstm", "gru"], default="bilstm")
    args = parser.parse_args()

    with open(f"models/{args.model}_metadata.json", encoding="utf-8") as f:
        meta = json.load(f)
    with open(f"models/{args.model}_tokenizer.json", encoding="utf-8") as f:
        tokenizer = tokenizer_from_json(f.read())

    dataset = load_go_emotions()
    texts, tags = rows_to_xy(dataset["test"])
    mlb = MultiLabelBinarizer(classes=meta["labels"])
    y_true = mlb.fit_transform(tags)
    x_test, _ = prepare_texts(texts, max_len=meta["max_len"], tokenizer=tokenizer)

    model = tf.keras.models.load_model(f"models/{args.model}.keras")
    probs = model.predict(x_test, batch_size=128)
    y_pred = (probs >= meta["threshold"]).astype(int)

    print("Micro-F1:", f1_score(y_true, y_pred, average="micro", zero_division=0))
    print("Macro-F1:", f1_score(y_true, y_pred, average="macro", zero_division=0))
    print("Micro precision:", precision_score(y_true, y_pred, average="micro", zero_division=0))
    print("Micro recall:", recall_score(y_true, y_pred, average="micro", zero_division=0))
    print("Subset accuracy:", accuracy_score(y_true, y_pred))
    print(classification_report(y_true, y_pred, target_names=meta["labels"], zero_division=0))

if __name__ == "__main__":
    main()
