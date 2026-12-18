"""Official GoEmotions agreement-filtered splits and Ekman mapping."""
import json
from pathlib import Path
from urllib.request import urlretrieve

BASE = "https://raw.githubusercontent.com/google-research/google-research/master/goemotions/data/"
ROOT = Path(__file__).resolve().parents[1]
LABELS = ["joy", "sadness", "anger", "fear", "surprise", "disgust", "neutral", "love"]


def read_file(name):
    path = ROOT / "data" / name
    path.parent.mkdir(exist_ok=True)
    if not path.exists():
        tmp = path.with_suffix(".part")
        urlretrieve(BASE + name, tmp)
        tmp.replace(path)
    return path.read_text(encoding="utf-8")


def load_go_emotions():
    mapping = json.loads(read_file("ekman_mapping.json"))
    groups = {label: group for group, labels in mapping.items() for label in labels}
    groups['love'] = 'love'
    groups['neutral'] = 'neutral'
    categories = [groups[label] for label in read_file("emotions.txt").splitlines()]
    data = {}
    for split, file in [("train", "train.tsv"), ("validation", "dev.tsv"), ("test", "test.tsv")]:
        rows = []
        for line in read_file(file).splitlines():
            text, indices, identifier = line.split("\t")
            labels = sorted({categories[int(i)] for i in indices.split(",")})
            rows.append({"id": identifier, "text": text, "labels": labels})
        data[split] = rows
    return data


def rows_to_xy(split):
    return [r["text"] for r in split], [r["labels"] for r in split]
